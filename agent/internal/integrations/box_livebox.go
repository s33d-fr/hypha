package integrations

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
)

// ── Livebox (Orange) : interface « sah » (/ws) ───────────────────────────────────────────────
//
// Session : createContext avec le compte de l'interface (admin), puis chaque appel porte le
// contexte rendu (en-têtes X-Context et Authorization) et le cookie de session. Appels (lecture
// seule) : DeviceInfo.get, NMC.getWANStatus, Firewall.getPortForwarding (règles de l'interface et
// règles UPnP), Firewall.getDMZ, Firewall.getPinhole (ouvertures IPv6), Firewall.getFirewallLevel
// et getFirewallIPv6Level, UPnP-IGD.get, RemoteAccess.get ; à cadence lente Devices.get (nombre
// d'appareils et d'appareils actifs seulement). Relevé sur une Livebox 7 (SG70, 2026).

const sahType = "application/x-sah-ws-1-call+json"

type livebox struct {
	username, password, passwordFile string
	ctxID                            string
	cookie                           string // cookie de session, renvoyé tel quel (cf. rawCookies)
	// Après un refus du compte, aucune nouvelle tentative pendant 15 minutes : la Livebox bloque
	// l'interface après plusieurs mots de passe faux.
	loginErr   error
	loginErrAt time.Time
}

const liveboxLoginBackoff = 15 * time.Minute

func (l *livebox) close(h *boxHTTP) {
	if l.ctxID == "" {
		return
	}
	// Pas d'appel de fermeture documenté : le contexte expire seul côté box.
	l.ctxID = ""
}

func (l *livebox) secret() (string, error) {
	if l.passwordFile != "" {
		return readBoxSecret(l.passwordFile)
	}
	return l.password, nil
}

func (l *livebox) login(ctx context.Context, h *boxHTTP) error {
	if l.loginErr != nil && time.Since(l.loginErrAt) < liveboxLoginBackoff {
		return i18n.Errorf("%w (nouvel essai après %s)", l.loginErr, l.loginErrAt.Add(liveboxLoginBackoff).Format("15:04"))
	}
	pw, err := l.secret()
	if err != nil {
		return err
	}
	body, _ := json.Marshal(map[string]any{"service": "sah.Device.Information", "method": "createContext",
		"parameters": map[string]string{"applicationName": "so_sdkut", "username": l.username, "password": pw}})
	code, hdr, data, err := h.doH(ctx, http.MethodPost, "/ws", body, map[string]string{"Content-Type": sahType, "Authorization": "X-Sah-Login"})
	if err != nil {
		return err
	}
	var r struct {
		Status *int `json:"status"`
		Data   struct {
			ContextID string `json:"contextID"`
		} `json:"data"`
	}
	if err := json.Unmarshal(data, &r); err != nil {
		return i18n.Errorf("ouverture de session : HTTP %d, réponse illisible (est-ce une Livebox ?)", code)
	}
	if r.Data.ContextID == "" {
		l.loginErr, l.loginErrAt = i18n.Errorf("ouverture de session refusée (HTTP %d) : compte %s ou mot de passe faux", code, l.username), time.Now()
		return l.loginErr
	}
	l.loginErr, l.ctxID, l.cookie = nil, r.Data.ContextID, rawCookies(hdr)
	return nil
}

// sahErr : erreur rendue par la Livebox dans « result.errors ».
type sahErr struct {
	Error       int    `json:"error"`
	Description string `json:"description"`
}

// call appelle service.method ; out reçoit result.status (ou result.data si status est vide).
func (l *livebox) call(ctx context.Context, h *boxHTTP, service, method string, params map[string]any, out any) error {
	if params == nil {
		params = map[string]any{}
	}
	body, _ := json.Marshal(map[string]any{"service": service, "method": method, "parameters": params})
	for attempt := 0; ; attempt++ {
		if l.ctxID == "" {
			if err := l.login(ctx, h); err != nil {
				return err
			}
		}
		hdr := map[string]string{"Content-Type": sahType, "X-Context": l.ctxID, "Authorization": "X-Sah " + l.ctxID}
		if l.cookie != "" {
			hdr["Cookie"] = l.cookie
		}
		code, data, err := h.do(ctx, http.MethodPost, "/ws", body, hdr)
		if err != nil {
			return err
		}
		var r struct {
			Result struct {
				Status json.RawMessage `json:"status"`
				Data   json.RawMessage `json:"data"`
				Errors []sahErr        `json:"errors"`
			} `json:"result"`
		}
		if code == http.StatusUnauthorized && attempt == 0 {
			l.ctxID = ""
			continue
		}
		if err := json.Unmarshal(data, &r); err != nil {
			return i18n.Errorf("%s.%s : HTTP %d, réponse illisible", service, method, code)
		}
		if len(r.Result.Errors) > 0 {
			e := r.Result.Errors[0]
			if attempt == 0 && (e.Error == 13 || strings.Contains(strings.ToLower(e.Description), "permission")) {
				l.ctxID = "" // contexte expiré : une nouvelle session, une fois
				continue
			}
			return fmt.Errorf("%s.%s : %s (%d)", service, method, e.Description, e.Error)
		}
		raw := r.Result.Status
		if len(raw) == 0 || string(raw) == "null" || string(raw) == "true" {
			raw = r.Result.Data
		}
		if out == nil || len(raw) == 0 || string(raw) == "null" {
			return nil
		}
		if err := json.Unmarshal(raw, out); err != nil {
			return i18n.Errorf("%s.%s : résultat illisible : %v", service, method, err)
		}
		return nil
	}
}

// lbRule : règle de redirection (Firewall.getPortForwarding).
type lbRule struct {
	Enable       bool   `json:"Enable"`
	Status       string `json:"Status"`
	Protocol     string `json:"Protocol"`
	ExternalPort string `json:"ExternalPort"`
	InternalPort string `json:"InternalPort"`
	DestIP       string `json:"DestinationIPAddress"`
	SourcePrefix string `json:"SourcePrefix"`
	Description  string `json:"Description"`
	Origin       string `json:"Origin"`
}

// lbPinhole : ouverture IPv6 (Firewall.getPinhole).
type lbPinhole struct {
	Enable       bool   `json:"Enable"`
	Protocol     string `json:"Protocol"`
	DestPort     string `json:"DestinationPort"`
	DestIP       string `json:"DestinationIPAddress"`
	SourcePrefix string `json:"SourcePrefix"`
	Description  string `json:"Description"`
}

// lbProto : protocole de la Livebox (« 6 », « 17 », « 6,17 ») en clair.
func lbProto(p string) string {
	switch strings.ReplaceAll(p, " ", "") {
	case "6":
		return "tcp"
	case "17":
		return "udp"
	case "6,17", "17,6":
		return "tcp+udp"
	case "":
		return "tcp"
	}
	return "proto " + p
}

func (l *livebox) read(ctx context.Context, h *boxHTTP, devices bool) (*boxSnap, error) {
	s := newBoxSnap()
	var info struct {
		Product  string  `json:"ProductClass"`
		Software string  `json:"SoftwareVersion"`
		UpTime   float64 `json:"UpTime"`
	}
	if err := l.call(ctx, h, "DeviceInfo", "get", nil, &info); err != nil {
		return nil, err
	}
	s.Model, s.Firmware, s.Uptime = info.Product, info.Software, info.UpTime
	var wan struct {
		WanState string `json:"WanState"`
		LinkType string `json:"LinkType"`
	}
	if err := l.call(ctx, h, "NMC", "getWANStatus", nil, &wan); err == nil && wan.WanState != "" {
		s.WANKnown, s.WANUp, s.Media = true, strings.EqualFold(wan.WanState, "up"), wan.LinkType
	}
	exp, partial, err := l.exposure(ctx, h)
	if err != nil {
		return nil, err
	}
	s.Exposure, s.Partial = exp, partial
	if devices {
		var list []struct {
			Active      bool   `json:"Active"`
			PhysAddress string `json:"PhysAddress"`
			Key         string `json:"Key"`
		}
		if err := l.call(ctx, h, "Devices", "get", map[string]any{"expression": "physical and !self and !voice"}, &list); err == nil {
			s.DevicesRead, s.DevTotal = true, len(list)
			for _, d := range list {
				if d.Active {
					s.DevActive++
				}
				if id := devID(d.PhysAddress, d.Key); id != "" {
					s.DevIDs = append(s.DevIDs, id)
				}
			}
		}
	}
	return s, nil
}

func (l *livebox) exposure(ctx context.Context, h *boxHTTP) ([]exposure.Item, []string, error) {
	var items []exposure.Item
	var partial []string
	miss := func(err error) bool {
		if err != nil {
			partial = append(partial, err.Error())
			return true
		}
		return false
	}
	addRules := func(rules map[string]lbRule, upnp bool) {
		for _, r := range rules {
			if !r.Enable || (r.Status != "" && !strings.EqualFold(r.Status, "Enabled")) {
				continue
			}
			p := lbProto(r.Protocol)
			label, key := i18n.F("redirection %s/%s → %s:%s", p, r.ExternalPort, r.DestIP, r.InternalPort), "redir"
			if upnp || strings.EqualFold(r.Origin, "upnp") {
				label, key = i18n.F("ouverture UPnP %s/%s → %s:%s", p, r.ExternalPort, r.DestIP, r.InternalPort), "upnp"
			}
			if r.Description != "" {
				label = i18n.F("%s (%s)", label, r.Description)
			}
			if r.SourcePrefix != "" {
				label = i18n.F("%s, réservé à la source %s", label, r.SourcePrefix)
			}
			items = append(items, exposure.Item{Key: fmt.Sprintf("%s:%s/%s>%s:%s", key, p, r.ExternalPort, r.DestIP, r.InternalPort), Label: label})
		}
	}
	var rules map[string]lbRule
	if err := l.call(ctx, h, "Firewall", "getPortForwarding", nil, &rules); err != nil {
		return nil, nil, err
	}
	addRules(rules, false)
	var urules map[string]lbRule
	if err := l.call(ctx, h, "Firewall", "getPortForwarding", map[string]any{"origin": "upnp"}, &urules); !miss(err) {
		for id := range urules {
			if _, dup := rules[id]; dup {
				delete(urules, id)
			}
		}
		addRules(urules, true)
	}
	var dmz map[string]struct {
		Enable bool   `json:"Enable"`
		Status string `json:"Status"`
		DestIP string `json:"DestinationIPAddress"`
	}
	if err := l.call(ctx, h, "Firewall", "getDMZ", nil, &dmz); !miss(err) {
		for _, d := range dmz {
			if d.Enable && d.DestIP != "" {
				items = append(items, exposure.Item{Key: "dmz>" + d.DestIP, Risky: true,
					Label: i18n.F("zone exposée (DMZ) vers %s : tout port non redirigé arrive sur cet appareil", d.DestIP)})
			}
		}
	}
	var holes map[string]lbPinhole
	if err := l.call(ctx, h, "Firewall", "getPinhole", nil, &holes); !miss(err) {
		for _, ph := range holes {
			if !ph.Enable {
				continue
			}
			p := lbProto(ph.Protocol)
			label := i18n.F("ouverture IPv6 %s/%s → %s", p, ph.DestPort, ph.DestIP)
			if ph.Description != "" {
				label = i18n.F("%s (%s)", label, ph.Description)
			}
			items = append(items, exposure.Item{Key: fmt.Sprintf("pinhole:%s/%s>%s", p, ph.DestPort, ph.DestIP), Label: label})
		}
	}
	var lvl4, lvl6 string
	if err := l.call(ctx, h, "Firewall", "getFirewallLevel", nil, &lvl4); !miss(err) && strings.EqualFold(lvl4, "Off") {
		items = append(items, exposure.Item{Key: "pare-feu-coupe", Risky: true, Label: i18n.F("pare-feu IPv4 de la Livebox coupé")})
	}
	if err := l.call(ctx, h, "Firewall", "getFirewallIPv6Level", nil, &lvl6); !miss(err) && strings.EqualFold(lvl6, "Off") {
		items = append(items, exposure.Item{Key: "ipv6-sans-pare-feu", Risky: true,
			Label: i18n.F("pare-feu IPv6 de la Livebox coupé : chaque appareil joignable en IPv6 l'est depuis Internet")})
	}
	var upnp struct {
		Enable bool `json:"Enable"`
	}
	if err := l.call(ctx, h, "UPnP-IGD", "get", nil, &upnp); !miss(err) && upnp.Enable {
		items = append(items, exposure.Item{Key: "upnp", Risky: true,
			Label: i18n.F("UPnP actif : tout appareil du réseau peut ouvrir un port sans le demander à personne")})
	}
	var ra struct {
		Enable   bool   `json:"Enable"`
		Port     int    `json:"Port"`
		Protocol string `json:"Protocol"`
	}
	if err := l.call(ctx, h, "RemoteAccess", "get", nil, &ra); !miss(err) && ra.Enable {
		proto := strings.ToLower(ra.Protocol)
		if proto == "" {
			proto = "https"
		}
		items = append(items, exposure.Item{Key: fmt.Sprintf("admin-distance:%s/%d", proto, ra.Port), Risky: proto != "https",
			Label: i18n.F("accès à distance à l'interface de la Livebox (%s, port %d)", strings.ToUpper(proto), ra.Port)})
	}
	if len(items) == 0 && rules == nil {
		return nil, nil, i18n.Errorf("Firewall.getPortForwarding : aucune réponse")
	}
	return items, partial, nil
}
