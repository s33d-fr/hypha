package integrations

import (
	"context"
	"fmt"
	"net"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// ── Défense : ports en écoute sur le réseau (0.17.0) ─────────────────────────────────────────
//
// Ports TCP en écoute et ports UDP ouverts sans pair, hors boucle locale (127.0.0.0/8, ::1). Un
// port UDP de la plage éphémère est un client (résolution DNS, NTP…) : ignoré, comme les ports
// clients DHCP (68) et DHCPv6 (546). Un port TCP de la plage éphémère change à chaque démarrage
// (RPC, NFS, services Windows) : il est suivi par le nom de son processus, pas par son numéro. La
// plage est celle du système (Linux : ip_local_port_range ; Windows : réglages TCP et UDP, 6005 sur
// un serveur Exchange). Windows : un port UDP réservé (512-1023) ouvert par System sur toutes les
// adresses vient du client NFS, tiré à chaque démarrage : suivi comme port variable de System.
// « En écoute sur le réseau » ne dit pas « joignable depuis Internet » : le pare-feu de l'hôte ou la
// box peuvent le fermer.
//
// Version des règles (fichier exposition-listeners.json) : 1 de 0.17.0 à 0.17.2 (plage 49152 sous
// Windows, ni port réservé ni client DHCP) ; 2 depuis 0.17.3. Une référence de version 1 est portée
// à la version 2 au premier relevé, à partir du même relevé des sockets (migrateListeners).
//
// Mesures : defense.listeners.exposed, defense.listeners.new. Contrôle : defense.listeners
// (avertissement tant qu'un port n'est pas dans la référence acceptée). Événements (source
// defense) : référence posée au premier relevé, puis chaque port ouvert ou fermé.

// listenSock : un socket en écoute relevé par la plateforme.
type listenSock struct {
	Proto   string // tcp, udp
	Addr    net.IP
	Port    uint32
	Process string
}

type listeners struct {
	cfg      config.DefenseListeners
	post     func(string, map[string]any)
	tracker  *exposure.Tracker
	ignore   map[string]bool
	plat     listenPlatform
	migrated bool
}

// listenersVersion : version des règles qui donnent les clés (voir l'en-tête).
const listenersVersion = 2

// keyRules : règles qui donnent la clé d'un socket. Règles illisibles (plage dynamique jamais lue) :
// le relevé n'est pas comparé et la référence reste telle quelle ; wait : aucun contrôle émis (premières
// minutes, le temps que le système réponde) ; unknown : contrôle inconnu.
type keyRules struct {
	low         func(proto string) uint32 // début de la plage éphémère (0 : aucune)
	reserved    func(s listenSock) bool   // port réservé tiré au démarrage, suivi par processus
	dhcpClients bool                      // ignorer les ports clients DHCP (68) et DHCPv6 (546)
	wait        string
	unknown     string
}

// rangeGrace : délai sans contrôle quand la plage dynamique n'a encore jamais été lue (démarrage de
// l'agent avant WMI) ; au-delà, le contrôle est inconnu, et l'évaluateur le compte en avertissement.
const rangeGrace = 5 * time.Minute

// dynamicRange garde le début de la plage dynamique par protocole, relu au plus une fois par heure.
// Une lecture ratée garde la dernière lecture réussie et réessaie 5 minutes plus tard ; tant qu'aucune
// lecture n'a réussi, elle réessaie à chaque relevé et la plage est inconnue : retomber sur 49152
// ferait passer pour nouveaux tous les ports d'un hôte dont la plage commence plus bas.
type dynamicRange struct {
	read      func(proto string) uint32
	mu        sync.Mutex
	next      time.Time
	vals      map[string]uint32
	failSince time.Time // première lecture ratée sans lecture réussie avant
}

// load relit la plage si c'est l'heure ; rend vrai si une plage est connue, et sinon depuis quand
// la lecture échoue.
func (d *dynamicRange) load(now time.Time) (known bool, failSince time.Time) {
	d.mu.Lock()
	defer d.mu.Unlock()
	if d.vals == nil || !now.Before(d.next) {
		t, u := d.read("tcp"), d.read("udp")
		switch {
		case t > 0 && u > 0:
			d.vals, d.next, d.failSince = map[string]uint32{"tcp": t, "udp": u}, now.Add(time.Hour), time.Time{}
		case d.vals != nil:
			d.next = now.Add(5 * time.Minute)
		case d.failSince.IsZero():
			d.failSince = now
		}
	}
	return d.vals != nil, d.failSince
}

func (d *dynamicRange) get(proto string) uint32 {
	d.mu.Lock()
	defer d.mu.Unlock()
	return d.vals[proto]
}

// listenPlatform : lecture des sockets et règles de clé, propres au système. legacyRules : règles
// de la version 1, pour porter une référence ancienne.
type listenPlatform interface {
	sockets(ctx context.Context) ([]listenSock, error)
	rules() keyRules
	legacyRules() keyRules
}

// windowsReserved : port UDP réservé (512-1023) ouvert par System sur toutes les adresses. Le client
// NFS de Windows en tient deux, tirés à chaque démarrage ; NetBIOS (137, 138) reste sous 512.
func windowsReserved(s listenSock) bool {
	return s.Proto == "udp" && s.Process == "System" && s.Port >= 512 && s.Port <= 1023 && s.Addr != nil && s.Addr.IsUnspecified()
}

// windowsReservedKey : clé des ports réservés de System (windowsReserved).
const windowsReservedKey = "udp/variable:System"

func newListeners(cfg config.DefenseListeners, d Deps) *listeners {
	ig := map[string]bool{}
	for _, s := range cfg.Ignore {
		ig[strings.ToLower(strings.TrimSpace(s))] = true
	}
	return &listeners{cfg: cfg, post: d.Post, tracker: exposure.NewVersioned(d.Store, "listeners", listenersVersion), ignore: ig,
		plat: newListenPlatform()}
}

func (l *listeners) name() string          { return "defense_listeners" }
func (l *listeners) period() time.Duration { return time.Minute }
func (l *listeners) close()                {}

func (l *listeners) collect(ctx context.Context, now time.Time, b *model.SeriesBuilder, tags model.TagFunc) ([]model.Check, string) {
	socks, err := l.plat.sockets(ctx)
	if err != nil {
		return nil, i18n.F("erreur : %v", err).String()
	}
	rules := l.plat.rules()
	if rules.wait != "" {
		return nil, i18n.F("partiel : %s", rules.wait).String()
	}
	if rules.unknown != "" {
		c := model.Check{TS: model.Ms(now), Name: "defense.listeners", Status: model.CheckUnknown, Tags: tags(),
			Message: i18n.F("ports en écoute sur le réseau : %s ; relevé non comparé, référence gardée", rules.unknown)}
		return []model.Check{c}, i18n.F("partiel : %s", rules.unknown).String()
	}
	items := listenItems(socks, rules, l.ignore)
	if !l.migrated {
		err := l.tracker.Migrate(func(f *exposure.File) { migrateListeners(f, socks, l.plat.legacyRules(), rules, l.ignore, items) })
		if err != nil {
			return nil, i18n.F("erreur : référence d'exposition non portée à la version courante : %v", err).String()
		}
		l.migrated = true
	}
	res, err := l.tracker.Update(now, items)
	if err != nil {
		return nil, i18n.F("erreur : référence d'exposition non écrite : %v", err).String()
	}
	ts := model.Ms(now)
	b.Gauge("defense.listeners.exposed", "count", float64(len(res.Current)))
	b.Gauge("defense.listeners.new", "count", float64(len(res.New)))
	t := tags()
	c := exposureCheck(ts, "defense.listeners", "listeners", i18n.F("ports en écoute sur le réseau"), res, t)
	if evs := exposureEvents(ts, "defense", "defense_listeners", "listeners", i18n.F("Ports en écoute sur le réseau"), res, t); len(evs) > 0 && l.post != nil {
		l.post(routeEvents, map[string]any{"events": evs})
	}
	return []model.Check{c}, "ok"
}

// sockKey : clé d'un socket selon des règles ; ok faux pour un socket qui n'est pas compté.
func sockKey(s listenSock, r keyRules, ignore map[string]bool) (key string, dynamic, ok bool) {
	if s.Addr == nil || s.Addr.IsLoopback() {
		return "", false, false
	}
	if v4 := s.Addr.To4(); v4 != nil && v4[0] == 127 {
		return "", false, false
	}
	var low uint32
	if r.low != nil {
		low = r.low(s.Proto)
	}
	if s.Proto == "udp" && low > 0 && s.Port >= low {
		return "", false, false // client UDP (port tiré au hasard), pas un service
	}
	if r.dhcpClients && s.Proto == "udp" && (s.Port == 68 || s.Port == 546) {
		return "", false, false // client DHCP ou DHCPv6
	}
	num := s.Proto + "/" + strconv.FormatUint(uint64(s.Port), 10)
	if ignore[num] {
		return "", false, false
	}
	if (s.Proto == "tcp" && low > 0 && s.Port >= low) || (r.reserved != nil && r.reserved(s)) {
		name := s.Process
		if name == "" {
			name = "inconnu"
		}
		return s.Proto + "/variable:" + name, true, true
	}
	return num, false, true
}

// listenItems regroupe les sockets par clé (IPv4 et IPv6 ensemble).
func listenItems(socks []listenSock, r keyRules, ignore map[string]bool) []exposure.Item {
	type group struct {
		proto, key   string
		port         uint32
		dynamic      bool
		addrs, procs map[string]bool
	}
	groups := map[string]*group{}
	for _, s := range socks {
		key, dynamic, ok := sockKey(s, r, ignore)
		if !ok {
			continue
		}
		g := groups[key]
		if g == nil {
			g = &group{proto: s.Proto, key: key, port: s.Port, dynamic: dynamic, addrs: map[string]bool{}, procs: map[string]bool{}}
			groups[key] = g
		}
		a := "toutes les adresses"
		if !s.Addr.IsUnspecified() {
			a = s.Addr.String()
		}
		g.addrs[a] = true
		if s.Process != "" {
			g.procs[s.Process] = true
		}
	}
	out := make([]exposure.Item, 0, len(groups))
	for _, g := range groups {
		where := i18n.F("toutes les adresses")
		if !g.addrs["toutes les adresses"] {
			where = joinFirst(model.SortedKeys(g.addrs), 3)
		}
		var label i18n.Msg
		if g.dynamic {
			label = i18n.F("%s, port variable de %s (port %d aujourd'hui), sur %s", g.proto, strings.TrimPrefix(g.key, g.proto+"/variable:"), g.port, where)
		} else {
			label = i18n.F("%s/%d sur %s", g.proto, g.port, where)
			if len(g.procs) > 0 {
				label = i18n.F("%s (%s)", label, joinFirst(model.SortedKeys(g.procs), 3))
			}
		}
		out = append(out, exposure.Item{Key: g.key, Label: label})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Key < out[j].Key })
	return out
}

// migrateListeners porte une référence de la version 1 aux règles courantes, à partir du même relevé
// des sockets : une clé courante est acceptée si l'un de ses sockets donnait une clé acceptée ; le
// dernier relevé suit, pour qu'aucun port ne soit annoncé ouvert ou fermé par le seul changement de
// règles ; un socket désormais ignoré (client DHCP) sort des deux. Ports réservés de System d'un
// démarrage précédent (même libellé, autre numéro) : comptés comme le port variable de System.
func migrateListeners(f *exposure.File, socks []listenSock, old, cur keyRules, ignore map[string]bool, items []exposure.Item) {
	byKey := map[string]exposure.Item{}
	for _, it := range items {
		byKey[it.Key] = it
	}
	from := map[string]map[string]bool{} // clé courante → clés de la version 1
	oldLive, oldKept := map[string]bool{}, map[string]bool{}
	for _, s := range socks {
		ko, _, oko := sockKey(s, old, ignore)
		if !oko {
			continue
		}
		oldLive[ko] = true
		kn, _, okn := sockKey(s, cur, ignore)
		if !okn {
			continue
		}
		oldKept[ko] = true
		if ko != kn {
			if from[kn] == nil {
				from[kn] = map[string]bool{}
			}
			from[kn][ko] = true
		}
	}
	for _, m := range []map[string]exposure.Item{f.Accepted, f.Observed} {
		if m == nil {
			continue
		}
		for kn, olds := range from {
			hit := false
			for ko := range olds {
				if _, ok := m[ko]; ok {
					hit = true
					delete(m, ko)
				}
			}
			if hit {
				m[kn] = byKey[kn]
			}
		}
		for ko := range oldLive {
			if !oldKept[ko] {
				delete(m, ko)
			}
		}
		if it, ok := byKey[windowsReservedKey]; ok {
			for k, v := range m {
				if staleReserved(k, v) {
					delete(m, k)
					m[it.Key] = it
				}
			}
		}
	}
}

// staleReserved : élément de version 1 d'un port réservé de System (windowsReserved).
func staleReserved(k string, it exposure.Item) bool {
	p, err := strconv.ParseUint(strings.TrimPrefix(k, "udp/"), 10, 32)
	if !strings.HasPrefix(k, "udp/") || err != nil || p < 512 || p > 1023 {
		return false
	}
	return it.Label.String() == fmt.Sprintf("udp/%d sur toutes les adresses (System)", p)
}

func joinFirst(l []string, n int) i18n.Msg {
	if len(l) > n {
		return i18n.F("%s et %d autre(s)", strings.Join(l[:n], ", "), len(l)-n)
	}
	return i18n.Raw(strings.Join(l, ", "))
}
