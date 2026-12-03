package config

import (
	"fmt"
	"net"
	"net/url"
	"regexp"
	"strings"
	"time"
)

// Défense et box opérateur (0.17.0).
//
// Box : lecture de la box Internet par son interface locale (Freebox OS, Livebox) : ligne, débit,
// appareils (nombre seul), et tout ce que la box ouvre vers Internet (redirections, UPnP, zone
// exposée, accès à distance, services de la box, pare-feu IPv6). Lecture seule : l'agent ne change
// rien à la box.
//
// Défense : sur l'hôte, ports en écoute sur le réseau, rafales d'échecs d'authentification (lues
// dans les journaux collectés) et sondages web (lus dans les journaux d'accès, jamais envoyés).
// Détection seule : aucun blocage.

// IntegrationsDefense : box et défense, à plat dans « integrations » (inline).
type IntegrationsDefense struct {
	Boxes   []BoxConfig   `yaml:"boxes"`
	Defense DefenseConfig `yaml:"defense"`
}

// BoxConfig : une box opérateur. type : freebox ou livebox.
//
// Freebox : app_token_file = fichier (600) qui porte le jeton d'application rendu par
// « hypha-agent freebox-autoriser » (ou le JSON de cette commande) ; app_id = l'application
// autorisée sur la box. Livebox : compte de l'interface (admin) et son mot de passe (password ou,
// mieux, password_file en 600).
//
// tls_pin : empreinte « sha256/<base64> » de la clé de l'autorité qui signe le certificat de la box
// si elle est présentée, sinon du certificat lui-même. Vide : retenue au premier contact, avec le
// nom du certificat ; un changement ensuite coupe la lecture (box remplacée ou interception).
type BoxConfig struct {
	Name            string            `yaml:"name"`
	Type            string            `yaml:"type"`
	URL             string            `yaml:"url"`
	AppID           string            `yaml:"app_id"`
	AppTokenFile    string            `yaml:"app_token_file"`
	Username        string            `yaml:"username"`
	Password        string            `yaml:"password"`
	PasswordFile    string            `yaml:"password_file"`
	TLSPin          string            `yaml:"tls_pin"`
	Interval        Duration          `yaml:"interval"`
	DevicesInterval Duration          `yaml:"devices_interval"`
	Timeout         Duration          `yaml:"timeout"`
	Tags            map[string]string `yaml:"tags"`
}

// DefenseConfig : surveillance de l'hôte.
type DefenseConfig struct {
	Listeners DefenseListeners `yaml:"listeners"`
	Auth      DefenseAuth      `yaml:"auth"`
	Web       DefenseWeb       `yaml:"web"`
}

// DefenseListeners : ports TCP en écoute et ports UDP ouverts sous la plage éphémère, hors boucle
// locale. ignore : « tcp/22 », « udp/5353 ».
type DefenseListeners struct {
	Enabled bool     `yaml:"enabled"`
	Ignore  []string `yaml:"ignore"`
}

// DefenseAuth : échecs d'authentification lus dans les journaux collectés (SSH, SMTP, IMAP et
// POP, ouverture de session Windows si le canal Security est collecté).
type DefenseAuth struct {
	Enabled        bool     `yaml:"enabled"`
	Threshold      int      `yaml:"threshold"`       // échecs d'une même adresse dans la fenêtre
	TotalThreshold int      `yaml:"total_threshold"` // échecs de toutes les adresses dans la fenêtre
	Window         Duration `yaml:"window"`
	IgnoreSources  []string `yaml:"ignore_sources"` // adresses ou réseaux (CIDR)
}

// DefenseWeb : sondages web lus dans les journaux d'accès (formats common et combined, avec ou
// sans « vhost:port » en tête). Lignes lues sur place, jamais envoyées au serveur.
type DefenseWeb struct {
	Enabled       Tristate `yaml:"enabled"` // auto = si un journal d'accès existe
	AccessLogs    []string `yaml:"access_logs"`
	Threshold     int      `yaml:"threshold"`
	Window        Duration `yaml:"window"`
	IgnoreSources []string `yaml:"ignore_sources"`
	MaxReadMB     int      `yaml:"max_read_mb"` // octets lus au plus par passage, tous fichiers
}

// DefaultAccessLogs : journaux d'accès cherchés par défaut (fichiers courants, jamais les rotations).
var DefaultAccessLogs = []string{"/var/log/nginx/*access*.log", "/var/log/apache2/*access*.log", "/var/log/httpd/*access*log"}

const (
	defaultBoxAppID = "fr.s33d.hypha"
	// BoxTypeFreebox et BoxTypeLivebox : box reconnues.
	BoxTypeFreebox = "freebox"
	BoxTypeLivebox = "livebox"
)

func defaultsDefense(c *Config) {
	c.Integrations.Defense = DefenseConfig{
		Listeners: DefenseListeners{Enabled: true},
		Auth:      DefenseAuth{Enabled: true, Threshold: 20, TotalThreshold: 200, Window: Duration(10 * time.Minute)},
		Web: DefenseWeb{Enabled: "auto", AccessLogs: append([]string(nil), DefaultAccessLogs...), Threshold: 20,
			Window: Duration(10 * time.Minute), MaxReadMB: 32},
	}
}

func (c *Config) normalizeDefense() {
	for i := range c.Integrations.Boxes {
		b := &c.Integrations.Boxes[i]
		b.Name, b.Type = strings.TrimSpace(b.Name), strings.ToLower(strings.TrimSpace(b.Type))
		b.URL = strings.TrimRight(strings.TrimSpace(b.URL), "/")
		if b.Type == BoxTypeFreebox && b.AppID == "" {
			b.AppID = defaultBoxAppID
		}
		if b.Type == BoxTypeLivebox && b.Username == "" {
			b.Username = "admin"
		}
		if b.Interval == 0 {
			b.Interval = Duration(time.Minute)
		}
		if b.DevicesInterval == 0 {
			b.DevicesInterval = Duration(5 * time.Minute)
		}
		if b.Timeout == 0 {
			b.Timeout = Duration(10 * time.Second)
		}
	}
	d := &c.Integrations.Defense
	if d.Web.MaxReadMB == 0 {
		d.Web.MaxReadMB = 32
	}
}

var (
	boxPinRe    = regexp.MustCompile(`^sha256/[A-Za-z0-9+/]{43}=$`)
	protoPortRe = regexp.MustCompile(`^(tcp|udp)/[0-9]{1,5}$`)
)

func (c *Config) validateDefense(add, warn vfn) {
	seen := map[string]bool{}
	for i, b := range c.Integrations.Boxes {
		at := fmt.Sprintf("integrations.boxes[%d]", i)
		switch {
		case b.Name == "":
			add("%s : name manquant", at)
		case !instanceNameRe.MatchString(b.Name):
			add("%s : name invalide %q (minuscules, chiffres, - et _, 32 au plus)", at, b.Name)
		case seen[b.Name]:
			add("%s : name %q en double", at, b.Name)
		}
		seen[b.Name] = true
		at = fmt.Sprintf("%s (%s)", at, b.Name)
		if b.URL == "" {
			add("%s : url manquante (https://adresse de la box)", at)
		} else if u, err := url.Parse(b.URL); err != nil || (u.Scheme != "https" && u.Scheme != "http") || u.Host == "" {
			add("%s.url invalide : %q (https://adresse de la box)", at, b.URL)
		} else if u.Scheme == "http" {
			warn("%s : url en clair (http) : la session de la box passe en clair sur le réseau local ; https conseillé", at)
		}
		switch b.Type {
		case BoxTypeFreebox:
			if b.AppTokenFile == "" {
				add("%s : app_token_file manquant (fichier rendu par « hypha-agent freebox-autoriser »)", at)
			} else if !absPath(b.AppTokenFile) {
				add("%s.app_token_file : chemin absolu attendu", at)
			}
			if b.Password != "" || b.PasswordFile != "" {
				warn("%s : password ignoré pour une Freebox (jeton d'application seul)", at)
			}
		case BoxTypeLivebox:
			if b.Password == "" && b.PasswordFile == "" {
				add("%s : password ou password_file manquant (compte %s de la Livebox)", at, b.Username)
			}
			if b.Password != "" && b.PasswordFile != "" {
				add("%s : password et password_file à la fois", at)
			}
			if b.PasswordFile != "" && !absPath(b.PasswordFile) {
				add("%s.password_file : chemin absolu attendu", at)
			}
		case "":
			add("%s : type manquant (freebox ou livebox)", at)
		default:
			add("%s : type %q inconnu (freebox ou livebox)", at, b.Type)
		}
		if b.TLSPin != "" && !boxPinRe.MatchString(b.TLSPin) {
			add("%s.tls_pin invalide : sha256/<44 caractères base64> attendu", at)
		}
		if d := b.Interval.D(); d < 15*time.Second || d > time.Hour {
			add("%s.interval %s hors de 15s à 1h", at, d)
		}
		if d := b.DevicesInterval.D(); d < time.Minute || d > 24*time.Hour {
			add("%s.devices_interval %s hors de 1m à 24h", at, d)
		}
		if d := b.Timeout.D(); d < time.Second || d > time.Minute {
			add("%s.timeout %s hors de 1s à 1m", at, d)
		}
		validTags(add, at, b.Tags)
	}

	d := c.Integrations.Defense
	const p = "integrations.defense."
	for _, s := range d.Listeners.Ignore {
		if !protoPortRe.MatchString(strings.ToLower(strings.TrimSpace(s))) {
			add("%slisteners.ignore : %q (tcp/22 ou udp/5353 attendu)", p, s)
		}
	}
	if d.Auth.Threshold < 1 || d.Auth.Threshold > 100000 {
		add("%sauth.threshold %d hors de 1 à 100000", p, d.Auth.Threshold)
	}
	if d.Auth.TotalThreshold < 1 || d.Auth.TotalThreshold > 10000000 {
		add("%sauth.total_threshold %d hors de 1 à 10000000", p, d.Auth.TotalThreshold)
	}
	if w := d.Auth.Window.D(); w < time.Minute || w > 24*time.Hour {
		add("%sauth.window %s hors de 1m à 24h", p, w)
	}
	validSources(add, p+"auth.ignore_sources", d.Auth.IgnoreSources)
	switch d.Web.Enabled {
	case "auto", "true", "false":
	default:
		add("%sweb.enabled : auto, true ou false attendu", p)
	}
	for _, g := range d.Web.AccessLogs {
		if !absPath(g) {
			add("%sweb.access_logs : %q : chemin absolu attendu", p, g)
		}
	}
	if d.Web.Threshold < 1 || d.Web.Threshold > 100000 {
		add("%sweb.threshold %d hors de 1 à 100000", p, d.Web.Threshold)
	}
	if w := d.Web.Window.D(); w < time.Minute || w > 24*time.Hour {
		add("%sweb.window %s hors de 1m à 24h", p, w)
	}
	if d.Web.MaxReadMB < 1 || d.Web.MaxReadMB > 512 {
		add("%sweb.max_read_mb %d hors de 1 à 512", p, d.Web.MaxReadMB)
	}
	validSources(add, p+"web.ignore_sources", d.Web.IgnoreSources)

	for _, s := range append([]SuricataConfig{c.Integrations.Suricata}, c.Integrations.DedicatedExtra.Suricata...) {
		if s.AlertEvents < 0 || s.AlertEvents > 3 {
			add("integrations.suricata.alert_events %d hors de 0 à 3 (0 = aucun événement)", s.AlertEvents)
		}
	}
}

func validSources(add vfn, at string, list []string) {
	for _, a := range list {
		a = strings.TrimSpace(a)
		if _, _, err := net.ParseCIDR(a); err != nil && net.ParseIP(a) == nil {
			add("%s : %q (adresse ou réseau CIDR attendu)", at, a)
		}
	}
}
