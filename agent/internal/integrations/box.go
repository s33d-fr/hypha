package integrations

import (
	"bytes"
	"context"
	"crypto/sha256"
	"crypto/tls"
	"crypto/x509"
	"encoding/base64"
	"errors"
	"io"
	"net/http"
	"net/http/cookiejar"
	"os"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
	"s33d.fr/hypha/agent/internal/state"
)

// ── Box opérateur (0.17.0) : Freebox OS et Livebox, en lecture seule ─────────────────────────
//
// Mesures (étiquettes box, box_type) : box.uptime, box.wan.up, box.wan.rate_in / rate_out (octets/s,
// Freebox), box.wan.bandwidth_in / bandwidth_out (bit/s, Freebox), box.temperature (sensor),
// box.fan.speed (fan), box.devices.total / box.devices.active / box.devices.new (nombres seuls :
// aucune adresse ni nom d'appareil ne quitte le réseau ; voir box_devices.go), box.exposure.items et
// box.exposure.new.
// Contrôles : box.can_connect, box.wan, box.exposure (avertissement tant qu'un élément exposé n'est
// pas accepté ; « hypha-agent exposition accepter box-<nom> »).
// Événements (source box) : référence posée au premier relevé (liste complète), changement de ce que
// la box ouvre, certificat de la box retenu.

const boxMaxBody = 4 << 20

// boxSnap : un relevé de box. Valeurs négatives = inconnues.
type boxSnap struct {
	Model, Firmware string
	Uptime          float64
	WANKnown, WANUp bool
	Media           string
	RateIn, RateOut float64
	BandIn, BandOut float64
	Temps           map[string]float64
	Fans            map[string]float64
	DevicesRead     bool
	DevTotal        int
	DevActive       int
	DevIDs          []string // adresses MAC des appareils relevés : gardées sur l'hôte, jamais envoyées
	Exposure        []exposure.Item
	// Partial : lectures secondaires de l'exposition en échec (zone exposée, UPnP, services…). Le
	// relevé d'exposition n'est alors pas comparé : un élément « non lu » n'est jamais un élément fermé.
	Partial []string
}

func newBoxSnap() *boxSnap {
	return &boxSnap{Uptime: -1, RateIn: -1, RateOut: -1, BandIn: -1, BandOut: -1,
		Temps: map[string]float64{}, Fans: map[string]float64{}}
}

// boxReader : dialecte d'une box. devices : relire la liste des appareils (cadence lente).
type boxReader interface {
	read(ctx context.Context, h *boxHTTP, devices bool) (*boxSnap, error)
	close(h *boxHTTP)
}

// Box : une box déclarée dans integrations.boxes.
type Box struct {
	cfg     config.BoxConfig
	post    func(string, map[string]any)
	http    *boxHTTP
	reader  boxReader
	tracker *exposure.Tracker
	seen    *seenDevices
	clock   func() time.Time

	lastDevices time.Time
	devTotal    int
	devActive   int
	devKnown    bool
}

func newBox(cfg config.BoxConfig, d Deps) *Box {
	b := &Box{cfg: cfg, post: d.Post, clock: time.Now,
		tracker: exposure.New(d.Store, "box-"+cfg.Name), seen: newSeenDevices(d.Store, cfg.Name)}
	b.http = newBoxHTTP(cfg, d.Store)
	switch cfg.Type {
	case config.BoxTypeFreebox:
		b.reader = &freebox{appID: cfg.AppID, tokenFile: cfg.AppTokenFile}
	default:
		b.reader = &livebox{username: cfg.Username, password: cfg.Password, passwordFile: cfg.PasswordFile}
	}
	return b
}

func (b *Box) name() string          { return "box:" + b.cfg.Name }
func (b *Box) period() time.Duration { return b.cfg.Interval.D() }
func (b *Box) close()                { b.reader.close(b.http) }

func (b *Box) collect(ctx context.Context, now time.Time, sb *model.SeriesBuilder, tags model.TagFunc) ([]model.Check, string) {
	t := func(kv ...string) map[string]string {
		return tags(append([]string{"box", b.cfg.Name, "box_type", b.cfg.Type}, kv...)...)
	}
	sb = sb.With(t)
	ts := model.Ms(now)
	devices := !b.devKnown || now.Sub(b.lastDevices) >= b.cfg.DevicesInterval.D()
	snap, err := b.reader.read(ctx, b.http, devices)
	for _, ev := range b.http.takeEvents(now, t) {
		b.sendEvents(ev)
	}
	if err != nil {
		return []model.Check{{TS: ts, Name: "box.can_connect", Status: model.CheckCrit, Tags: t(),
			Message: i18n.F("box %s (%s) : %v", b.cfg.Name, b.cfg.URL, err).Truncate(2000)}}, i18n.F("erreur : %v", err).String()
	}
	checks := []model.Check{{TS: ts, Name: "box.can_connect", Status: model.CheckOK, Tags: t(),
		Message: i18n.F("%s %s joignable (%s, logiciel %s)", boxLabel(b.cfg.Type), b.cfg.Name, snap.Model, snap.Firmware)}}
	st := "ok"
	if snap.DevicesRead {
		b.devTotal, b.devActive, b.devKnown, b.lastDevices = snap.DevTotal, snap.DevActive, true, now
		if err := b.seen.observe(now, snap.DevIDs); err != nil {
			st = i18n.F("partiel : liste des appareils vus non écrite : %v", err).String()
		}
	}

	if snap.Uptime >= 0 {
		sb.Gauge("box.uptime", "second", snap.Uptime)
	}
	if snap.WANKnown {
		up := 0.0
		st, msg := model.CheckCrit, i18n.F("ligne Internet de la box %s coupée", b.cfg.Name)
		if snap.WANUp {
			up, st, msg = 1, model.CheckOK, i18n.F("ligne Internet de la box %s en service", b.cfg.Name)
		}
		if snap.Media != "" {
			msg = i18n.F("%s (%s)", msg, snap.Media)
		}
		sb.Gauge("box.wan.up", "", up)
		checks = append(checks, model.Check{TS: ts, Name: "box.wan", Status: st, Message: msg, Tags: t()})
	}
	gauge := func(name, unit string, v float64) {
		if v >= 0 {
			sb.Gauge(name, unit, v)
		}
	}
	gauge("box.wan.rate_in", "byte_per_second", snap.RateIn)
	gauge("box.wan.rate_out", "byte_per_second", snap.RateOut)
	gauge("box.wan.bandwidth_in", "bit_per_second", snap.BandIn)
	gauge("box.wan.bandwidth_out", "bit_per_second", snap.BandOut)
	for _, k := range model.SortedKeys(snap.Temps) {
		sb.Gauge("box.temperature", "degree_celsius", snap.Temps[k], "sensor", k)
	}
	for _, k := range model.SortedKeys(snap.Fans) {
		sb.Gauge("box.fan.speed", "rotation_per_minute", snap.Fans[k], "fan", k)
	}
	if b.devKnown {
		sb.Gauge("box.devices.total", "count", float64(b.devTotal))
		sb.Gauge("box.devices.active", "count", float64(b.devActive))
		sb.Gauge("box.devices.new", "count", float64(b.seen.fresh(now)))
	}

	if len(snap.Partial) > 0 {
		msg := i18n.F("%s %s : lecture partielle de ce que la box ouvre (%s) ; dernier relevé complet gardé",
			boxLabel(b.cfg.Type), b.cfg.Name, strings.Join(snap.Partial, " ; "))
		checks = append(checks, model.Check{TS: ts, Name: "box.exposure", Status: model.CheckUnknown, Tags: t(),
			Message: msg.Truncate(2000)})
		return checks, model.Truncate(i18n.F("partiel : %s", strings.Join(snap.Partial, " ; ")).String(), 300)
	}
	res, err := b.tracker.Update(now, snap.Exposure)
	if err != nil {
		return checks, i18n.F("partiel : référence d'exposition non écrite : %v", err).String()
	}
	sb.Gauge("box.exposure.items", "count", float64(len(res.Current)))
	sb.Gauge("box.exposure.new", "count", float64(len(res.New)))
	what := i18n.Raw(boxLabel(b.cfg.Type) + " " + b.cfg.Name)
	checks = append(checks, exposureCheck(ts, "box.exposure", "box-"+b.cfg.Name, what, res, t()))
	b.sendEvents(exposureEvents(ts, "box", "box_exposure", "box-"+b.cfg.Name, what, res, t()))
	return checks, st
}

func (b *Box) sendEvents(evs []model.Event) {
	if len(evs) > 0 && b.post != nil {
		b.post(routeEvents, map[string]any{"events": evs})
	}
}

func boxLabel(typ string) string {
	if typ == config.BoxTypeFreebox {
		return "Freebox"
	}
	return "Livebox"
}

// exposureCheck : avertissement tant qu'un élément exposé n'est pas dans la référence acceptée.
func exposureCheck(ts int64, name, scope string, what i18n.Msg, res exposure.Result, tags map[string]string) model.Check {
	c := model.Check{TS: ts, Name: name, Status: model.CheckOK, Tags: tags}
	switch {
	case len(res.New) > 0:
		c.Status = model.CheckWarn
		c.Message = i18n.F("%s : %d élément(s) ouvert(s) hors de la référence acceptée : %s. Si c'est voulu : "+
			"« hypha-agent exposition accepter %s » sur l'hôte de l'agent.", what, len(res.New), exposure.Labels(res.New, 8), scope).Truncate(2000)
	case len(res.Current) == 0:
		c.Message = i18n.F("%s : rien d'ouvert", what)
	default:
		c.Message = i18n.F("%s : %d élément(s) ouvert(s), tous acceptés : %s", what, len(res.Current),
			exposure.Labels(res.Current, 8)).Truncate(2000)
	}
	return c
}

// exposureEvents : référence posée (liste complète), puis chaque changement.
func exposureEvents(ts int64, source, typ, scope string, what i18n.Msg, res exposure.Result, tags map[string]string) []model.Event {
	var out []model.Event
	key := "exposition:" + scope
	if res.First {
		text := i18n.F("Ouvert au premier relevé, accepté comme référence : rien d'ouvert.")
		if len(res.Current) > 0 {
			text = i18n.F("Ouvert au premier relevé, accepté comme référence : %s.", exposure.Labels(res.Current, 50))
		}
		alert := "info"
		for _, it := range res.Current {
			if it.Risky {
				alert = "warning"
			}
		}
		out = append(out, model.Event{TS: ts, Source: source, Type: typ + "_reference", AlertType: alert, Priority: "normal",
			Title: i18n.F("%s : référence d'exposition posée (%d élément(s))", what, len(res.Current)).Truncate(200),
			Text:  text.Truncate(4000), Tags: tags, AggregationKey: key})
		return out
	}
	if len(res.Added) > 0 {
		out = append(out, model.Event{TS: ts, Source: source, Type: typ + "_change", AlertType: "warning", Priority: "normal",
			Title: i18n.F("%s : %d nouvel(s) élément(s) ouvert(s)", what, len(res.Added)).Truncate(200),
			Text:  i18n.F("Ouvert depuis le relevé précédent : %s.", exposure.Labels(res.Added, 50)).Truncate(4000), Tags: tags, AggregationKey: key})
	}
	if len(res.Removed) > 0 {
		out = append(out, model.Event{TS: ts, Source: source, Type: typ + "_change", AlertType: "info", Priority: "low",
			Title: i18n.F("%s : %d élément(s) fermé(s)", what, len(res.Removed)).Truncate(200),
			Text:  i18n.F("Fermé depuis le relevé précédent : %s.", exposure.Labels(res.Removed, 50)).Truncate(4000), Tags: tags, AggregationKey: key})
	}
	return out
}

// ── HTTP vers la box : certificat retenu au premier contact ───────────────────────────────────

// boxHTTP : client d'une box. Le certificat de la box n'est signé par aucune autorité publique
// (Free, Orange) : l'agent retient au premier contact la clé de l'autorité qui le signe (ou du
// certificat lui-même) et le nom du certificat, puis refuse tout autre couple.
type boxHTTP struct {
	base    string
	client  *http.Client
	store   *state.Store
	file    string
	cfgPin  string
	mu      sync.Mutex
	pin     boxPin
	pending []boxPin // retenus pendant ce passage, annoncés par événement
}

type boxPin struct {
	Pin  string `json:"pin"`
	Name string `json:"name"`
}

func newBoxHTTP(cfg config.BoxConfig, store *state.Store) *boxHTTP {
	h := &boxHTTP{base: cfg.URL, store: store, file: "box-" + cfg.Name + "-tls.json", cfgPin: cfg.TLSPin}
	if store != nil {
		_ = store.ReadJSON(h.file, &h.pin)
	}
	jar, _ := cookiejar.New(nil)
	tr := &http.Transport{
		Proxy:               nil, // box du réseau local : jamais par un mandataire
		TLSHandshakeTimeout: cfg.Timeout.D(),
		MaxIdleConnsPerHost: 2,
		IdleConnTimeout:     90 * time.Second,
		TLSClientConfig: &tls.Config{
			MinVersion: tls.VersionTLS12,
			// La vérification par les autorités du système échouerait toujours : elle est remplacée
			// par VerifyConnection (chaîne cohérente, date, clé de l'autorité et nom retenus).
			InsecureSkipVerify: true, //nolint:gosec
			VerifyConnection:   h.verify,
		},
	}
	h.client = &http.Client{Transport: tr, Jar: jar, Timeout: cfg.Timeout.D(),
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	return h
}

// spkiPin : empreinte « sha256/<base64> » de la clé publique d'un certificat.
func spkiPin(c *x509.Certificate) string {
	s := sha256.Sum256(c.RawSubjectPublicKeyInfo)
	return "sha256/" + base64.StdEncoding.EncodeToString(s[:])
}

func (h *boxHTTP) verify(cs tls.ConnectionState) error {
	certs := cs.PeerCertificates
	if len(certs) == 0 {
		return i18n.Errorf("aucun certificat présenté")
	}
	leaf := certs[0]
	now := time.Now()
	if now.After(leaf.NotAfter) || now.Before(leaf.NotBefore) {
		return i18n.Errorf("certificat de la box hors de sa période de validité (%s à %s)",
			leaf.NotBefore.Format("2006-01-02"), leaf.NotAfter.Format("2006-01-02"))
	}
	// Clé retenue : celle de l'autorité qui a signé le certificat de la box, si elle est présentée
	// (Freebox : intermédiaire de Free, qui survit aux renouvellements trimestriels) ; sinon celle du
	// certificat lui-même (Livebox 7 : chaîne présentée sans l'autorité qui signe, certificat
	// valable jusqu'en 2040).
	top := leaf
	for _, c := range certs[1:] {
		if leaf.CheckSignatureFrom(c) == nil {
			top = c
			break
		}
	}
	got := boxPin{Pin: spkiPin(top), Name: leaf.Subject.CommonName}
	h.mu.Lock()
	defer h.mu.Unlock()
	want := h.pin
	if h.cfgPin != "" {
		want.Pin = h.cfgPin
	}
	switch {
	case want.Pin == "":
		h.pin = got
		h.pending = append(h.pending, got)
		if h.store != nil && !h.store.ReadOnly {
			_ = h.store.WriteJSON(h.file, got)
		}
		return nil
	case got.Pin != want.Pin:
		return i18n.Errorf("autorité du certificat de la box changée (%s, retenue %s) : box remplacée ? Si oui, supprimez %s ou posez tls_pin",
			got.Pin, want.Pin, h.pinPath())
	case want.Name != "" && got.Name != want.Name:
		return i18n.Errorf("nom du certificat de la box changé (%q, retenu %q) : box remplacée ? Si oui, supprimez %s",
			got.Name, want.Name, h.pinPath())
	}
	if want.Name == "" { // tls_pin posé dans la conf : le nom est retenu au premier contact
		h.pin.Name = got.Name
		if h.pin.Pin == "" {
			h.pin.Pin = got.Pin
		}
		if h.store != nil && !h.store.ReadOnly {
			_ = h.store.WriteJSON(h.file, h.pin)
		}
	}
	return nil
}

func (h *boxHTTP) pinPath() string {
	if h.store == nil {
		return h.file
	}
	return h.store.Path(h.file)
}

func (h *boxHTTP) takeEvents(now time.Time, t func(kv ...string) map[string]string) [][]model.Event {
	h.mu.Lock()
	defer h.mu.Unlock()
	var out [][]model.Event
	for _, p := range h.pending {
		out = append(out, []model.Event{{TS: model.Ms(now), Source: "box", Type: "box_tls_pinned", AlertType: "info", Priority: "low",
			Title: i18n.F("Certificat de la box retenu"), Tags: t(),
			Text: i18n.F("Premier contact en HTTPS : autorité %s, certificat %q. Tout autre certificat sera refusé.", p.Pin, p.Name)}})
	}
	h.pending = nil
	return out
}

// do envoie une requête et rend le corps (4 Mio au plus).
func (h *boxHTTP) do(ctx context.Context, method, path string, body []byte, hdr map[string]string) (int, []byte, error) {
	code, _, data, err := h.doH(ctx, method, path, body, hdr)
	return code, data, err
}

// doH : comme do, avec les en-têtes de la réponse.
func (h *boxHTTP) doH(ctx context.Context, method, path string, body []byte, hdr map[string]string) (int, http.Header, []byte, error) {
	var rd io.Reader
	if body != nil {
		rd = bytes.NewReader(body)
	}
	req, err := http.NewRequestWithContext(ctx, method, h.base+path, rd)
	if err != nil {
		return 0, nil, nil, err
	}
	for k, v := range hdr {
		req.Header.Set(k, v)
	}
	resp, err := h.client.Do(req)
	if err != nil {
		return 0, nil, nil, cleanBoxErr(err)
	}
	defer resp.Body.Close()
	data, err := io.ReadAll(io.LimitReader(resp.Body, boxMaxBody+1))
	if err != nil {
		return resp.StatusCode, resp.Header, nil, err
	}
	if len(data) > boxMaxBody {
		return resp.StatusCode, resp.Header, nil, i18n.Errorf("réponse de %s au-delà de 4 Mio", path)
	}
	return resp.StatusCode, resp.Header, data, nil
}

// rawCookies : paires « nom=valeur » des en-têtes Set-Cookie, telles quelles. La Livebox nomme
// son cookie de session « <empreinte>/sessid » : la barre oblique le rend invalide pour net/http,
// qui l'écarterait sans bruit.
func rawCookies(h http.Header) string {
	var out []string
	for _, c := range h.Values("Set-Cookie") {
		pair, _, _ := strings.Cut(c, ";")
		if pair = strings.TrimSpace(pair); strings.Contains(pair, "=") {
			out = append(out, pair)
		}
	}
	return strings.Join(out, "; ")
}

// cleanBoxErr retire l'URL complète des erreurs du client (elle répète l'adresse déjà connue).
func cleanBoxErr(err error) error {
	var ue interface{ Unwrap() error }
	if errors.As(err, &ue) && strings.Contains(err.Error(), "://") {
		if inner := ue.Unwrap(); inner != nil {
			return inner
		}
	}
	return err
}

// readFileLimited lit un fichier de n octets au plus.
func readFileLimited(path string, n int64) ([]byte, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	data, err := io.ReadAll(io.LimitReader(f, n+1))
	if err != nil {
		return nil, err
	}
	if int64(len(data)) > n {
		return nil, i18n.Errorf("%s : plus de %d octets", path, n)
	}
	return data, nil
}

// readBoxSecret lit un fichier de secret (600, root) ; la première ligne non vide.
func readBoxSecret(path string) (string, error) {
	if err := secretFileProblem(path); err != nil {
		return "", err
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return "", err
	}
	for _, line := range strings.Split(string(data), "\n") {
		if s := strings.TrimSpace(line); s != "" {
			return s, nil
		}
	}
	return "", i18n.Errorf("%s vide", path)
}
