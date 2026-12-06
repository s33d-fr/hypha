package integrations

import (
	"context"
	"crypto/hmac"
	"crypto/sha1" //nolint:gosec // imposé par Freebox OS (mot de passe de session = HMAC-SHA1 du défi)
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
)

// ── Freebox OS (Delta, Ultra, Pop, Revolution, Pro) ───────────────────────────────────────────
//
// Jeton d'application obtenu une fois (« hypha-agent freebox-autoriser », appui sur la box), puis
// session par défi : mot de passe = HMAC-SHA1(jeton, défi). Le jeton ne circule jamais.
// Appels (lecture seule) : connection, system, fw/redir, fw/dmz, fw/incoming, upnpigd/config et
// upnpigd/redir, connection/ipv6/config ; à cadence lente lan/browser/interfaces puis chaque
// interface (nombre d'appareils et d'appareils actifs seulement).

type freebox struct {
	appID     string
	tokenFile string
	base      string // « /api/v16/ »
	session   string
}

type fbxResp struct {
	Success   bool            `json:"success"`
	ErrorCode string          `json:"error_code"`
	Msg       string          `json:"msg"`
	Result    json.RawMessage `json:"result"`
}

func (f *freebox) close(h *boxHTTP) {
	if f.session != "" && f.base != "" {
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		defer cancel()
		_, _, _ = h.do(ctx, http.MethodPost, f.base+"login/logout/", []byte("{}"),
			map[string]string{"X-Fbx-App-Auth": f.session, "Content-Type": "application/json"})
		f.session = ""
	}
}

// freeboxToken lit le fichier de jeton : jeton seul, ou JSON {"app_token", "app_id"} (sortie de
// « hypha-agent freebox-autoriser »). L'app_id du fichier l'emporte : le jeton lui est lié.
func freeboxToken(path, appID string) (token, id string, err error) {
	s, err := readBoxSecretAll(path)
	if err != nil {
		return "", "", err
	}
	if strings.HasPrefix(s, "{") {
		var v struct {
			AppToken string `json:"app_token"`
			AppID    string `json:"app_id"`
		}
		if err := json.Unmarshal([]byte(s), &v); err != nil || v.AppToken == "" {
			return "", "", i18n.Errorf("%s : JSON sans app_token", path)
		}
		if v.AppID != "" {
			appID = v.AppID
		}
		return v.AppToken, appID, nil
	}
	return strings.TrimSpace(strings.SplitN(s, "\n", 2)[0]), appID, nil
}

func readBoxSecretAll(path string) (string, error) {
	s, err := readBoxSecret(path)
	if err != nil {
		return "", err
	}
	if strings.HasPrefix(s, "{") { // JSON sur plusieurs lignes : le fichier entier
		data, err := readFileLimited(path, 64<<10)
		if err != nil {
			return "", err
		}
		return strings.TrimSpace(string(data)), nil
	}
	return s, nil
}

// fbxDiscover lit /api_version : base de l'API (« /api/v16/ »).
func fbxDiscover(ctx context.Context, h *boxHTTP) (string, string, error) {
	code, data, err := h.do(ctx, http.MethodGet, "/api_version", nil, nil)
	if err != nil {
		return "", "", err
	}
	if code != http.StatusOK {
		return "", "", i18n.Errorf("/api_version : HTTP %d (est-ce une Freebox ?)", code)
	}
	var v struct {
		APIVersion string `json:"api_version"`
		BaseURL    string `json:"api_base_url"`
		Model      string `json:"box_model_name"`
	}
	if err := json.Unmarshal(data, &v); err != nil || v.APIVersion == "" {
		return "", "", i18n.Errorf("/api_version illisible (est-ce une Freebox ?)")
	}
	major, _, _ := strings.Cut(v.APIVersion, ".")
	if n, err := strconv.Atoi(major); err != nil || n < 4 {
		return "", "", i18n.Errorf("Freebox OS : API %s trop ancienne", v.APIVersion)
	}
	if v.BaseURL == "" {
		v.BaseURL = "/api/"
	}
	return strings.TrimRight(v.BaseURL, "/") + "/v" + major + "/", v.Model, nil
}

func (f *freebox) login(ctx context.Context, h *boxHTTP) error {
	token, appID, err := freeboxToken(f.tokenFile, f.appID)
	if err != nil {
		return err
	}
	var ch struct {
		Challenge string `json:"challenge"`
	}
	if err := f.call(ctx, h, http.MethodGet, "login/", nil, false, &ch); err != nil {
		return err
	}
	mac := hmac.New(sha1.New, []byte(token))
	mac.Write([]byte(ch.Challenge))
	body, _ := json.Marshal(map[string]string{"app_id": appID, "password": hex.EncodeToString(mac.Sum(nil))})
	var s struct {
		SessionToken string `json:"session_token"`
	}
	if err := f.call(ctx, h, http.MethodPost, "login/session/", body, false, &s); err != nil {
		return i18n.Errorf("ouverture de session : %w", err)
	}
	if s.SessionToken == "" {
		return i18n.Errorf("ouverture de session : aucun jeton de session rendu")
	}
	f.session = s.SessionToken
	return nil
}

// call fait un appel ; auth : avec la session (rouverte une fois si la box la refuse).
func (f *freebox) call(ctx context.Context, h *boxHTTP, method, path string, body []byte, auth bool, out any) error {
	for attempt := 0; ; attempt++ {
		hdr := map[string]string{}
		if body != nil {
			hdr["Content-Type"] = "application/json"
		}
		if auth {
			if f.session == "" {
				if err := f.login(ctx, h); err != nil {
					return err
				}
			}
			hdr["X-Fbx-App-Auth"] = f.session
		}
		code, data, err := h.do(ctx, method, f.base+path, body, hdr)
		if err != nil {
			return err
		}
		var r fbxResp
		if err := json.Unmarshal(data, &r); err != nil {
			return i18n.Errorf("%s : HTTP %d, réponse illisible", path, code)
		}
		if !r.Success {
			if auth && attempt == 0 && (code == http.StatusForbidden || r.ErrorCode == "auth_required" || r.ErrorCode == "invalid_session") {
				f.session = ""
				continue
			}
			return fbxError(path, r)
		}
		if out == nil || len(r.Result) == 0 || string(r.Result) == "null" {
			return nil // liste vide : la box omet « result »
		}
		if err := json.Unmarshal(r.Result, out); err != nil {
			return i18n.Errorf("%s : résultat illisible : %v", path, err)
		}
		return nil
	}
}

func fbxError(path string, r fbxResp) error {
	switch r.ErrorCode {
	case "invalid_token":
		return i18n.Errorf("jeton d'application refusé (révoqué dans Freebox OS ? relancer « hypha-agent freebox-autoriser »)")
	case "pending_token":
		return i18n.Errorf("jeton d'application pas encore validé sur la box")
	case "insufficient_rights":
		return i18n.Errorf("%s : droits insuffisants pour l'application (Freebox OS › Paramètres › Gestion des accès)", path)
	}
	msg := r.Msg
	if msg == "" {
		msg = r.ErrorCode
	}
	return fmt.Errorf("%s : %s", path, msg)
}

func (f *freebox) read(ctx context.Context, h *boxHTTP, devices bool) (*boxSnap, error) {
	if f.base == "" {
		base, _, err := fbxDiscover(ctx, h)
		if err != nil {
			return nil, err
		}
		f.base = base
	}
	s := newBoxSnap()
	get := func(path string, out any) error { return f.call(ctx, h, http.MethodGet, path, nil, true, out) }

	var conn struct {
		State    string  `json:"state"`
		Media    string  `json:"media"`
		RateDown float64 `json:"rate_down"`
		RateUp   float64 `json:"rate_up"`
		BandDown float64 `json:"bandwidth_down"`
		BandUp   float64 `json:"bandwidth_up"`
	}
	if err := get("connection/", &conn); err != nil {
		return nil, err
	}
	s.WANKnown, s.WANUp, s.Media = true, conn.State == "up", conn.Media
	s.RateIn, s.RateOut, s.BandIn, s.BandOut = conn.RateDown, conn.RateUp, conn.BandDown, conn.BandUp

	var sys struct {
		UptimeVal float64 `json:"uptime_val"`
		Firmware  string  `json:"firmware_version"`
		Model     struct {
			Pretty string `json:"pretty_name"`
		} `json:"model_info"`
		Sensors []struct {
			ID    string   `json:"id"`
			Value *float64 `json:"value"`
		} `json:"sensors"`
		Fans []struct {
			ID    string   `json:"id"`
			Value *float64 `json:"value"`
		} `json:"fans"`
	}
	if err := get("system/", &sys); err == nil {
		s.Uptime, s.Firmware, s.Model = sys.UptimeVal, sys.Firmware, sys.Model.Pretty
		for _, x := range sys.Sensors {
			if x.Value != nil && x.ID != "" {
				s.Temps[x.ID] = *x.Value
			}
		}
		for _, x := range sys.Fans {
			if x.Value != nil && x.ID != "" {
				s.Fans[x.ID] = *x.Value
			}
		}
	}

	exp, partial, err := f.exposure(get)
	if err != nil {
		return nil, err
	}
	s.Exposure, s.Partial = exp, partial

	if devices {
		total, active, ids, err := f.devices(get)
		if err == nil {
			s.DevicesRead, s.DevTotal, s.DevActive, s.DevIDs = true, total, active, ids
		}
	}
	return s, nil
}

// fbxRedir : redirection de port de Freebox OS (fw/redir).
type fbxRedir struct {
	Enabled  bool   `json:"enabled"`
	Valid    *bool  `json:"valid"`
	Proto    string `json:"ip_proto"`
	WANStart int    `json:"wan_port_start"`
	WANEnd   int    `json:"wan_port_end"`
	LANIP    string `json:"lan_ip"`
	LANPort  int    `json:"lan_port"`
	SrcIP    string `json:"src_ip"`
	Comment  string `json:"comment"`
}

// fbxUPnP : redirection ouverte par un appareil en UPnP (upnpigd/redir). Champs lus au mieux :
// aucune ouverture UPnP n'a pu être relevée sur une vraie box (UPnP coupé au parc).
type fbxUPnP struct {
	Proto   string `json:"proto"`
	ExtPort int    `json:"ext_port"`
	IntIP   string `json:"int_ip"`
	IntPort int    `json:"int_port"`
	Desc    string `json:"desc"`
}

type fbxIncoming struct {
	ID     string `json:"id"`
	Type   string `json:"type"`
	InPort int    `json:"in_port"`
	Active bool   `json:"active"`
}

var fbxServices = map[string]i18n.Msg{
	"https": i18n.F("accès à distance à Freebox OS en HTTPS"), "http": i18n.F("accès à distance à Freebox OS en clair (HTTP)"),
	"ftp": i18n.F("serveur FTP de la box"), "ftp_pasv": i18n.F("serveur FTP de la box (mode passif)"),
	"bittorrent-main": i18n.F("téléchargements BitTorrent de la box"), "bittorrent-dht": i18n.F("téléchargements BitTorrent de la box (DHT)"),
	"openvpn_routed": i18n.F("serveur VPN OpenVPN (routé)"), "openvpn_bridge": i18n.F("serveur VPN OpenVPN (pont)"), "pptp": i18n.F("serveur VPN PPTP"),
	"ipsec_ike": i18n.F("serveur VPN IPsec"), "ipsec_nat": i18n.F("serveur VPN IPsec (NAT)"), "wireguard": i18n.F("serveur VPN WireGuard"),
}

func fbxProto(p string) string {
	switch strings.ToLower(p) {
	case "tcp_udp", "tcp+udp", "both":
		return "tcp+udp"
	case "":
		return "tcp"
	}
	return strings.ToLower(p)
}

func portRange(a, b int) string {
	if b > a {
		return fmt.Sprintf("%d-%d", a, b)
	}
	return strconv.Itoa(a)
}

func (f *freebox) exposure(get func(string, any) error) ([]exposure.Item, []string, error) {
	var items []exposure.Item
	var partial []string
	miss := func(err error) bool {
		if err != nil {
			partial = append(partial, err.Error())
			return true
		}
		return false
	}
	var redirs []fbxRedir
	if err := get("fw/redir/", &redirs); err != nil {
		return nil, nil, err
	}
	for _, r := range redirs {
		if !r.Enabled || (r.Valid != nil && !*r.Valid) {
			continue
		}
		p := fbxProto(r.Proto)
		ports := portRange(r.WANStart, r.WANEnd)
		label := i18n.F("redirection %s/%s → %s:%d", p, ports, r.LANIP, r.LANPort)
		if r.Comment != "" {
			label = i18n.F("%s (%s)", label, r.Comment)
		}
		if r.SrcIP != "" && r.SrcIP != "0.0.0.0" {
			label = i18n.F("%s, réservé à la source %s", label, r.SrcIP)
		}
		items = append(items, exposure.Item{Key: fmt.Sprintf("redir:%s/%s>%s:%d", p, ports, r.LANIP, r.LANPort), Label: label})
	}
	var dmz struct {
		Enabled bool   `json:"enabled"`
		IP      string `json:"ip"`
	}
	if err := get("fw/dmz/", &dmz); !miss(err) && dmz.Enabled {
		items = append(items, exposure.Item{Key: "dmz>" + dmz.IP, Risky: true,
			Label: i18n.F("zone exposée (DMZ) vers %s : tout port non redirigé arrive sur cet appareil", dmz.IP)})
	}
	var upnp struct {
		Enabled bool `json:"enabled"`
	}
	if err := get("upnpigd/config/", &upnp); !miss(err) && upnp.Enabled {
		items = append(items, exposure.Item{Key: "upnp", Risky: true,
			Label: i18n.F("UPnP actif : tout appareil du réseau peut ouvrir un port sans le demander à personne")})
		var ups []fbxUPnP
		if err := get("upnpigd/redir/", &ups); !miss(err) {
			for _, u := range ups {
				p := fbxProto(u.Proto)
				label := i18n.F("ouverture UPnP %s/%d → %s:%d", p, u.ExtPort, u.IntIP, u.IntPort)
				if u.Desc != "" {
					label = i18n.F("%s (%s)", label, u.Desc)
				}
				items = append(items, exposure.Item{Key: fmt.Sprintf("upnp:%s/%d>%s:%d", p, u.ExtPort, u.IntIP, u.IntPort), Label: label})
			}
		}
	}
	var inc []fbxIncoming
	if err := get("fw/incoming/", &inc); !miss(err) {
		for _, s := range inc {
			if !s.Active {
				continue
			}
			what, known := fbxServices[s.ID]
			if !known {
				what = i18n.F("service %s de la box", s.ID)
			}
			items = append(items, exposure.Item{Key: fmt.Sprintf("service:%s/%s/%d", s.ID, fbxProto(s.Type), s.InPort),
				Label: i18n.F("%s sur %s/%d", what, fbxProto(s.Type), s.InPort), Risky: s.ID == "http" || s.ID == "pptp"})
		}
	}
	var v6 struct {
		Enabled  bool `json:"ipv6_enabled"`
		Firewall bool `json:"ipv6_firewall"`
	}
	if err := get("connection/ipv6/config/", &v6); !miss(err) && v6.Enabled && !v6.Firewall {
		items = append(items, exposure.Item{Key: "ipv6-sans-pare-feu", Risky: true,
			Label: i18n.F("pare-feu IPv6 de la box coupé : chaque appareil joignable en IPv6 l'est depuis Internet")})
	}
	return items, partial, nil
}

func (f *freebox) devices(get func(string, any) error) (total, active int, ids []string, err error) {
	var ifs []struct {
		Name  string `json:"name"`
		Count int    `json:"host_count"`
	}
	if err := get("lan/browser/interfaces/", &ifs); err != nil {
		return 0, 0, nil, err
	}
	for _, i := range ifs {
		if i.Count == 0 || i.Name == "" {
			continue
		}
		var hosts []struct {
			Active  bool   `json:"active"`
			ID      string `json:"id"`
			L2Ident struct {
				ID string `json:"id"`
			} `json:"l2ident"`
		}
		if err := get("lan/browser/"+url.PathEscape(i.Name)+"/", &hosts); err != nil {
			return 0, 0, nil, err
		}
		total += len(hosts)
		for _, x := range hosts {
			if x.Active {
				active++
			}
			if id := devID(x.L2Ident.ID, x.ID); id != "" {
				ids = append(ids, id)
			}
		}
	}
	return total, active, ids, nil
}

// ── Autorisation (commande « hypha-agent freebox-autoriser ») ─────────────────────────────────

// FreeboxAuthorize demande un jeton d'application à la box et attend l'appui sur la flèche droite
// de la box (ou la validation sur son écran). Rend le JSON à poser dans app_token_file, et
// l'empreinte de l'autorité du certificat (à comparer, ou à poser en tls_pin).
func FreeboxAuthorize(ctx context.Context, rawURL, appID, deviceName, version string, out io.Writer) (tokenJSON []byte, pin string, err error) {
	if u, err := url.Parse(rawURL); err != nil || u.Host == "" || (u.Scheme != "https" && u.Scheme != "http") {
		return nil, "", i18n.Errorf("url invalide %q (https://mafreebox.freebox.fr)", rawURL)
	}
	h := newBoxHTTP(config.BoxConfig{URL: strings.TrimRight(rawURL, "/"), Timeout: config.Duration(10 * time.Second)}, nil)
	base, model, err := fbxDiscover(ctx, h)
	if err != nil {
		return nil, "", err
	}
	pin = h.pin.Pin
	fmt.Fprintln(out, i18n.F("Box : %s, certificat %q, autorité %s", model, h.pin.Name, pin).In(i18n.Lang()))
	f := &freebox{base: base}
	body, _ := json.Marshal(map[string]string{"app_id": appID, "app_name": "HYPHA", "app_version": version, "device_name": deviceName})
	var auth struct {
		AppToken string `json:"app_token"`
		TrackID  int    `json:"track_id"`
	}
	if err := f.call(ctx, h, http.MethodPost, "login/authorize/", body, false, &auth); err != nil {
		return nil, "", err
	}
	if auth.AppToken == "" {
		return nil, "", i18n.Errorf("la box n'a rendu aucun jeton")
	}
	fmt.Fprintln(out, i18n.F("Validez la demande sur la box (flèche droite de l'afficheur, ou écran de la Freebox) : 2 minutes au plus.").In(i18n.Lang()))
	deadline := time.Now().Add(2 * time.Minute)
	for time.Now().Before(deadline) {
		var st struct {
			Status string `json:"status"`
		}
		if err := f.call(ctx, h, http.MethodGet, "login/authorize/"+strconv.Itoa(auth.TrackID), nil, false, &st); err != nil {
			return nil, "", err
		}
		switch st.Status {
		case "granted":
			data, _ := json.MarshalIndent(map[string]string{"app_id": appID, "app_token": auth.AppToken}, "", "  ")
			return append(data, '\n'), pin, nil
		case "denied":
			return nil, "", i18n.Errorf("demande refusée sur la box")
		case "timeout":
			return nil, "", i18n.Errorf("demande expirée sur la box")
		case "unknown":
			return nil, "", i18n.Errorf("demande inconnue de la box (jeton révoqué ?)")
		}
		select {
		case <-ctx.Done():
			return nil, "", ctx.Err()
		case <-time.After(2 * time.Second):
		}
	}
	return nil, "", i18n.Errorf("aucune validation sur la box en 2 minutes")
}
