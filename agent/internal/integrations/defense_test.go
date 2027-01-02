package integrations

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha1" //nolint:gosec
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/hex"
	"encoding/json"
	"io"
	"math/big"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
	"s33d.fr/hypha/agent/internal/state"
)

// Données d'essai synthétiques : adresses des plages de documentation (RFC 5737) et d'un réseau
// local fictif, aucune trace d'un parc réel.

func defTags(kv ...string) map[string]string {
	m := map[string]string{"host": "essai"}
	for i := 0; i+1 < len(kv); i += 2 {
		m[kv[i]] = kv[i+1]
	}
	return m
}

type postSink struct {
	mu     sync.Mutex
	events []model.Event
}

func (p *postSink) post(route string, f map[string]any) {
	p.mu.Lock()
	defer p.mu.Unlock()
	if evs, ok := f["events"].([]model.Event); ok {
		p.events = append(p.events, evs...)
	}
}

func (p *postSink) take() []model.Event {
	p.mu.Lock()
	defer p.mu.Unlock()
	e := p.events
	p.events = nil
	return e
}

func checkByName(cs []model.Check, name string) *model.Check {
	for i := range cs {
		if cs[i].Name == name {
			return &cs[i]
		}
	}
	return nil
}

func seriesValue(ss []model.Series, metric string, kv ...string) (float64, bool) {
	for _, s := range ss {
		if s.Metric != metric {
			continue
		}
		ok := true
		for i := 0; i+1 < len(kv); i += 2 {
			if s.Tags[kv[i]] != kv[i+1] {
				ok = false
			}
		}
		if ok {
			return s.Points[0].Value, true
		}
	}
	return 0, false
}

// selfCert : certificat autosigné de nom cn (la box simulée).
func selfCert(t *testing.T, cn string) tls.Certificate {
	t.Helper()
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	tpl := &x509.Certificate{SerialNumber: big.NewInt(time.Now().UnixNano()), Subject: pkix.Name{CommonName: cn},
		NotBefore: time.Now().Add(-time.Hour), NotAfter: time.Now().Add(24 * time.Hour), IsCA: true, BasicConstraintsValid: true,
		KeyUsage: x509.KeyUsageDigitalSignature | x509.KeyUsageCertSign, IPAddresses: []net.IP{net.ParseIP("127.0.0.1")}}
	der, err := x509.CreateCertificate(rand.Reader, tpl, tpl, &key.PublicKey, key)
	if err != nil {
		t.Fatal(err)
	}
	return tls.Certificate{Certificate: [][]byte{der}, PrivateKey: key}
}

func tlsServer(t *testing.T, cn string, h http.Handler) *httptest.Server {
	srv := httptest.NewUnstartedServer(h)
	srv.TLS = &tls.Config{Certificates: []tls.Certificate{selfCert(t, cn)}}
	srv.StartTLS()
	t.Cleanup(srv.Close)
	return srv
}

// ── Freebox simulée ──────────────────────────────────────────────────────────────────────────

type fakeFreebox struct {
	mu        sync.Mutex
	token     string
	challenge string
	session   string
	redirs    []map[string]any
	dmz       bool
	dmzFail   bool
	logins    int
}

func (f *fakeFreebox) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	f.mu.Lock()
	defer f.mu.Unlock()
	ok := func(res any) {
		out := map[string]any{"success": true}
		if res != nil {
			out["result"] = res
		}
		_ = json.NewEncoder(w).Encode(out)
	}
	p := r.URL.Path
	switch p {
	case "/api_version":
		_ = json.NewEncoder(w).Encode(map[string]any{"api_version": "16.1", "api_base_url": "/api/", "box_model_name": "Freebox v7 (r1)"})
		return
	case "/api/v16/login/":
		ok(map[string]any{"logged_in": false, "challenge": f.challenge})
		return
	case "/api/v16/login/session/":
		var b map[string]string
		_ = json.NewDecoder(r.Body).Decode(&b)
		m := hmac.New(sha1.New, []byte(f.token))
		m.Write([]byte(f.challenge))
		if b["password"] != hex.EncodeToString(m.Sum(nil)) || b["app_id"] != "fr.essai.hypha" {
			w.WriteHeader(http.StatusForbidden)
			_ = json.NewEncoder(w).Encode(map[string]any{"success": false, "error_code": "invalid_token", "msg": "Jeton invalide"})
			return
		}
		f.logins++
		f.session = "sess-" + time.Now().Format("150405.000000")
		ok(map[string]any{"session_token": f.session})
		return
	}
	if r.Header.Get("X-Fbx-App-Auth") != f.session || f.session == "" {
		w.WriteHeader(http.StatusForbidden)
		_ = json.NewEncoder(w).Encode(map[string]any{"success": false, "error_code": "auth_required", "msg": "Authentification requise"})
		return
	}
	switch p {
	case "/api/v16/connection/":
		ok(map[string]any{"type": "ethernet", "state": "up", "media": "ftth", "rate_down": 2232317, "rate_up": 31628,
			"bandwidth_down": 10000000000, "bandwidth_up": 900000000, "ipv4": "198.51.100.20"})
	case "/api/v16/system/":
		ok(map[string]any{"uptime_val": 3746227, "firmware_version": "4.13.1", "model_info": map[string]any{"pretty_name": "Freebox v7 (r1)"},
			"sensors": []any{map[string]any{"id": "temp_cpu_ap", "value": 69}, map[string]any{"id": "temp_hdd1", "value": 36}},
			"fans":    []any{map[string]any{"id": "fan0_speed", "value": 1512}}})
	case "/api/v16/fw/redir/":
		ok(f.redirs)
	case "/api/v16/fw/dmz/":
		if f.dmzFail {
			w.WriteHeader(http.StatusInternalServerError)
			_ = json.NewEncoder(w).Encode(map[string]any{"success": false, "error_code": "internal_error", "msg": "Erreur interne"})
			return
		}
		ok(map[string]any{"enabled": f.dmz, "ip": "172.24.77.9"})
	case "/api/v16/upnpigd/config/":
		ok(map[string]any{"enabled": false, "version": 1})
	case "/api/v16/upnpigd/redir/":
		ok(nil) // la vraie box omet « result » quand la liste est vide
	case "/api/v16/fw/incoming/":
		ok([]any{map[string]any{"id": "https", "type": "tcp", "in_port": 16000, "active": true, "enabled": true},
			map[string]any{"id": "ftp", "type": "tcp", "in_port": 12000, "active": false, "enabled": false}})
	case "/api/v16/connection/ipv6/config/":
		ok(map[string]any{"ipv6_enabled": true, "ipv6_firewall": true})
	case "/api/v16/lan/browser/interfaces/":
		ok([]any{map[string]any{"name": "pub", "host_count": 3}, map[string]any{"name": "wifiguest", "host_count": 0}})
	case "/api/v16/lan/browser/pub/":
		ok([]any{map[string]any{"active": true, "id": "ether-02:00:00:00:00:01", "l2ident": map[string]any{"id": "02:00:00:00:00:01", "type": "mac_address"}},
			map[string]any{"active": false, "id": "ether-02:00:00:00:00:02", "l2ident": map[string]any{"id": "02:00:00:00:00:02", "type": "mac_address"}},
			map[string]any{"active": true, "id": "ether-02:00:00:00:00:03", "l2ident": map[string]any{"id": "02:00:00:00:00:03", "type": "mac_address"}}})
	default:
		w.WriteHeader(http.StatusNotFound)
		_ = json.NewEncoder(w).Encode(map[string]any{"success": false, "error_code": "invalid_request", "msg": p})
	}
}

func writeSecret(t *testing.T, dir, name, content string) string {
	p := filepath.Join(dir, name)
	if err := os.WriteFile(p, []byte(content), 0o600); err != nil {
		t.Fatal(err)
	}
	return p
}

func TestFreeboxExposure(t *testing.T) {
	fb := &fakeFreebox{token: "jeton-essai", challenge: "defi-123", redirs: []map[string]any{
		{"enabled": true, "valid": true, "ip_proto": "tcp", "wan_port_start": 443, "wan_port_end": 443, "lan_ip": "172.24.77.3",
			"lan_port": 443, "src_ip": "0.0.0.0", "comment": "HTTPS"},
		{"enabled": false, "ip_proto": "tcp", "wan_port_start": 22, "wan_port_end": 22, "lan_ip": "172.24.77.4", "lan_port": 22},
	}}
	srv := tlsServer(t, "abcd1234.fbxos.example", fb)
	dir := t.TempDir()
	tok := writeSecret(t, dir, "freebox.token", `{"app_id": "fr.essai.hypha", "app_token": "jeton-essai"}`+"\n")
	store := &state.Store{Dir: dir}
	sink := &postSink{}
	cfg := config.BoxConfig{Name: "freebox", Type: "freebox", URL: srv.URL, AppID: "fr.s33d.hypha", AppTokenFile: tok,
		Interval: config.Duration(time.Minute), DevicesInterval: config.Duration(5 * time.Minute), Timeout: config.Duration(5 * time.Second)}
	b := newBox(cfg, Deps{Post: sink.post, Store: store})
	now := time.Now()
	run := func() ([]model.Series, []model.Check, string) {
		sb := model.NewSeriesBuilder(model.Ms(now), defTags)
		cs, st := b.collect(context.Background(), now, sb, defTags)
		return sb.Series(), cs, st
	}

	ss, cs, st := run()
	if st != "ok" {
		t.Fatalf("état %q", st)
	}
	if c := checkByName(cs, "box.can_connect"); c == nil || c.Status != model.CheckOK {
		t.Fatalf("box.can_connect : %+v", c)
	}
	if c := checkByName(cs, "box.wan"); c == nil || c.Status != model.CheckOK || !strings.Contains(c.Message.String(), "ftth") {
		t.Fatalf("box.wan : %+v", c)
	}
	c := checkByName(cs, "box.exposure")
	if c == nil || c.Status != model.CheckOK || !strings.Contains(c.Message.String(), "redirection tcp/443 → 172.24.77.3:443 (HTTPS)") ||
		!strings.Contains(c.Message.String(), "accès à distance à Freebox OS en HTTPS sur tcp/16000") || strings.Contains(c.Message.String(), "tcp/22") {
		t.Fatalf("box.exposure au premier relevé : %+v", c)
	}
	for metric, want := range map[string]float64{"box.wan.up": 1, "box.wan.rate_in": 2232317, "box.wan.bandwidth_out": 900000000,
		"box.uptime": 3746227, "box.devices.total": 3, "box.devices.active": 2, "box.devices.new": 0, "box.exposure.items": 2, "box.exposure.new": 0} {
		if v, ok := seriesValue(ss, metric, "box", "freebox", "box_type", "freebox"); !ok || v != want {
			t.Errorf("%s = %v (%v), attendu %v", metric, v, ok, want)
		}
	}
	if v, ok := seriesValue(ss, "box.temperature", "sensor", "temp_cpu_ap"); !ok || v != 69 {
		t.Errorf("box.temperature = %v", v)
	}
	evs := sink.take()
	var ref, pin bool
	for _, e := range evs {
		ref = ref || e.Type == "box_exposure_reference" && strings.Contains(e.Text.String(), "tcp/443")
		pin = pin || e.Type == "box_tls_pinned" && strings.Contains(e.Text.String(), "abcd1234.fbxos.example")
	}
	if !ref || !pin {
		t.Fatalf("événements du premier relevé : %+v", evs)
	}
	if strings.Contains(string(mustJSON(evs)), "198.51.100.20") {
		t.Fatal("l'adresse publique de la box ne doit pas partir")
	}

	// Une redirection apparaît, la zone exposée est activée : avertissement et événement.
	fb.mu.Lock()
	fb.redirs = append(fb.redirs, map[string]any{"enabled": true, "ip_proto": "udp", "wan_port_start": 5000, "wan_port_end": 5010,
		"lan_ip": "172.24.77.5", "lan_port": 5000, "src_ip": "203.0.113.7", "comment": "jeu"})
	fb.dmz = true
	fb.session = "" // session expirée côté box : l'agent doit en rouvrir une
	fb.mu.Unlock()
	now = now.Add(time.Minute)
	ss, cs, _ = run()
	c = checkByName(cs, "box.exposure")
	if c == nil || c.Status != model.CheckWarn || !strings.Contains(c.Message.String(), "redirection udp/5000-5010 → 172.24.77.5:5000 (jeu), réservé à la source 203.0.113.7") ||
		!strings.Contains(c.Message.String(), "zone exposée (DMZ) vers 172.24.77.9") || !strings.Contains(c.Message.String(), "exposition accepter box-freebox") {
		t.Fatalf("box.exposure après ouverture : %+v", c)
	}
	if v, _ := seriesValue(ss, "box.exposure.new"); v != 2 {
		t.Fatalf("box.exposure.new = %v", v)
	}
	evs = sink.take()
	if len(evs) != 1 || evs[0].Type != "box_exposure_change" || evs[0].AlertType != "warning" {
		t.Fatalf("événement de changement : %+v", evs)
	}

	// Acceptation par la commande : l'agent relit la référence.
	time.Sleep(20 * time.Millisecond)
	acc, err := exposure.Accept(dir, "box-freebox", now)
	if err != nil || len(acc) != 2 {
		t.Fatalf("Accept : %v %v", acc, err)
	}
	now = now.Add(time.Minute)
	_, cs, _ = run()
	if c := checkByName(cs, "box.exposure"); c.Status != model.CheckOK {
		t.Fatalf("après acceptation : %+v", c)
	}
	if evs := sink.take(); len(evs) != 0 {
		t.Fatalf("aucun événement attendu : %+v", evs)
	}

	// Lecture de la zone exposée en échec : relevé partiel, ni fermeture ni événement ; puis retour.
	fb.mu.Lock()
	fb.dmzFail = true
	fb.mu.Unlock()
	now = now.Add(time.Minute)
	_, cs, st = run()
	if c := checkByName(cs, "box.exposure"); c == nil || c.Status != model.CheckUnknown || !strings.Contains(c.Message.String(), "lecture partielle") ||
		!strings.HasPrefix(st, "partiel") {
		t.Fatalf("lecture partielle : %+v %q", c, st)
	}
	if evs := sink.take(); len(evs) != 0 {
		t.Fatalf("aucun événement sur une lecture partielle : %+v", evs)
	}
	fb.mu.Lock()
	fb.dmzFail = false
	fb.mu.Unlock()
	now = now.Add(time.Minute)
	_, cs, _ = run()
	if c := checkByName(cs, "box.exposure"); c.Status != model.CheckOK {
		t.Fatalf("après la lecture partielle : %+v", c)
	}
	if evs := sink.take(); len(evs) != 0 {
		t.Fatalf("la zone exposée n'a jamais été fermée : aucun événement attendu : %+v", evs)
	}

	// Le certificat de la box change : lecture refusée.
	b2 := newBox(cfg, Deps{Post: sink.post, Store: store})
	other := tlsServer(t, "autre.fbxos.example", fb)
	b2.http.base = other.URL
	sb := model.NewSeriesBuilder(model.Ms(now), defTags)
	cs, st = b2.collect(context.Background(), now, sb, defTags)
	if c := checkByName(cs, "box.can_connect"); c == nil || c.Status != model.CheckCrit || !strings.Contains(c.Message.String(), "autorité du certificat de la box changée") {
		t.Fatalf("certificat changé : %+v %q", c, st)
	}
}

func mustJSON(v any) []byte { b, _ := json.Marshal(v); return b }

func TestFreeboxBadToken(t *testing.T) {
	fb := &fakeFreebox{token: "bon", challenge: "x"}
	srv := tlsServer(t, "x.fbxos.example", fb)
	dir := t.TempDir()
	tok := writeSecret(t, dir, "t", "mauvais\n")
	cfg := config.BoxConfig{Name: "fb", Type: "freebox", URL: srv.URL, AppID: "fr.essai.hypha", AppTokenFile: tok,
		Interval: config.Duration(time.Minute), DevicesInterval: config.Duration(5 * time.Minute), Timeout: config.Duration(5 * time.Second)}
	b := newBox(cfg, Deps{})
	sb := model.NewSeriesBuilder(0, defTags)
	cs, _ := b.collect(context.Background(), time.Now(), sb, defTags)
	if c := checkByName(cs, "box.can_connect"); c == nil || c.Status != model.CheckCrit || !strings.Contains(c.Message.String(), "jeton d'application refusé") {
		t.Fatalf("%+v", cs)
	}
}

// ── Livebox simulée ──────────────────────────────────────────────────────────────────────────

type fakeLivebox struct {
	mu       sync.Mutex
	logins   int
	password string
	upnp     bool
	rules    map[string]any
	devices  []any // nil : trois appareils
}

func (l *fakeLivebox) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	l.mu.Lock()
	defer l.mu.Unlock()
	var req struct {
		Service, Method string
		Parameters      map[string]any
	}
	body, _ := io.ReadAll(r.Body)
	_ = json.Unmarshal(body, &req)
	if r.URL.Path != "/ws" || r.Header.Get("Content-Type") != sahType {
		w.WriteHeader(http.StatusNotFound)
		return
	}
	if req.Method == "createContext" {
		l.logins++
		if r.Header.Get("Authorization") != "X-Sah-Login" || req.Parameters["password"] != l.password {
			w.WriteHeader(http.StatusUnauthorized)
			_, _ = w.Write([]byte(`{"status":null,"errors":[{"error":13,"description":"Permission denied"}]}`))
			return
		}
		// Nom de cookie avec « / », comme la vraie Livebox : net/http l'écarterait.
		w.Header().Add("Set-Cookie", "53d6essai/sessid=cookie-essai; path=/; SameSite=Strict; HttpOnly")
		_, _ = w.Write([]byte(`{"status":0,"data":{"contextID":"ctx-essai","username":"admin"}}`))
		return
	}
	if r.Header.Get("X-Context") != "ctx-essai" || r.Header.Get("Authorization") != "X-Sah ctx-essai" ||
		r.Header.Get("Cookie") != "53d6essai/sessid=cookie-essai" {
		w.WriteHeader(http.StatusUnauthorized)
		return
	}
	res := func(status any) {
		_ = json.NewEncoder(w).Encode(map[string]any{"result": map[string]any{"status": status}})
	}
	switch req.Service + "." + req.Method {
	case "DeviceInfo.get":
		res(map[string]any{"ProductClass": "Livebox 7", "SoftwareVersion": "SG70-essai", "UpTime": 3780066})
	case "NMC.getWANStatus":
		_ = json.NewEncoder(w).Encode(map[string]any{"result": map[string]any{"status": true,
			"data": map[string]any{"WanState": "up", "LinkType": "xgs-pon"}}})
	case "Firewall.getPortForwarding":
		if req.Parameters["origin"] == "upnp" {
			res(map[string]any{})
		} else {
			res(l.rules)
		}
	case "Firewall.getDMZ", "Firewall.getPinhole":
		res(map[string]any{})
	case "Firewall.getFirewallLevel":
		res("Medium")
	case "Firewall.getFirewallIPv6Level":
		res("Off")
	case "UPnP-IGD.get":
		res(map[string]any{"Enable": l.upnp})
	case "RemoteAccess.get":
		res(map[string]any{"Enable": false, "Port": 0, "Protocol": "HTTPS"})
	case "Devices.get":
		if l.devices != nil {
			res(l.devices)
			return
		}
		res([]any{map[string]any{"Active": true, "Key": "02:00:00:00:00:01", "PhysAddress": "02:00:00:00:00:01"},
			map[string]any{"Active": true, "Key": "02:00:00:00:00:02", "PhysAddress": "02:00:00:00:00:02"},
			map[string]any{"Active": false, "Key": "02:00:00:00:00:03", "PhysAddress": "02:00:00:00:00:03"}})
	default:
		_, _ = w.Write([]byte(`{"result":{"status":null,"errors":[{"error":196618,"description":"Object or parameter not found"}]}}`))
	}
}

func TestLiveboxExposure(t *testing.T) {
	lb := &fakeLivebox{password: "secret-essai", rules: map[string]any{
		"webui_IMAPS": map[string]any{"Id": "webui_IMAPS", "Origin": "webui", "Description": "IMAPS", "Status": "Enabled",
			"Protocol": "6", "ExternalPort": "993", "InternalPort": "993", "DestinationIPAddress": "172.24.77.106", "Enable": true},
		"webui_OFF": map[string]any{"Id": "webui_OFF", "Status": "Disabled", "Protocol": "17", "ExternalPort": "53",
			"InternalPort": "53", "DestinationIPAddress": "172.24.77.5", "Enable": false},
	}}
	srv := tlsServer(t, "000000-Livebox 7-ESSAI", lb)
	dir := t.TempDir()
	pw := writeSecret(t, dir, "livebox.pass", "secret-essai\n")
	sink := &postSink{}
	cfg := config.BoxConfig{Name: "livebox", Type: "livebox", URL: srv.URL, Username: "admin", PasswordFile: pw,
		Interval: config.Duration(time.Minute), DevicesInterval: config.Duration(5 * time.Minute), Timeout: config.Duration(5 * time.Second)}
	b := newBox(cfg, Deps{Post: sink.post, Store: &state.Store{Dir: dir}})
	now := time.Now()
	sb := model.NewSeriesBuilder(model.Ms(now), defTags)
	cs, st := b.collect(context.Background(), now, sb, defTags)
	if st != "ok" {
		t.Fatalf("état %q : %+v", st, cs)
	}
	c := checkByName(cs, "box.exposure")
	if c == nil || !strings.Contains(c.Message.String(), "redirection tcp/993 → 172.24.77.106:993 (IMAPS)") ||
		!strings.Contains(c.Message.String(), "pare-feu IPv6 de la Livebox coupé") || strings.Contains(c.Message.String(), "udp/53") {
		t.Fatalf("box.exposure : %+v", c)
	}
	if c := checkByName(cs, "box.wan"); c == nil || c.Status != model.CheckOK {
		t.Fatalf("box.wan : %+v", c)
	}
	for metric, want := range map[string]float64{"box.devices.total": 3, "box.devices.active": 2, "box.uptime": 3780066, "box.exposure.items": 2} {
		if v, ok := seriesValue(sb.Series(), metric, "box_type", "livebox"); !ok || v != want {
			t.Errorf("%s = %v (%v)", metric, v, ok)
		}
	}
	if evs := sink.take(); len(evs) < 2 || evs[len(evs)-1].AlertType != "warning" {
		t.Fatalf("référence avec un réglage à risque : avertissement attendu : %+v", evs)
	}
	// UPnP activé sur la box : avertissement.
	lb.mu.Lock()
	lb.upnp = true
	lb.mu.Unlock()
	now = now.Add(time.Minute)
	cs, _ = b.collect(context.Background(), now, model.NewSeriesBuilder(model.Ms(now), defTags), defTags)
	if c := checkByName(cs, "box.exposure"); c.Status != model.CheckWarn || !strings.Contains(c.Message.String(), "UPnP actif") {
		t.Fatalf("UPnP : %+v", c)
	}
	// Mot de passe refusé : une seule tentative, puis pause.
	lb2 := &fakeLivebox{password: "autre"}
	srv2 := tlsServer(t, "x", lb2)
	cfg.URL = srv2.URL
	b2 := newBox(cfg, Deps{})
	for i := 0; i < 3; i++ {
		cs, _ = b2.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	}
	if lb2.logins != 1 || !strings.Contains((checkByName(cs, "box.can_connect").Message).String(), "nouvel essai après") {
		t.Fatalf("pause après refus : %d connexions, %+v", lb2.logins, cs)
	}
}

// Appareils jamais vus : le premier relevé pose la liste ; un appareil oublié puis réappris par la
// box n'est pas nouveau ; un appareil jamais vu compte une heure ; la liste survit au redémarrage de
// l'agent ; aucune adresse ne part.
func TestBoxDevicesNew(t *testing.T) {
	dev := func(mac string, active bool) any {
		return map[string]any{"Active": active, "Key": strings.ToUpper(mac), "PhysAddress": strings.ToUpper(mac)}
	}
	base := []any{dev("02:00:00:00:00:01", true), dev("02:00:00:00:00:02", true), dev("02:00:00:00:00:03", false)}
	lb := &fakeLivebox{password: "secret-essai", devices: base}
	srv := tlsServer(t, "000000-Livebox 7-ESSAI", lb)
	dir := t.TempDir()
	pw := writeSecret(t, dir, "livebox.pass", "secret-essai\n")
	sink := &postSink{}
	cfg := config.BoxConfig{Name: "livebox", Type: "livebox", URL: srv.URL, Username: "admin", PasswordFile: pw,
		Interval: config.Duration(time.Minute), DevicesInterval: config.Duration(5 * time.Minute), Timeout: config.Duration(5 * time.Second)}
	deps := Deps{Post: sink.post, Store: &state.Store{Dir: dir}}
	b := newBox(cfg, deps)
	now := time.Now()
	read := func(devs []any) float64 {
		t.Helper()
		lb.mu.Lock()
		lb.devices = devs
		lb.mu.Unlock()
		now = now.Add(5 * time.Minute)
		sb := model.NewSeriesBuilder(model.Ms(now), defTags)
		if _, st := b.collect(context.Background(), now, sb, defTags); st != "ok" {
			t.Fatalf("état %q", st)
		}
		v, ok := seriesValue(sb.Series(), "box.devices.new", "box", "livebox")
		if !ok {
			t.Fatal("box.devices.new absent")
		}
		return v
	}
	if v := read(base); v != 0 {
		t.Fatalf("premier relevé : %v", v)
	}
	if v := read(base[:2]); v != 0 { // la box oublie un appareil…
		t.Fatalf("appareil oublié : %v", v)
	}
	if v := read(base); v != 0 { // … puis le réapprend
		t.Fatalf("appareil réappris : %v", v)
	}
	withNew := append(append([]any{}, base...), dev("02:00:00:00:00:99", true))
	if v := read(withNew); v != 1 {
		t.Fatalf("appareil jamais vu : %v", v)
	}
	b = newBox(cfg, deps) // redémarrage de l'agent : la liste est relue
	if v := read(withNew); v != 1 {
		t.Fatalf("après redémarrage : %v", v)
	}
	now = now.Add(time.Hour)
	if v := read(withNew); v != 0 {
		t.Fatalf("une heure après : %v", v)
	}
	data, err := os.ReadFile(filepath.Join(dir, "appareils-livebox.json"))
	if err != nil || strings.Contains(strings.ToLower(string(data)), "02:00:00") {
		t.Fatalf("fichier des appareils : %v %s", err, data)
	}
	if strings.Contains(string(mustJSON(sink.take())), "02:00:00") {
		t.Fatal("une adresse d'appareil est partie")
	}
}

// ── Suivi d'exposition ───────────────────────────────────────────────────────────────────────

func TestExposureTracker(t *testing.T) {
	dir := t.TempDir()
	store := &state.Store{Dir: dir}
	tr := exposure.New(store, "listeners")
	now := time.Now()
	a := exposure.Item{Key: "tcp/22", Label: i18n.Todo("tcp/22")}
	b := exposure.Item{Key: "tcp/8080", Label: i18n.Todo("tcp/8080")}
	res, err := tr.Update(now, []exposure.Item{a})
	if err != nil || !res.First || len(res.Current) != 1 || len(res.New) != 0 {
		t.Fatalf("premier relevé : %+v %v", res, err)
	}
	res, _ = tr.Update(now, []exposure.Item{a, b})
	if res.First || len(res.New) != 1 || len(res.Added) != 1 {
		t.Fatalf("ajout : %+v", res)
	}
	res, _ = tr.Update(now, []exposure.Item{a, b})
	if len(res.New) != 1 || len(res.Added) != 0 {
		t.Fatalf("toujours là, toujours nouveau, plus d'ajout : %+v", res)
	}
	res, _ = tr.Update(now, []exposure.Item{a})
	if len(res.New) != 0 || len(res.Removed) != 1 {
		t.Fatalf("fermé : l'alerte tombe : %+v", res)
	}
	// État perdu : nouvelle référence, annoncée.
	_ = os.Remove(store.Path(exposure.FileName("listeners")))
	res, _ = tr.Update(now, []exposure.Item{a, b})
	if !res.First || len(res.Current) != 2 {
		t.Fatalf("état perdu : %+v", res)
	}
	// Lecture seule : rien d'écrit.
	ro := exposure.New(&state.Store{Dir: filepath.Join(dir, "ro"), ReadOnly: true}, "listeners")
	if _, err := ro.Update(now, []exposure.Item{a}); err != nil {
		t.Fatal(err)
	}
	if _, err := os.Stat(filepath.Join(dir, "ro")); !os.IsNotExist(err) {
		t.Fatal("rien ne doit être écrit en lecture seule")
	}
	files, err := exposure.List(dir)
	if err != nil || len(files) != 1 || files[0].Scope != "listeners" {
		t.Fatalf("List : %+v %v", files, err)
	}
}

// ── Ports en écoute ──────────────────────────────────────────────────────────────────────────

func TestListenItems(t *testing.T) {
	ip := net.ParseIP
	socks := []listenSock{
		{Proto: "tcp", Addr: ip("0.0.0.0"), Port: 22, Process: "sshd"},
		{Proto: "tcp", Addr: ip("::"), Port: 22, Process: "sshd"},
		{Proto: "tcp", Addr: ip("127.0.0.1"), Port: 8125, Process: "hypha-agent"},
		{Proto: "tcp", Addr: ip("::1"), Port: 5432, Process: "postgres"},
		{Proto: "tcp", Addr: ip("172.24.77.10"), Port: 443, Process: "nginx"},
		{Proto: "udp", Addr: ip("0.0.0.0"), Port: 514, Process: "hypha-agent"},
		{Proto: "udp", Addr: ip("0.0.0.0"), Port: 41000, Process: "chronyd"},
		{Proto: "tcp", Addr: ip("0.0.0.0"), Port: 45123, Process: "rpc.statd"},
		{Proto: "udp", Addr: ip("0.0.0.0"), Port: 5353, Process: "avahi-daemon"},
		{Proto: "udp", Addr: ip("0.0.0.0"), Port: 68, Process: "dhclient"},
		{Proto: "udp", Addr: ip("fe80::1"), Port: 546, Process: "svchost.exe"},
		{Proto: "udp", Addr: ip("0.0.0.0"), Port: 955, Process: "System"},
	}
	r := keyRules{low: func(string) uint32 { return 32768 }, dhcpClients: true}
	items := listenItems(socks, r, map[string]bool{"udp/5353": true})
	got := map[string]string{}
	for _, it := range items {
		got[it.Key] = it.Label.String()
	}
	want := map[string]string{
		"tcp/22":                 "tcp/22 sur toutes les adresses (sshd)",
		"tcp/443":                "tcp/443 sur 172.24.77.10 (nginx)",
		"udp/514":                "udp/514 sur toutes les adresses (hypha-agent)",
		"tcp/variable:rpc.statd": "tcp, port variable de rpc.statd (port 45123 aujourd'hui), sur toutes les adresses",
		"udp/955":                "udp/955 sur toutes les adresses (System)", // pas de règle Windows ici
	}
	if len(got) != len(want) {
		t.Fatalf("%v", got)
	}
	for k, v := range want {
		if got[k] != v {
			t.Errorf("%s : %q, attendu %q", k, got[k], v)
		}
	}
	r.reserved = windowsReserved
	items = listenItems(socks, r, nil)
	got = map[string]string{}
	for _, it := range items {
		got[it.Key] = it.Label.String()
	}
	if got[windowsReservedKey] != "udp, port variable de System (port 955 aujourd'hui), sur toutes les adresses" || got["udp/955"] != "" {
		t.Errorf("port réservé de System : %v", got)
	}
}

// migrationCase : relevé des sockets d'un hôte Windows et référence posée par les règles de la
// version 1 (plage 49152, ni port réservé ni client DHCP). Données inventées.
type migrationCase struct {
	name     string
	tcpLow   uint32
	socks    []listenSock
	accepted func(map[string]exposure.Item) // retouche de la référence (ports d'un démarrage précédent)
	extra    listenSock                     // nouveau processus : doit rester nouveau
	newKey   string
	variant  listenSock // autre port réservé de System : déjà accepté
}

func migrationCases() []migrationCase {
	any4, any6, lan, link := net.ParseIP("0.0.0.0"), net.ParseIP("::"), net.ParseIP("192.0.2.10"), net.ParseIP("fe80::5")
	return []migrationCase{
		{name: "plage TCP à 6005 (Exchange), client NFS", tcpLow: 6005, socks: []listenSock{
			{Proto: "tcp", Addr: any4, Port: 22, Process: "sshd.exe"},
			{Proto: "tcp", Addr: any4, Port: 443, Process: "System"},
			{Proto: "tcp", Addr: any4, Port: 6001, Process: "rpcproxy.exe"},
			{Proto: "tcp", Addr: any4, Port: 6400, Process: "wininit.exe"},
			{Proto: "tcp", Addr: any6, Port: 6400, Process: "wininit.exe"},
			{Proto: "tcp", Addr: any4, Port: 6401, Process: "svchost.exe"},
			{Proto: "tcp", Addr: any4, Port: 6402, Process: "svchost.exe"},
			{Proto: "tcp", Addr: any4, Port: 12083, Process: "worker.exe"},
			{Proto: "tcp", Addr: any4, Port: 49664, Process: "wininit.exe"},
			{Proto: "tcp", Addr: any4, Port: 49665, Process: "svchost.exe"},
			{Proto: "udp", Addr: any4, Port: 927, Process: "System"},
			{Proto: "udp", Addr: any6, Port: 945, Process: "System"},
			{Proto: "udp", Addr: lan, Port: 137, Process: "System"},
			{Proto: "udp", Addr: any4, Port: 123, Process: "svchost.exe"},
			{Proto: "udp", Addr: link, Port: 546, Process: "svchost.exe"},
		}, extra: listenSock{Proto: "tcp", Addr: any4, Port: 7777, Process: "nouveau.exe"}, newKey: "tcp/variable:nouveau.exe",
			variant: listenSock{Proto: "udp", Addr: any4, Port: 990, Process: "System"}},
		{name: "client NFS redémarré", tcpLow: 49152, socks: []listenSock{
			{Proto: "tcp", Addr: any4, Port: 22, Process: "sshd.exe"},
			{Proto: "tcp", Addr: any4, Port: 445, Process: "System"},
			{Proto: "tcp", Addr: any4, Port: 49665, Process: "svchost.exe"},
			{Proto: "udp", Addr: any4, Port: 955, Process: "System"},
			{Proto: "udp", Addr: any6, Port: 983, Process: "System"},
			{Proto: "udp", Addr: lan, Port: 137, Process: "System"},
		}, accepted: func(m map[string]exposure.Item) { // la référence date du démarrage précédent
			delete(m, "udp/955")
			delete(m, "udp/983")
			m["udp/957"] = exposure.Item{Key: "udp/957", Label: i18n.Todo("udp/957 sur toutes les adresses (System)")}
			m["udp/966"] = exposure.Item{Key: "udp/966", Label: i18n.Todo("udp/966 sur toutes les adresses (System)")}
		}, extra: listenSock{Proto: "tcp", Addr: any4, Port: 8080, Process: "nouveau.exe"}, newKey: "tcp/8080",
			variant: listenSock{Proto: "udp", Addr: any6, Port: 1001, Process: "System"}},
	}
}

// Passage des règles 1 aux règles 2 : rien d'annoncé ; un nouveau processus reste nouveau ; un
// second passage ne réécrit rien.
func TestListenersMigration(t *testing.T) {
	legacy := keyRules{low: func(string) uint32 { return 49152 }}
	for _, tc := range migrationCases() {
		t.Run(tc.name, func(t *testing.T) {
			f := exposure.File{Scope: "listeners", Accepted: map[string]exposure.Item{}, Observed: map[string]exposure.Item{}}
			for _, it := range listenItems(tc.socks, legacy, nil) {
				f.Accepted[it.Key], f.Observed[it.Key] = it, it
			}
			if tc.accepted != nil {
				tc.accepted(f.Accepted)
			}
			dir := t.TempDir()
			store := &state.Store{Dir: dir}
			if err := store.WriteJSON(exposure.FileName("listeners"), f); err != nil {
				t.Fatal(err)
			}
			cur := keyRules{low: func(p string) uint32 {
				if p == "tcp" {
					return tc.tcpLow
				}
				return 49152
			}, reserved: windowsReserved, dhcpClients: true}
			tr := exposure.NewVersioned(store, "listeners", listenersVersion)
			now := time.Now()
			pass := func(socks []listenSock) exposure.Result {
				items := listenItems(socks, cur, nil)
				if err := tr.Migrate(func(f *exposure.File) { migrateListeners(f, socks, legacy, cur, nil, items) }); err != nil {
					t.Fatal(err)
				}
				res, err := tr.Update(now, items)
				if err != nil {
					t.Fatal(err)
				}
				return res
			}
			res := pass(tc.socks)
			if len(res.New)+len(res.Added)+len(res.Removed) != 0 || res.First {
				t.Fatalf("migration annoncée : nouveaux %v, ouverts %v, fermés %v", res.New, res.Added, res.Removed)
			}
			var mf exposure.File
			if err := store.ReadJSON(exposure.FileName("listeners"), &mf); err != nil || mf.Version != listenersVersion {
				t.Fatalf("version %d, %v", mf.Version, err)
			}
			if _, ok := mf.Accepted[windowsReservedKey]; !ok {
				t.Fatalf("port réservé de System non accepté : %v", model.SortedKeys(mf.Accepted))
			}
			for k := range mf.Accepted {
				if p, err := strconv.Atoi(strings.TrimPrefix(k, "tcp/")); err == nil && uint32(p) >= tc.tcpLow {
					t.Errorf("clé numérique restée dans la plage dynamique : %s", k)
				}
			}
			before, _ := os.ReadFile(filepath.Join(dir, exposure.FileName("listeners")))
			if res := pass(tc.socks); len(res.New)+len(res.Added)+len(res.Removed) != 0 {
				t.Fatalf("second passage : %+v", res)
			}
			after, _ := os.ReadFile(filepath.Join(dir, exposure.FileName("listeners")))
			if string(before) != string(after) {
				t.Error("second passage : fichier réécrit")
			}
			res = pass(append(append([]listenSock{}, tc.socks...), tc.extra, tc.variant))
			if len(res.New) != 1 || res.New[0].Key != tc.newKey {
				t.Fatalf("nouveau processus : %v", res.New)
			}
		})
	}
}

// Plage dynamique : jamais lue = inconnue, relue à chaque relevé, date du premier échec gardée ; une
// lecture ratée après une réussite garde la valeur et réessaie 5 minutes plus tard ; une réussite
// vaut une heure.
func TestDynamicRange(t *testing.T) {
	val, calls := uint32(0), 0
	d := &dynamicRange{read: func(string) uint32 { calls++; return val }}
	now := time.Now()
	if known, since := d.load(now); known || !since.Equal(now) || calls != 2 {
		t.Fatalf("plage illisible : connue %v, depuis %v, %d appels", known, since, calls)
	}
	if known, since := d.load(now.Add(time.Minute)); known || !since.Equal(now) || calls != 4 {
		t.Fatalf("jamais lue : relue à chaque relevé, premier échec gardé (%v, %d appels)", since, calls)
	}
	val = 6005
	if known, _ := d.load(now.Add(2 * time.Minute)); !known || d.get("tcp") != 6005 {
		t.Fatalf("lecture réussie non retenue : %d", d.get("tcp"))
	}
	d.load(now.Add(30 * time.Minute))
	if calls != 6 {
		t.Fatalf("relue moins d'une heure après une réussite (%d appels)", calls)
	}
	val = 0
	if known, since := d.load(now.Add(2 * time.Hour)); !known || !since.IsZero() || d.get("tcp") != 6005 {
		t.Fatalf("lecture ratée après une réussite : %d, %v", d.get("tcp"), since)
	}
	c := calls
	d.load(now.Add(2*time.Hour + time.Minute))
	if calls != c {
		t.Fatal("relu moins de 5 minutes après un échec")
	}
}

// fakeListen : plateforme d'essai.
type fakeListen struct {
	socks []listenSock
	r     keyRules
}

func (f *fakeListen) sockets(context.Context) ([]listenSock, error) { return f.socks, nil }
func (f *fakeListen) rules() keyRules                               { return f.r }
func (f *fakeListen) legacyRules() keyRules {
	return keyRules{low: func(string) uint32 { return 49152 }}
}

// Plage illisible : aucun contrôle pendant le délai de grâce, puis contrôle inconnu ; référence ni
// posée ni changée ; dès qu'elle se lit, la comparaison reprend.
func TestListenersRangeUnknown(t *testing.T) {
	store := &state.Store{Dir: t.TempDir()}
	plat := &fakeListen{socks: migrationCases()[0].socks, r: keyRules{wait: "plage pas encore lue"}}
	l := newListeners(config.DefenseListeners{}, Deps{Store: store})
	l.plat = plat
	now := time.Now()
	cs, st := l.collect(context.Background(), now, model.NewSeriesBuilder(model.Ms(now), defTags), defTags)
	if len(cs) != 0 || !strings.HasPrefix(st, "partiel") {
		t.Fatalf("premières minutes : aucun contrôle attendu : %+v %q", cs, st)
	}
	plat.r = keyRules{unknown: "plage illisible"}
	cs, st = l.collect(context.Background(), now, model.NewSeriesBuilder(model.Ms(now), defTags), defTags)
	if c := checkByName(cs, "defense.listeners"); c == nil || c.Status != model.CheckUnknown || !strings.HasPrefix(st, "partiel") {
		t.Fatalf("%+v %q", cs, st)
	}
	if _, err := os.Stat(store.Path(exposure.FileName("listeners"))); err == nil {
		t.Fatal("référence posée sur des règles inconnues")
	}
	plat.r = keyRules{low: func(string) uint32 { return 6005 }, reserved: windowsReserved, dhcpClients: true}
	cs, _ = l.collect(context.Background(), now, model.NewSeriesBuilder(model.Ms(now), defTags), defTags)
	if c := checkByName(cs, "defense.listeners"); c == nil || c.Status != model.CheckOK {
		t.Fatalf("reprise : %+v", cs)
	}
}

// Client DHCPv6 apparu sur une adresse de lien et vu par la version 1 : il sort de la référence et
// du relevé sans être annoncé fermé.
func TestListenersMigrationDHCP(t *testing.T) {
	socks := []listenSock{
		{Proto: "tcp", Addr: net.ParseIP("0.0.0.0"), Port: 22, Process: "sshd"},
		{Proto: "udp", Addr: net.ParseIP("fe80::5"), Port: 546, Process: "svchost.exe"},
	}
	legacy := keyRules{low: func(string) uint32 { return 49152 }}
	cur := keyRules{low: func(string) uint32 { return 49152 }, reserved: windowsReserved, dhcpClients: true}
	old := listenItems(socks, legacy, nil)
	f := exposure.File{Scope: "listeners", Accepted: map[string]exposure.Item{}, Observed: map[string]exposure.Item{}}
	for _, it := range old {
		f.Observed[it.Key] = it
		if it.Key == "tcp/22" {
			f.Accepted[it.Key] = it
		}
	}
	store := &state.Store{Dir: t.TempDir()}
	if err := store.WriteJSON(exposure.FileName("listeners"), f); err != nil {
		t.Fatal(err)
	}
	tr := exposure.NewVersioned(store, "listeners", listenersVersion)
	items := listenItems(socks, cur, nil)
	if err := tr.Migrate(func(f *exposure.File) { migrateListeners(f, socks, legacy, cur, nil, items) }); err != nil {
		t.Fatal(err)
	}
	res, err := tr.Update(time.Now(), items)
	if err != nil || len(res.New)+len(res.Added)+len(res.Removed) != 0 || len(res.Current) != 1 {
		t.Fatalf("%+v %v", res, err)
	}
}

// ── Échecs d'authentification ────────────────────────────────────────────────────────────────

func TestAuthWatch(t *testing.T) {
	sink := &postSink{}
	a := newAuthWatch(config.DefenseAuth{Enabled: true, Threshold: 20, TotalThreshold: 200, Window: config.Duration(10 * time.Minute),
		IgnoreSources: []string{"172.24.77.0/24"}}, Deps{Post: sink.post})
	now := time.Now()
	a.clock = func() time.Time { return now }
	line := func(svc, msg string) *model.Log { return &model.Log{Service: svc, Message: msg, Source: "journald"} }
	for i := 0; i < 15; i++ {
		a.observe(line("sshd-session", "Failed password for invalid user admin from 203.0.113.5 port 52"+string(rune('0'+i%10))+"10 ssh2"))
		a.observe(line("sshd-session", "Connection closed by invalid user oracle 203.0.113.5 port 40000 [preauth]"))
	}
	a.observe(line("sshd", "Invalid user test from 203.0.113.5 port 40001")) // non compté (doublon d'un échec)
	a.observe(line("sshd", "Connection closed by 203.0.113.9 port 40002"))   // sonde sans authentification : non compté
	a.observe(line("postfix/smtpd", "warning: unknown[198.51.100.4]: SASL LOGIN authentication failed: UGFzc3dvcmQ6"))
	a.observe(line("dovecot", "imap-login: Disconnected: Connection closed (auth failed, 3 attempts in 4 secs): user=<x>, method=PLAIN, rip=198.51.100.4, lip=192.0.2.1, TLS"))
	for i := 0; i < 30; i++ {
		a.observe(line("sshd", "Failed password for root from 172.24.77.20 port 22 ssh2")) // réseau ignoré
	}
	a.observe(&model.Log{Source: "eventlog", Message: "Échec d'ouverture de session", Attributes: map[string]any{"eventlog": map[string]any{
		"channel": "Security", "event_id": "4625", "data": map[string]string{"IpAddress": "198.51.100.4", "LogonType": "10", "TargetUserName": "administrateur"}}}})

	sb := model.NewSeriesBuilder(model.Ms(now), defTags)
	cs, _ := a.collect(context.Background(), now, sb, defTags)
	c := checkByName(cs, "defense.auth")
	if c == nil || c.Status != model.CheckWarn || !strings.Contains(c.Message.String(), "203.0.113.5 : 30 (ssh)") || strings.Contains(c.Message.String(), "172.24.77.20") {
		t.Fatalf("rafale : %+v", c)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.failures", "service", "ssh"); v != 30 {
		t.Errorf("échecs ssh = %v", v)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.failures", "service", "imap"); v != 3 {
		t.Errorf("échecs imap = %v", v)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.failures", "service", "rdp"); v != 1 {
		t.Errorf("échecs rdp = %v", v)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.window_failures"); v != 35 {
		t.Errorf("fenêtre = %v", v)
	}
	evs := sink.take()
	if len(evs) != 1 || evs[0].Type != "defense_auth_burst" || !strings.Contains(evs[0].Title.String(), "203.0.113.5") {
		t.Fatalf("événement de rafale : %+v", evs)
	}
	// Connexion réussie depuis l'adresse de la rafale : critique.
	a.observe(line("sshd", "Accepted password for deploy from 203.0.113.5 port 40100 ssh2"))
	cs, _ = a.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	if c := checkByName(cs, "defense.auth"); c.Status != model.CheckCrit || !strings.Contains(c.Message.String(), `compte "deploy"`) {
		t.Fatalf("réussite après rafale : %+v", c)
	}
	if evs := sink.take(); len(evs) != 1 || evs[0].Type != "defense_auth_success_after_failures" {
		t.Fatalf("pas de second événement de rafale dans l'heure, un événement de réussite : %+v", evs)
	}
	// Fenêtre écoulée : tout retombe.
	now = now.Add(11 * time.Minute)
	cs, _ = a.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	if c := checkByName(cs, "defense.auth"); c.Status != model.CheckOK {
		t.Fatalf("après la fenêtre : %+v", c)
	}
}

// Échecs Windows sans adresse d'origine (Exchange) : total et mesure par service, jamais une
// adresse ; réussite 4624 sans adresse écartée (0.17.2).
func TestAuthWatchWindowsSansAdresse(t *testing.T) {
	a := newAuthWatch(config.DefenseAuth{Enabled: true, Threshold: 20, TotalThreshold: 200, Window: config.Duration(10 * time.Minute)},
		Deps{SecurityChannel: true})
	now := time.Now()
	a.clock = func() time.Time { return now }
	ev := func(id string, data map[string]string) *model.Log {
		return &model.Log{Source: "eventlog", Message: "Ouverture de session", Attributes: map[string]any{"eventlog": map[string]any{
			"channel": "Security", "event_id": id, "data": data}}}
	}
	smtp := map[string]string{"IpAddress": "-", "LogonType": "8", "TargetUserName": "inconnu",
		"ProcessName": `C:\Program Files\Microsoft\Exchange Server\V15\Bin\MSExchangeFrontendTransport.exe`}
	for i := 0; i < 150; i++ {
		a.observe(ev("4625", smtp))
	}
	for i := 0; i < 60; i++ {
		a.observe(ev("4625", map[string]string{"IpAddress": "", "LogonType": "8",
			"ProcessName": `C:\Program Files\Microsoft\Exchange Server\V15\FrontEnd\PopImap\Microsoft.Exchange.Imap4.exe`}))
	}
	a.observe(ev("4624", map[string]string{"IpAddress": "-", "LogonType": "3", "TargetUserName": "x"}))
	sb := model.NewSeriesBuilder(model.Ms(now), defTags)
	cs, _ := a.collect(context.Background(), now, sb, defTags)
	c := checkByName(cs, "defense.auth")
	if c == nil || c.Status != model.CheckWarn || !strings.Contains(c.Message.String(), "attaque répartie : 210 échecs") ||
		!strings.Contains(c.Message.String(), "dont 210 sans adresse d'origine : imap, smtp") || strings.Contains(c.Message.String(), "canal Security") {
		t.Fatalf("sans adresse : %+v", c)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.failures", "service", "smtp"); v != 150 {
		t.Errorf("échecs smtp = %v", v)
	}
	if v, _ := seriesValue(sb.Series(), "defense.auth.sources"); v != 0 {
		t.Errorf("adresses = %v", v)
	}
	if windowsService("10", "") != "rdp" || windowsService("3", `C:\Windows\System32\lsass.exe`) != "windows" {
		t.Error("service Windows")
	}
	now = now.Add(11 * time.Minute)
	cs, _ = a.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	if c := checkByName(cs, "defense.auth"); c.Status != model.CheckOK || strings.Contains(c.Message.String(), "sans adresse") {
		t.Fatalf("après la fenêtre : %+v", c)
	}
}

// ── Sondages web ─────────────────────────────────────────────────────────────────────────────

func TestProbeKind(t *testing.T) {
	for target, want := range map[string]string{
		"/.env":                          webKindSensitive,
		"/app/.git/config":               webKindSensitive,
		"/wp-config.php.bak":             webKindSensitive,
		"/index.php?page=/etc/passwd":    webKindOS,
		"/../../etc/shadow":              webKindTraversal,
		"/%2e%2e/%2e%2e/etc/passwd":      webKindTraversal,
		"/%252e%252e%252fetc%252fpasswd": webKindTraversal,
		"/health":                        "",
		"/entreprise/dupont-502240534":   "",
		"/assets/app.js?v=12":            "",
		"/static/css/environment.css":    "",
		"/api/services/openvpn/history":  "",
		"/docs/perl/intro":               "",
		"/api/batch?paths=%2Fapi%2Fservices%2Fws03%2Fhistory%3Flimit%3D120%2C%2Fapi%2Fservices%2Fopenvpn%2Fhistory%3Flimit%3D120": "",
		"/openvpn/client.ovpn":           webKindSensitive,
		"/etc/openvpn/server.conf":       webKindSensitive,
		"/x?f=/etc/openvpn/server.conf":  webKindOS,
		"/x?f=openvpn/server.conf":       webKindOS,
		"/x?f=%2Fopenvpn%2Fserver.conf":  webKindOS,
		"/app/.openvpn/client":           webKindSensitive,
		"/api/services/openvpn/../.env":  webKindTraversal,
	} {
		if got := probeKind(target); got != want {
			t.Errorf("%s : %q, attendu %q", target, got, want)
		}
	}
}

func TestParseAccessLine(t *testing.T) {
	for line, want := range map[string][2]string{
		`198.51.100.8 - - [02/Dec/2026:20:05:59 +0100] "GET /.env HTTP/1.1" 404 196 "-" "curl/8"`:             {"198.51.100.8", "/.env"},
		`site.example:443 2001:db8::7 - - [02/Dec/2026:20:05:59 +0100] "POST /a?b=1 HTTP/2.0" 200 12 "-" "x"`: {"2001:db8::7", "/a?b=1"},
		`192.0.2.1 - - [02/Dec/2026:20:05:59 +0100] "-" 408 0 "-" "-"`:                                        {"", ""},
	} {
		a, tg, code, _ := parseAccessLine(line)
		if a != want[0] || tg != want[1] {
			t.Errorf("%q : %q %q", line, a, tg)
		}
		if want[0] != "" && len(code) != 3 {
			t.Errorf("%q : code %q", line, code)
		}
	}
}

func TestWebWatch(t *testing.T) {
	dir := t.TempDir()
	log := filepath.Join(dir, "access.site.log")
	if err := os.WriteFile(log, []byte(`203.0.113.1 - - [x] "GET /.env HTTP/1.1" 404 1 "-" "-"`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	sink := &postSink{}
	w := newWebWatch(config.DefenseWeb{Enabled: "auto", AccessLogs: []string{filepath.Join(dir, "*access*.log")}, Threshold: 5,
		Window: config.Duration(10 * time.Minute), MaxReadMB: 1}, Deps{Post: sink.post})
	now := time.Now()
	collect := func() ([]model.Series, []model.Check) {
		sb := model.NewSeriesBuilder(model.Ms(now), defTags)
		cs, _ := w.collect(context.Background(), now, sb, defTags)
		return sb.Series(), cs
	}
	_, cs := collect() // démarrage : l'ancienne ligne n'est pas comptée
	if c := checkByName(cs, "defense.web"); c == nil || c.Status != model.CheckOK {
		t.Fatalf("démarrage : %+v", cs)
	}
	f, _ := os.OpenFile(log, os.O_APPEND|os.O_WRONLY, 0)
	for _, p := range []string{"/.git/HEAD", "/.aws/credentials", "/../../etc/passwd", "/wp-config.php", "/.env.local", "/ok"} {
		_, _ = f.WriteString(`198.51.100.66 - - [x] "GET ` + p + ` HTTP/1.1" 404 1 "-" "-"` + "\n")
	}
	_, _ = f.WriteString(`198.51.100.66 - - [x] "GET /partiel`) // ligne en cours d'écriture
	f.Close()
	ss, cs := collect()
	c := checkByName(cs, "defense.web")
	if c == nil || c.Status != model.CheckWarn || !strings.Contains(c.Message.String(), "198.51.100.66 : 5") {
		t.Fatalf("sondage : %+v", c)
	}
	if v, _ := seriesValue(ss, "defense.web.lines"); v != 6 {
		t.Errorf("lignes = %v", v)
	}
	if v, _ := seriesValue(ss, "defense.web.probes", "kind", webKindTraversal); v != 1 {
		t.Errorf("remontées = %v", v)
	}
	evs := sink.take()
	if len(evs) != 1 || !strings.Contains(evs[0].Text.String(), "/.git/HEAD") {
		t.Fatalf("événement : %+v", evs)
	}
	// Une requête servie passe en tête des exemples ; une ligne sans code lisible reste comptée.
	f, _ = os.OpenFile(log, os.O_APPEND|os.O_WRONLY, 0)
	_, _ = f.WriteString("\n")
	for _, p := range [][2]string{{"/.env", "404"}, {"/.git/config", "-"}, {"/.git/HEAD", "403"}, {"/.aws/credentials", "200"}, {"/wp-config.php", "404"}} {
		_, _ = f.WriteString(`198.51.100.67 - - [x] "GET ` + p[0] + ` HTTP/1.1" ` + p[1] + ` 1 "-" "-"` + "\n")
	}
	f.Close()
	collect()
	if evs = sink.take(); len(evs) != 1 || !strings.Contains(evs[0].Text.String(), "/.aws/credentials (200) ; /.env (404) ; /.git/config.") {
		t.Fatalf("exemples : %+v", evs)
	}
	// Rotation : nouveau fichier lu depuis son début.
	_ = os.Rename(log, log+".1")
	_ = os.WriteFile(log, []byte(`198.51.100.70 - - [x] "GET /.htpasswd HTTP/1.1" 403 1 "-" "-"`+"\n"), 0o644)
	ss, _ = collect()
	if v, _ := seriesValue(ss, "defense.web.probes", "kind", webKindSensitive); v != 1 {
		t.Errorf("après rotation : %v", v)
	}
}

// ── Suricata : événements d'alerte ───────────────────────────────────────────────────────────

func TestSuricataAlertEvents(t *testing.T) {
	dir := t.TempDir()
	eve := filepath.Join(dir, "eve.json")
	stats := `{"timestamp":"` + time.Now().Format("2006-01-02T15:04:05.000000-0700") + `","event_type":"stats","stats":{"uptime":10}}` + "\n"
	_ = os.WriteFile(eve, []byte(stats), 0o644)
	sink := &postSink{}
	s := newSuricata(config.SuricataConfig{Enabled: "true", EveFile: eve, StaleAfter: config.Duration(5 * time.Minute), AlertEvents: 1}, sink.post)
	now := time.Now()
	s.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	alert := func(sev int, src, dst string, flowSrc string) string {
		return `{"event_type":"alert","src_ip":"` + src + `","dest_ip":"` + dst + `","dest_port":53000,"proto":"UDP","app_proto":"dns",` +
			`"alert":{"action":"allowed","signature_id":2027758,"signature":"ESSAI réponse DNS","category":"Essai","severity":` + string(rune('0'+sev)) + `},` +
			`"flow":{"src_ip":"` + flowSrc + `","dest_ip":"` + src + `","dest_port":53}}` + "\n"
	}
	f, _ := os.OpenFile(eve, os.O_APPEND|os.O_WRONLY, 0)
	// Réponse d'un serveur DNS (198.51.100.53) à une requête de l'hôte (172.24.77.2) : l'origine
	// du flux est l'hôte, jamais le serveur qui répond.
	for i := 0; i < 3; i++ {
		_, _ = f.WriteString(alert(1, "198.51.100.53", "172.24.77.2", "172.24.77.2"))
	}
	_, _ = f.WriteString(alert(3, "198.51.100.53", "172.24.77.2", "172.24.77.2")) // gravité basse : compteur seul
	_, _ = f.WriteString(stats)
	f.Close()
	now = now.Add(30 * time.Second)
	s.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	evs := sink.take()
	if len(evs) != 1 || evs[0].AlertType != "error" || !strings.Contains(evs[0].Text.String(), "Flux ouvert par 172.24.77.2 vers 198.51.100.53:53") ||
		!strings.Contains(evs[0].Text.String(), "3 alerte(s)") {
		t.Fatalf("%+v", evs)
	}
	// Même groupe dans l'heure : compté, pas d'événement.
	f, _ = os.OpenFile(eve, os.O_APPEND|os.O_WRONLY, 0)
	_, _ = f.WriteString(alert(1, "198.51.100.53", "172.24.77.2", "172.24.77.2"))
	_, _ = f.WriteString(stats)
	f.Close()
	now = now.Add(30 * time.Second)
	s.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	if evs := sink.take(); len(evs) != 0 {
		t.Fatalf("dans l'heure : %+v", evs)
	}
	now = now.Add(time.Hour)
	_ = os.WriteFile(eve, []byte(stats), 0o644)
	s.collect(context.Background(), now, model.NewSeriesBuilder(0, defTags), defTags)
	if evs := sink.take(); len(evs) != 1 || !strings.Contains(evs[0].Text.String(), "1 alerte(s)") {
		t.Fatalf("une heure après : %+v", evs)
	}
}

// ── Configuration ────────────────────────────────────────────────────────────────────────────

func TestDefenseConfigValidation(t *testing.T) {
	dir := t.TempDir()
	p := filepath.Join(dir, "hypha.yaml")
	_ = os.WriteFile(p, []byte(`api_key: "0123456789abcdef0123456789abcdef"
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://172.24.77.1
      app_token_file: /etc/hypha/freebox.token
    - name: Livebox
      type: livebox
      url: http://172.24.77.254
    - name: x
      type: bbox
      url: https://172.24.77.2
      tls_pin: sha1/abc
  defense:
    listeners:
      ignore: [tcp/22, ssh]
    auth:
      threshold: 0
      ignore_sources: [172.24.77.0/24, pas-une-adresse]
    web:
      enabled: auto
`), 0o600)
	cfg, err := config.Load(p)
	if err != nil {
		t.Fatal(err)
	}
	msg := strings.Join(i18n.Texts(cfg.Validate(false)), "\n")
	for _, want := range []string{"boxes[1] : name invalide", "password ou password_file manquant", `type "bbox" inconnu`,
		"tls_pin invalide", `listeners.ignore : "ssh"`, "auth.threshold 0", `"pas-une-adresse"`} {
		if !strings.Contains(msg, want) {
			t.Errorf("erreur attendue %q dans :\n%s", want, msg)
		}
	}
	if !strings.Contains(strings.Join(i18n.Texts(cfg.Warnings), "\n"), "url en clair (http)") {
		t.Errorf("avertissement http attendu : %v", cfg.Warnings)
	}
	// Valeurs par défaut : défense active, aucune box.
	d := config.Default()
	if !d.Integrations.Defense.Listeners.Enabled || !d.Integrations.Defense.Auth.Enabled || d.Integrations.Defense.Web.Enabled != "auto" ||
		len(d.Integrations.Boxes) != 0 || d.Integrations.Suricata.AlertEvents != 1 {
		t.Errorf("défauts : %+v", d.Integrations.Defense)
	}
}
