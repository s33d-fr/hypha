package synthetics

import (
	"context"
	"fmt"
	"net"
	"net/netip"
	"syscall"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

// Garde des sorties réseau (revue C2) : un test synthétique vient du serveur, et un membre de
// l'organisation peut l'écrire. Sans garde, l'agent lirait les métadonnées du nuage de l'hôte
// (169.254.169.254, fd00:ec2::254 : identifiants IAM d'une instance) et les renverrait au serveur,
// ou ailleurs par l'extraction d'un test multi-étapes. Les adresses privées restent permises :
// c'est la fonction d'un emplacement privé. Le contrôle porte sur l'adresse réellement jointe,
// après résolution et à chaque redirection : un nom qui change d'adresse n'y échappe pas.

// ec2IPv6Metadata : service de métadonnées d'AWS en IPv6 (hors de fe80::/10).
var ec2IPv6Metadata = netip.MustParseAddr("fd00:ec2::254")

// BlockedAddr dit si une adresse est refusée par défaut : 169.254.0.0/16 (IPv4 « mappée » en IPv6
// comprise), fe80::/10 et fd00:ec2::254.
func BlockedAddr(a netip.Addr) bool {
	a = a.Unmap().WithZone("")
	if a.Is4() {
		return a.IsLinkLocalUnicast()
	}
	return a.IsLinkLocalUnicast() || a == ec2IPv6Metadata
}

// ErrLinkLocal : adresse refusée (lien local, métadonnées du nuage).
var ErrLinkLocal = i18n.Errorf("adresse de lien local refusée (métadonnées du nuage) ; synthetics.allow_link_local: true pour l'autoriser")

type refusedAddr struct{ addr string }

func (e *refusedAddr) Error() string { return fmt.Sprintf("%s : %v", e.addr, ErrLinkLocal) }
func (e *refusedAddr) Unwrap() error { return ErrLinkLocal }

// errMsg rend le texte d'une erreur de sonde, traduisible quand il vient du paquet.
func errMsg(err error) i18n.Msg {
	if r, ok := err.(*refusedAddr); ok {
		return i18n.F("%s : %s", r.addr, ErrLinkLocal)
	}
	return i18n.FromErr(err)
}

type linkLocalKey struct{}

// withLinkLocal règle la garde pour les sondes lancées avec ce contexte.
func withLinkLocal(ctx context.Context, allow bool) context.Context {
	return context.WithValue(ctx, linkLocalKey{}, allow)
}

func linkLocalAllowed(ctx context.Context) bool {
	v, _ := ctx.Value(linkLocalKey{}).(bool)
	return v
}

// checkAddr refuse une adresse « ip » ou « ip:port » de lien local, sauf si le contexte l'autorise.
// Une adresse illisible n'est pas refusée ici (la connexion échouera d'elle-même).
func checkAddr(ctx context.Context, address string) error {
	if linkLocalAllowed(ctx) {
		return nil
	}
	host := address
	if h, _, err := net.SplitHostPort(address); err == nil {
		host = h
	}
	a, err := netip.ParseAddr(host)
	if err != nil {
		return nil
	}
	if BlockedAddr(a) {
		return &refusedAddr{addr: a.Unmap().WithZone("").String()}
	}
	return nil
}

// guardedDialer rend le composeur de toutes les sorties du paquet : l'adresse jointe est vérifiée
// juste avant la connexion (aucun paquet n'est envoyé vers une adresse refusée).
func guardedDialer(ctx context.Context, timeout time.Duration) *net.Dialer {
	d := &net.Dialer{Timeout: timeout}
	if !linkLocalAllowed(ctx) {
		d.Control = func(_, address string, _ syscall.RawConn) error { return checkAddr(ctx, address) }
	}
	return d
}
