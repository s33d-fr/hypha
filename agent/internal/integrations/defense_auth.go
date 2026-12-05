package integrations

import (
	"context"
	"net"
	"regexp"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// ── Défense : échecs d'authentification (0.17.0) ─────────────────────────────────────────────
//
// Lus dans les journaux que l'agent collecte (journald par défaut) : SSH (« Failed … from »,
// « Connection closed by authenticating|invalid user … [preauth] »), SMTP authentifié de Postfix
// (« SASL … authentication failed »), IMAP et POP de Dovecot (« auth failed, N attempts »), et sous
// Windows les événements 4625 et 4624 du canal Security (lus d'office pour la défense depuis la
// 0.17.2, sur l'hôte seulement). Comptés par adresse d'origine, par minute, sur la fenêtre de la
// conf. Un échec Windows sans adresse (authentification SMTP, IMAP ou POP d'Exchange : Windows ne
// note pas l'origine) compte dans le total et la mesure par service, jamais par adresse.
//
// Contrôle defense.auth : critique pendant la fenêtre qui suit une connexion réussie depuis une
// adresse qui venait d'échouer (au moins la moitié du seuil, 5 au moins) ; avertissement si une
// adresse dépasse le seuil, ou si toutes ensemble dépassent total_threshold (attaque répartie).
// Mesures : defense.auth.failures (par service, depuis le relevé précédent), defense.auth.sources,
// defense.auth.offenders, defense.auth.window_failures. Événements : une rafale par adresse et
// par heure au plus, chaque connexion réussie après une rafale.

const authMaxSources = 20000

var (
	reSSHFail   = regexp.MustCompile(`Failed \S+ for (?:invalid user )?.*? from ([0-9A-Fa-f:.]+) port \d+`)
	reSSHClose  = regexp.MustCompile(`(?:Connection closed|Disconnected) by (?:authenticating|invalid) user .*? ([0-9A-Fa-f:.]+) port \d+ \[preauth\]`)
	reSSHOK     = regexp.MustCompile(`Accepted \S+ for (\S+) from ([0-9A-Fa-f:.]+) port \d+`)
	rePostfix   = regexp.MustCompile(`\[([0-9A-Fa-f:.]+)\]: SASL \S+ authentication failed`)
	rePostfixOK = regexp.MustCompile(`client=\S*\[([0-9A-Fa-f:.]+)\].*sasl_username=(\S+)`)
	reDovecot   = regexp.MustCompile(`\(auth failed, (\d+) attempts?.*?rip=([0-9A-Fa-f:.]+)`)
	reDovecotOK = regexp.MustCompile(`Login: user=<([^>]*)>.*?rip=([0-9A-Fa-f:.]+)`)
)

type authSrc struct {
	mins     map[int64]int // minute Unix → échecs
	services map[string]bool
}

type authCrit struct {
	until    time.Time
	service  string
	user     string
	failures int
}

type authWatch struct {
	cfg    config.DefenseAuth
	post   func(string, map[string]any)
	ignore []*net.IPNet
	clock  func() time.Time

	mu        sync.Mutex
	srcs      map[string]*authSrc
	since     map[string]float64 // échecs par service depuis le relevé précédent
	dropped   int
	lines     int64
	security  bool    // canal Security de Windows lu (conf) ou vu
	anon      authSrc // échecs Windows sans adresse d'origine
	alerted   map[string]time.Time
	crit      map[string]authCrit
	pendingEv []model.Event
}

func newAuthWatch(cfg config.DefenseAuth, d Deps) *authWatch {
	return &authWatch{cfg: cfg, post: d.Post, ignore: parseSources(cfg.IgnoreSources), clock: time.Now,
		security: d.SecurityChannel, anon: authSrc{mins: map[int64]int{}, services: map[string]bool{}},
		srcs: map[string]*authSrc{}, since: map[string]float64{}, alerted: map[string]time.Time{}, crit: map[string]authCrit{}}
}

func (a *authWatch) name() string          { return "defense_auth" }
func (a *authWatch) period() time.Duration { return 30 * time.Second }
func (a *authWatch) close()                {}

// parseSources : adresses et réseaux ignorés (la boucle locale l'est toujours).
func parseSources(list []string) []*net.IPNet {
	out := []*net.IPNet{}
	for _, s := range list {
		s = strings.TrimSpace(s)
		if _, n, err := net.ParseCIDR(s); err == nil {
			out = append(out, n)
		} else if ip := net.ParseIP(s); ip != nil {
			bits := 32
			if ip.To4() == nil {
				bits = 128
			}
			out = append(out, &net.IPNet{IP: ip, Mask: net.CIDRMask(bits, bits)})
		}
	}
	return out
}

func ignored(ip net.IP, nets []*net.IPNet) bool {
	if ip == nil || ip.IsLoopback() || ip.IsUnspecified() {
		return true
	}
	for _, n := range nets {
		if n.Contains(ip) {
			return true
		}
	}
	return false
}

// observe lit une ligne de journal (fil de la collecte des journaux).
func (a *authWatch) observe(l *model.Log) {
	msg := l.Message
	var (
		service, addr, user string
		n                   = 1
		ok                  bool
	)
	switch {
	case l.Source == "eventlog":
		service, addr, user, n, ok = a.windowsEvent(l)
		if service == "" {
			return
		}
	case strings.Contains(msg, "Failed ") && strings.Contains(msg, " from "):
		if m := reSSHFail.FindStringSubmatch(msg); m != nil {
			service, addr = "ssh", m[1]
		}
	case strings.Contains(msg, "[preauth]"):
		if m := reSSHClose.FindStringSubmatch(msg); m != nil {
			service, addr = "ssh", m[1]
		}
	case strings.Contains(msg, "Accepted ") && strings.Contains(msg, " from "):
		if m := reSSHOK.FindStringSubmatch(msg); m != nil {
			service, user, addr, ok = "ssh", m[1], m[2], true
		}
	case strings.Contains(msg, "authentication failed"):
		if m := rePostfix.FindStringSubmatch(msg); m != nil {
			service, addr = "smtp", m[1]
		}
	case strings.Contains(msg, "sasl_username="):
		if m := rePostfixOK.FindStringSubmatch(msg); m != nil {
			service, addr, user, ok = "smtp", m[1], m[2], true
		}
	case strings.Contains(msg, "auth failed"):
		if m := reDovecot.FindStringSubmatch(msg); m != nil {
			service, addr = "imap", m[2]
			n, _ = strconv.Atoi(m[1])
		}
	case strings.Contains(msg, "Login: user=<"):
		if m := reDovecotOK.FindStringSubmatch(msg); m != nil {
			service, user, addr, ok = "imap", m[1], m[2], true
		}
	}
	if service == "" {
		return
	}
	now := a.clock()
	if l.TS > 0 {
		if t := time.UnixMilli(l.TS); now.Sub(t) < 24*time.Hour && t.Sub(now) < time.Minute {
			now = t
		}
	}
	if addr == "" && !ok {
		// Échec Windows sans adresse d'origine : total et mesure par service seulement.
		a.mu.Lock()
		a.since[service] += float64(max(n, 1))
		a.anon.mins[now.Unix()/60] += max(n, 1)
		a.anon.services[service] = true
		a.mu.Unlock()
		return
	}
	ip := net.ParseIP(addr)
	if ignored(ip, a.ignore) {
		return
	}
	a.mu.Lock()
	defer a.mu.Unlock()
	key := ip.String()
	if ok {
		a.success(now, key, service, user)
		return
	}
	if n < 1 {
		n = 1
	}
	a.since[service] += float64(n)
	s := a.srcs[key]
	if s == nil {
		if len(a.srcs) >= authMaxSources {
			a.dropped += n
			return
		}
		s = &authSrc{mins: map[int64]int{}, services: map[string]bool{}}
		a.srcs[key] = s
	}
	s.mins[now.Unix()/60] += n
	s.services[service] = true
}

// windowsEvent : 4625 (échec) et 4624 (réussite, connexions réseau et bureau à distance). Un 4625
// sans adresse rend addr vide (compté au total seulement) ; un 4624 sans adresse est écarté.
func (a *authWatch) windowsEvent(l *model.Log) (service, addr, user string, n int, ok bool) {
	ev, _ := l.Attributes["eventlog"].(map[string]any)
	if ev == nil {
		return
	}
	if ch, _ := ev["channel"].(string); strings.EqualFold(ch, "Security") {
		a.mu.Lock()
		a.security = true
		a.mu.Unlock()
	}
	id, _ := ev["event_id"].(string)
	if id != "4625" && id != "4624" {
		return
	}
	data, _ := ev["data"].(map[string]string)
	addr = strings.TrimSpace(data["IpAddress"])
	if addr == "-" {
		addr = ""
	}
	lt := data["LogonType"]
	if id == "4624" && (addr == "" || (lt != "3" && lt != "10")) {
		return "", "", "", 0, false
	}
	return windowsService(lt, data["ProcessName"]), addr, data["TargetUserName"], 1, id == "4624"
}

// windowsService : service d'une ouverture de session Windows, d'après le processus qui l'a
// demandée (transport et accès IMAP/POP d'Exchange) ou son type (10 = bureau à distance).
func windowsService(logonType, process string) string {
	p := strings.ToLower(process)
	switch {
	case strings.Contains(p, "transport"):
		return "smtp"
	case strings.Contains(p, "imap4"), strings.Contains(p, "pop3"):
		return "imap"
	case logonType == "10":
		return "rdp"
	}
	return "windows"
}

func (a *authWatch) windowSum(s *authSrc, now time.Time) int {
	from := now.Add(-a.cfg.Window.D()).Unix() / 60
	t := 0
	for m, c := range s.mins {
		if m > from {
			t += c
		}
	}
	return t
}

// success : connexion réussie ; critique si l'adresse venait d'échouer beaucoup.
func (a *authWatch) success(now time.Time, key, service, user string) {
	s := a.srcs[key]
	if s == nil {
		return
	}
	f := a.windowSum(s, now)
	need := max(5, a.cfg.Threshold/2)
	if f < need {
		return
	}
	a.crit[key] = authCrit{until: now.Add(a.cfg.Window.D()), service: service, user: user, failures: f}
	a.pendingEv = append(a.pendingEv, model.Event{TS: model.Ms(now), Source: "defense", Type: "defense_auth_success_after_failures",
		AlertType: "error", Priority: "normal", AggregationKey: "auth-ok:" + key,
		Title: i18n.F("Connexion réussie en provenance de %s après %d échecs (%s)", key, f, service).Truncate(200),
		Text: i18n.F("Compte %q, service %s : %d échecs depuis cette adresse dans les %s précédentes, puis une connexion réussie. "+
			"À vérifier : mot de passe deviné, ou utilisateur légitime qui s'est trompé.", user, service, f, a.cfg.Window.D()).Truncate(4000)})
}

type authOffender struct {
	addr     string
	n        int
	services string
}

func (a *authWatch) collect(_ context.Context, now time.Time, b *model.SeriesBuilder, tags model.TagFunc) ([]model.Check, string) {
	a.mu.Lock()
	from := now.Add(-a.cfg.Window.D()).Unix() / 60
	total, sources := 0, 0
	var off []authOffender
	for k, s := range a.srcs {
		for m := range s.mins {
			if m <= from {
				delete(s.mins, m)
			}
		}
		if len(s.mins) == 0 {
			delete(a.srcs, k)
			continue
		}
		n := a.windowSum(s, now)
		total += n
		sources++
		if n >= a.cfg.Threshold {
			off = append(off, authOffender{k, n, strings.Join(model.SortedKeys(s.services), ", ")})
		}
	}
	for m := range a.anon.mins {
		if m <= from {
			delete(a.anon.mins, m)
		}
	}
	anon := a.windowSum(&a.anon, now)
	anonSvc := ""
	if anon > 0 {
		total += anon
		anonSvc = strings.Join(model.SortedKeys(a.anon.services), ", ")
	} else {
		a.anon.services = map[string]bool{}
	}
	sort.Slice(off, func(i, j int) bool { return off[i].n > off[j].n || (off[i].n == off[j].n && off[i].addr < off[j].addr) })
	for k, c := range a.crit {
		if now.After(c.until) {
			delete(a.crit, k)
		}
	}
	for k, t := range a.alerted {
		if now.Sub(t) > time.Hour {
			delete(a.alerted, k)
		}
	}
	since := a.since
	a.since = map[string]float64{}
	dropped := a.dropped
	a.dropped = 0
	evs := a.pendingEv
	a.pendingEv = nil
	for _, o := range off {
		if _, done := a.alerted[o.addr]; done || len(evs) >= 20 {
			continue
		}
		a.alerted[o.addr] = now
		evs = append(evs, model.Event{TS: model.Ms(now), Source: "defense", Type: "defense_auth_burst", AlertType: "warning",
			Priority: "normal", AggregationKey: "auth:" + o.addr,
			Title: i18n.F("Rafale d'échecs d'authentification en provenance de %s (%d en %s)", o.addr, o.n, a.cfg.Window.D()).Truncate(200),
			Text:  i18n.F("%d échecs en provenance de %s (%s) dans les %s écoulées.", o.n, o.addr, o.services, a.cfg.Window.D())})
	}
	crit := make([]i18n.Msg, 0, len(a.crit))
	for _, k := range model.SortedKeys(a.crit) {
		c := a.crit[k]
		crit = append(crit, i18n.F("%s (%s, compte %q, après %d échecs)", k, c.service, c.user, c.failures))
	}
	security := a.security
	a.mu.Unlock()

	for _, svc := range []string{"ssh", "smtp", "imap", "windows", "rdp"} {
		b.Add("defense.auth.failures", model.TypeCount, "count", since[svc], "service", svc)
	}
	b.Gauge("defense.auth.sources", "count", float64(sources))
	b.Gauge("defense.auth.offenders", "count", float64(len(off)))
	b.Gauge("defense.auth.window_failures", "count", float64(total))
	if dropped > 0 {
		b.Add("defense.auth.dropped", model.TypeCount, "count", float64(dropped))
	}

	ts := model.Ms(now)
	win := a.cfg.Window.D().String()
	c := model.Check{TS: ts, Name: "defense.auth", Status: model.CheckOK, Tags: tags()}
	switch {
	case len(crit) > 0:
		c.Status = model.CheckCrit
		c.Message = i18n.F("connexion réussie après une rafale d'échecs : %s", i18n.Join(crit, " ; "))
	case len(off) > 0:
		c.Status = model.CheckWarn
		parts := make([]i18n.Msg, 0, 6)
		for i, o := range off {
			if i == 5 {
				parts = append(parts, i18n.F("et %d autre(s)", len(off)-5))
				break
			}
			parts = append(parts, i18n.F("%s : %d (%s)", o.addr, o.n, o.services))
		}
		c.Message = i18n.F("%d adresse(s) au-delà de %d échecs en %s : %s", len(off), a.cfg.Threshold, win, i18n.Join(parts, " ; "))
	case total >= a.cfg.TotalThreshold:
		c.Status = model.CheckWarn
		c.Message = i18n.F("attaque répartie : %d échecs en %s, en provenance de %d adresses", total, win, sources)
	default:
		c.Message = i18n.F("%d échec(s) d'authentification en %s, en provenance de %d adresse(s)", total, win, sources)
	}
	if anon > 0 && c.Status != model.CheckCrit {
		c.Message = i18n.F("%s (dont %d sans adresse d'origine : %s)", c.Message, anon, anonSvc)
	}
	if runtime.GOOS == "windows" && !security {
		c.Message = i18n.F("%s ; canal Security non collecté : les échecs d'ouverture de session Windows ne sont pas vus", c.Message)
	}
	c.Message = c.Message.Truncate(2000)
	if len(evs) > 0 && a.post != nil {
		for i := range evs {
			evs[i].Tags = tags()
		}
		a.post(routeEvents, map[string]any{"events": evs})
	}
	return []model.Check{c}, "ok"
}
