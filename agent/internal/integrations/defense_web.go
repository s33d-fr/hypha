package integrations

import (
	"bufio"
	"context"
	_ "embed"
	"io"
	"net"
	"net/url"
	"os"
	"path/filepath"
	"slices"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// ── Défense : sondages web (0.17.0) ──────────────────────────────────────────────────────────
//
// Lecture des journaux d'accès (nginx, Apache ; formats common, combined et vhost_combined) sur
// place : aucune ligne n'est envoyée au serveur. Une requête est un sondage si elle vise un
// fichier sensible ou un fichier du système (listes restricted-files.data et lfi-os-files.data du
// Core Rule Set OWASP v4.31.0, licence Apache 2.0, cf. THIRD_PARTY_LICENSES.txt), ou si elle remonte
// l'arborescence (« ../ », encodé ou non). Comptés par adresse d'origine et par minute.
//
// Au démarrage, la lecture part de la fin de chaque journal (rien d'ancien n'est recompté) ; un
// journal apparu ensuite (rotation, nouveau site) est lu depuis son début. max_read_mb borne la
// lecture d'un passage : au-delà, l'agent saute au plus récent et le compte (defense.web.skipped).
//
// Contrôle defense.web : avertissement si une adresse dépasse le seuil dans la fenêtre. Mesures :
// defense.web.probes (par type, depuis le relevé précédent), defense.web.lines, defense.web.bytes,
// defense.web.skipped, defense.web.files, defense.web.offenders. Événements : un par adresse et par
// heure au plus, avec trois requêtes en exemple et leur code de réponse ; une requête servie (2xx)
// prend la première place.

//go:embed defense_data/restricted-files.data
var crsRestrictedFiles string

//go:embed defense_data/lfi-os-files.data
var crsOSFiles string

// Listes compilées au premier usage seulement (un agent sans journal d'accès n'en paie rien).
var (
	webMatchOnce              sync.Once
	webRestricted, webOSFiles *acMatcher
)

func webMatchers() (*acMatcher, *acMatcher) {
	webMatchOnce.Do(func() {
		webRestricted = newACMatcher(dataLines(crsRestrictedFiles))
		webOSFiles = newACMatcher(dataLines(crsOSFiles))
	})
	return webRestricted, webOSFiles
}

// webCommonDirs : dossiers du CRS dont le nom est un mot courant d'une adresse ordinaire
// (« /api/services/openvpn/history »). Hors des deux listes : commonDir les cherche à part.
var webCommonDirs = []string{"openvpn/", "perl/", "wg-clients/"}

var webSystemParents = map[string]bool{"etc": true, "lib": true, "local": true, "opt": true, "root": true, "config": true, ".config": true}

// commonDir : un de ces dossiers ouvre la chaîne ou la valeur d'un paramètre, ou suit un dossier du système.
func commonDir(s string) bool {
	for _, d := range webCommonDirs {
		for from := 0; ; {
			i := strings.Index(s[from:], d)
			if i < 0 {
				break
			}
			i += from
			from = i + len(d)
			before, slash := strings.CutSuffix(s[:i], "/")
			if before == "" || strings.HasSuffix(before, "=") {
				return true
			}
			if slash && webSystemParents[before[strings.LastIndexAny(before, "/=")+1:]] {
				return true
			}
		}
	}
	return false
}

// dataLines : entrées d'un fichier .data du CRS (ni commentaires, ni lignes vides, ni webCommonDirs), en minuscules.
func dataLines(s string) []string {
	var out []string
	for _, l := range strings.Split(s, "\n") {
		l = strings.TrimSpace(l)
		if l == "" || strings.HasPrefix(l, "#") {
			continue
		}
		if l = strings.ToLower(l); !slices.Contains(webCommonDirs, l) {
			out = append(out, l)
		}
	}
	return out
}

const (
	webKindSensitive = "fichier_sensible"
	webKindOS        = "fichier_systeme"
	webKindTraversal = "remontee"
)

type webFile struct {
	fi     os.FileInfo
	offset int64
}

type webSrc struct {
	mins    map[int64]int
	kinds   map[string]bool
	samples []string
	served  bool // un exemple porte une réponse 2xx
}

type webWatch struct {
	cfg    config.DefenseWeb
	post   func(string, map[string]any)
	ignore []*net.IPNet
	det    detector

	mu      sync.Mutex
	files   map[string]*webFile
	started bool
	srcs    map[string]*webSrc
	alerted map[string]time.Time
}

func newWebWatch(cfg config.DefenseWeb, d Deps) *webWatch {
	mode := cfg.Enabled
	return &webWatch{cfg: cfg, post: d.Post, ignore: parseSources(cfg.IgnoreSources), det: detector{mode: mode},
		files: map[string]*webFile{}, srcs: map[string]*webSrc{}, alerted: map[string]time.Time{}}
}

func (w *webWatch) name() string          { return "defense_web" }
func (w *webWatch) period() time.Duration { return 30 * time.Second }
func (w *webWatch) close()                {}

// paths : journaux d'accès courants (jamais les rotations .1, .gz).
func (w *webWatch) paths() []string {
	seen := map[string]bool{}
	var out []string
	for _, g := range w.cfg.AccessLogs {
		m, _ := filepath.Glob(g)
		for _, p := range m {
			if seen[p] || strings.HasSuffix(p, ".gz") || strings.HasSuffix(p, ".1") {
				continue
			}
			if fi, err := os.Stat(p); err == nil && fi.Mode().IsRegular() {
				seen[p] = true
				out = append(out, p)
			}
		}
	}
	sort.Strings(out)
	return out
}

type webCounts struct {
	lines, bytes, skipped int64
	kinds                 map[string]float64
}

func (w *webWatch) collect(_ context.Context, now time.Time, b *model.SeriesBuilder, tags model.TagFunc) ([]model.Check, string) {
	if skip, st := w.det.skip(now); skip {
		return nil, st
	}
	paths := w.paths()
	if len(paths) == 0 {
		if silent, st := w.det.failed("aucun journal d'accès trouvé"); silent {
			return nil, st
		}
		return nil, i18n.F("erreur : aucun journal d'accès trouvé (%s)", strings.Join(w.cfg.AccessLogs, ", ")).String()
	}
	w.det.ok()
	cnt := webCounts{kinds: map[string]float64{}}
	budget := int64(w.cfg.MaxReadMB) << 20
	w.mu.Lock()
	first := !w.started
	w.started = true
	live := map[string]bool{}
	for _, p := range paths {
		live[p] = true
		used := w.readFile(p, first, budget, now, &cnt)
		budget -= used
		if budget < 0 {
			budget = 0
		}
	}
	for p := range w.files {
		if !live[p] {
			delete(w.files, p)
		}
	}
	from := now.Add(-w.cfg.Window.D()).Unix() / 60
	var off []authOffender
	for k, s := range w.srcs {
		n := 0
		for m, c := range s.mins {
			if m <= from {
				delete(s.mins, m)
				continue
			}
			n += c
		}
		if len(s.mins) == 0 {
			delete(w.srcs, k)
			continue
		}
		if n >= w.cfg.Threshold {
			off = append(off, authOffender{addr: k, n: n, services: webKinds(s.kinds)})
		}
	}
	sort.Slice(off, func(i, j int) bool { return off[i].n > off[j].n || (off[i].n == off[j].n && off[i].addr < off[j].addr) })
	for k, t := range w.alerted {
		if now.Sub(t) > time.Hour {
			delete(w.alerted, k)
		}
	}
	var evs []model.Event
	for _, o := range off {
		if _, done := w.alerted[o.addr]; done || len(evs) >= 20 {
			continue
		}
		w.alerted[o.addr] = now
		evs = append(evs, model.Event{TS: model.Ms(now), Source: "defense", Type: "defense_web_burst", AlertType: "warning",
			Priority: "normal", AggregationKey: "web:" + o.addr, Tags: tags(),
			Title: i18n.F("Sondage web en provenance de %s (%d requêtes en %s)", o.addr, o.n, w.cfg.Window.D()).Truncate(200),
			Text: i18n.F("%d requêtes vers des fichiers sensibles ou du système (%s). Exemples : %s.",
				o.n, o.services, strings.Join(w.srcs[o.addr].samples, " ; ")).Truncate(4000)})
	}
	nfiles := len(w.files)
	w.mu.Unlock()

	for _, k := range []string{webKindSensitive, webKindOS, webKindTraversal} {
		b.Add("defense.web.probes", model.TypeCount, "count", cnt.kinds[k], "kind", k)
	}
	b.Add("defense.web.lines", model.TypeCount, "count", float64(cnt.lines))
	b.Add("defense.web.bytes", model.TypeCount, "byte", float64(cnt.bytes))
	b.Add("defense.web.skipped", model.TypeCount, "byte", float64(cnt.skipped))
	b.Gauge("defense.web.files", "count", float64(nfiles))
	b.Gauge("defense.web.offenders", "count", float64(len(off)))

	c := model.Check{TS: model.Ms(now), Name: "defense.web", Status: model.CheckOK, Tags: tags()}
	if len(off) > 0 {
		c.Status = model.CheckWarn
		parts := make([]i18n.Msg, 0, 6)
		for i, o := range off {
			if i == 5 {
				parts = append(parts, i18n.F("et %d autre(s)", len(off)-5))
				break
			}
			parts = append(parts, i18n.F("%s : %d (%s)", o.addr, o.n, o.services))
		}
		c.Message = i18n.F("%d adresse(s) au-delà de %d sondages en %s : %s", len(off), w.cfg.Threshold,
			w.cfg.Window.D(), i18n.Join(parts, " ; ")).Truncate(2000)
	} else {
		c.Message = i18n.F("aucune adresse au-delà de %d sondages en %s (%d journal(aux) d'accès lus)", w.cfg.Threshold, w.cfg.Window.D(), nfiles)
	}
	if len(evs) > 0 && w.post != nil {
		w.post(routeEvents, map[string]any{"events": evs})
	}
	state := "ok"
	if cnt.skipped > 0 {
		state = i18n.F("partiel : %d octets sautés (max_read_mb atteint)", cnt.skipped).String()
	}
	return []model.Check{c}, state
}

func webKinds(k map[string]bool) string {
	names := map[string]string{webKindSensitive: "fichiers sensibles", webKindOS: "fichiers du système", webKindTraversal: "remontée d'arborescence"}
	var out []string
	for _, x := range model.SortedKeys(k) {
		out = append(out, names[x])
	}
	return strings.Join(out, ", ")
}

// readFile lit ce qui s'est ajouté à un journal ; rend les octets consommés sur le budget.
func (w *webWatch) readFile(p string, first bool, budget int64, now time.Time, cnt *webCounts) int64 {
	f, err := os.Open(p)
	if err != nil {
		return 0
	}
	defer f.Close()
	fi, err := f.Stat()
	if err != nil {
		return 0
	}
	st := w.files[p]
	switch {
	case st == nil && first: // démarrage : rien d'ancien
		w.files[p] = &webFile{fi: fi, offset: fi.Size()}
		return 0
	case st == nil: // journal apparu depuis : depuis son début
		st = &webFile{fi: fi}
		w.files[p] = st
	case !os.SameFile(st.fi, fi) || fi.Size() < st.offset: // rotation ou troncature
		st.fi, st.offset = fi, 0
	}
	st.fi = fi
	avail := fi.Size() - st.offset
	if avail <= 0 {
		return 0
	}
	if avail > budget {
		cnt.skipped += avail - budget
		st.offset = fi.Size() - budget
		avail = budget
		if avail == 0 {
			return 0
		}
	}
	if _, err := f.Seek(st.offset, io.SeekStart); err != nil {
		return 0
	}
	rd := bufio.NewReaderSize(io.LimitReader(f, avail), 256<<10)
	var read int64
	minute := now.Unix() / 60
	for {
		line, err := rd.ReadSlice('\n')
		if err == bufio.ErrBufferFull { // ligne démesurée : sautée
			read += int64(len(line))
			for err == bufio.ErrBufferFull {
				line, err = rd.ReadSlice('\n')
				read += int64(len(line))
			}
			continue
		}
		if len(line) == 0 || line[len(line)-1] != '\n' {
			break // ligne en cours d'écriture : relue au prochain passage
		}
		read += int64(len(line))
		cnt.lines++
		w.inspect(string(line), minute, cnt)
		if err != nil {
			break
		}
	}
	st.offset += read
	cnt.bytes += read
	return read
}

// inspect lit une ligne d'accès ; compte le sondage s'il y en a un.
func (w *webWatch) inspect(line string, minute int64, cnt *webCounts) {
	addr, target, code, ok := parseAccessLine(line)
	if !ok {
		return
	}
	kind := probeKind(target)
	if kind == "" {
		return
	}
	ip := net.ParseIP(addr)
	if ignored(ip, w.ignore) {
		return
	}
	cnt.kinds[kind]++
	key := ip.String()
	s := w.srcs[key]
	if s == nil {
		if len(w.srcs) >= authMaxSources {
			return
		}
		s = &webSrc{mins: map[int64]int{}, kinds: map[string]bool{}}
		w.srcs[key] = s
	}
	s.mins[minute]++
	s.kinds[kind] = true
	sample := model.Truncate(target, 120)
	if code != "" {
		sample += " (" + code + ")"
	}
	switch {
	case strings.HasPrefix(code, "2") && !s.served:
		s.served = true
		s.samples = append([]string{sample}, s.samples[:min(len(s.samples), 2)]...)
	case len(s.samples) < 3:
		s.samples = append(s.samples, sample)
	}
}

// parseAccessLine : adresse du client, cible de la requête et code de réponse (« » s'il n'est pas lisible)
// d'une ligne common / combined, avec ou sans « vhost:port » en tête (vhost_combined d'Apache).
func parseAccessLine(line string) (addr, target, code string, ok bool) {
	q := strings.IndexByte(line, '"')
	if q < 0 {
		return "", "", "", false
	}
	head := strings.Fields(line[:q])
	if len(head) == 0 {
		return "", "", "", false
	}
	addr = head[0]
	if net.ParseIP(addr) == nil && len(head) > 1 && net.ParseIP(head[1]) != nil {
		addr = head[1]
	}
	if net.ParseIP(addr) == nil {
		return "", "", "", false
	}
	rest := line[q+1:]
	end := strings.IndexByte(rest, '"')
	if end < 0 {
		return "", "", "", false
	}
	req := strings.Fields(rest[:end])
	if len(req) < 2 {
		return "", "", "", false
	}
	if f := strings.Fields(rest[end+1:]); len(f) > 0 && len(f[0]) == 3 {
		if n, err := strconv.Atoi(f[0]); err == nil && n >= 100 {
			code = f[0]
		}
	}
	return addr, req[1], code, true
}

// probeKind : type de sondage d'une cible de requête, ou « ».
func probeKind(target string) string {
	lower := strings.ToLower(target)
	dec := lower
	if strings.Contains(lower, "%") {
		if d, err := url.PathUnescape(lower); err == nil {
			dec = d
		}
		if strings.Contains(dec, "%") { // double encodage
			if d, err := url.PathUnescape(dec); err == nil {
				dec = d
			}
		}
	}
	if strings.Contains(dec, "../") || strings.Contains(dec, `..\`) {
		return webKindTraversal
	}
	path := dec
	if i := strings.IndexByte(path, '?'); i >= 0 {
		path = path[:i]
	}
	restricted, osFiles := webMatchers()
	if restricted.match(path) || commonDir(path) {
		return webKindSensitive
	}
	if osFiles.match(dec) || commonDir(dec) {
		return webKindOS
	}
	return ""
}

// ── Recherche de plusieurs motifs en un passage (Aho-Corasick) ────────────────────────────────

// Arêtes en tranche triée plutôt qu'en table : ~20 000 nœuds pour les deux listes, la mémoire
// de l'agent reste faible.
type acEdge struct {
	c  byte
	to int32
}

type acNode struct {
	edges []acEdge
	fail  int32
	out   bool
}

type acMatcher struct{ nodes []acNode }

func (m *acMatcher) step(n int32, c byte) (int32, bool) {
	e := m.nodes[n].edges
	i := sort.Search(len(e), func(i int) bool { return e[i].c >= c })
	if i < len(e) && e[i].c == c {
		return e[i].to, true
	}
	return 0, false
}

func newACMatcher(patterns []string) *acMatcher {
	m := &acMatcher{nodes: []acNode{{}}}
	for _, p := range patterns {
		cur := int32(0)
		for i := 0; i < len(p); i++ {
			nx, ok := m.step(cur, p[i])
			if !ok {
				m.nodes = append(m.nodes, acNode{})
				nx = int32(len(m.nodes) - 1)
				e := m.nodes[cur].edges
				j := sort.Search(len(e), func(j int) bool { return e[j].c >= p[i] })
				e = append(e, acEdge{})
				copy(e[j+1:], e[j:])
				e[j] = acEdge{c: p[i], to: nx}
				m.nodes[cur].edges = e
			}
			cur = nx
		}
		m.nodes[cur].out = true
	}
	queue := []int32{}
	for _, e := range m.nodes[0].edges {
		m.nodes[e.to].fail = 0
		queue = append(queue, e.to)
	}
	for len(queue) > 0 {
		r := queue[0]
		queue = queue[1:]
		for _, e := range m.nodes[r].edges {
			s := e.to
			queue = append(queue, s)
			f := m.nodes[r].fail
			for {
				if nx, ok := m.step(f, e.c); ok && nx != s {
					m.nodes[s].fail = nx
					break
				}
				if f == 0 {
					m.nodes[s].fail = 0
					break
				}
				f = m.nodes[f].fail
			}
			if m.nodes[m.nodes[s].fail].out {
				m.nodes[s].out = true
			}
		}
	}
	return m
}

func (m *acMatcher) match(s string) bool {
	cur := int32(0)
	for i := 0; i < len(s); i++ {
		for {
			if nx, ok := m.step(cur, s[i]); ok {
				cur = nx
				break
			}
			if cur == 0 {
				break
			}
			cur = m.nodes[cur].fail
		}
		if m.nodes[cur].out {
			return true
		}
	}
	return false
}
