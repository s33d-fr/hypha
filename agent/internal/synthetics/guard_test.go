package synthetics

import (
	"context"
	"errors"
	"net"
	"net/http"
	"net/http/httptest"
	"net/netip"
	"strings"
	"sync/atomic"
	"testing"
)

func TestBlockedAddr(t *testing.T) {
	for addr, want := range map[string]bool{
		"169.254.169.254":        true,
		"169.254.0.1":            true,
		"::ffff:169.254.169.254": true,
		"fe80::1%eth0":           true,
		"fd00:ec2::254":          true,
		"fd00:ec2::253":          false,
		"172.20.0.1":             false,
		"172.16.1.10":            false,
		"172.24.1.1":             false,
		"127.0.0.1":              false,
		"::1":                    false,
		"8.8.8.8":                false,
		"2001:db8::1":            false,
	} {
		if got := BlockedAddr(netip.MustParseAddr(addr)); got != want {
			t.Errorf("%s : bloquée=%v, attendu %v", addr, got, want)
		}
	}
	ctx := context.Background()
	if err := checkAddr(ctx, "[fe80::1%eth0]:80"); !errors.Is(err, ErrLinkLocal) {
		t.Errorf("hôte:port IPv6 à zone non refusé : %v", err)
	}
	if err := checkAddr(withLinkLocal(ctx, true), "169.254.169.254:80"); err != nil {
		t.Errorf("allow_link_local sans effet : %v", err)
	}
	if err := checkAddr(ctx, "172.18.2.3:443"); err != nil {
		t.Errorf("adresse privée refusée : %v", err)
	}
}

// Une redirection vers les métadonnées du nuage est refusée avant toute connexion ; la sonde HTTP, le
// multi-étapes, TCP, TLS, ICMP et un nameserver explicite rendent le même refus.
func TestLinkLocalRefused(t *testing.T) {
	var hits atomic.Int32
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		hits.Add(1)
		http.Redirect(w, r, "http://169.254.169.254/latest/meta-data/iam/security-credentials/", http.StatusFound)
	}))
	t.Cleanup(srv.Close)
	ctx := withLinkLocal(context.Background(), false)

	r := probeHTTP(ctx, srv.URL+"/", map[string]any{})
	if r.OK || !strings.Contains(r.Error.String(), "lien local refusée") || hits.Load() != 1 {
		t.Fatalf("redirection vers 169.254.169.254 : %+v (requêtes %d)", r, hits.Load())
	}
	r = probeMultistep(ctx, []Step{{Name: "jeton", URL: "http://169.254.169.254/latest/api/token", Method: "PUT"}}, map[string]any{})
	if r.OK || !strings.Contains(r.Error.String(), "lien local refusée") {
		t.Fatalf("multi-étapes : %+v", r)
	}
	for kind, target := range map[string]string{"tcp": "169.254.169.254:80", "ssl": "169.254.169.254:443",
		"icmp": "169.254.169.254", "smtp": "[fe80::1]:25"} {
		r := Execute(ctx, Test{ID: 1, Kind: kind, Target: target, Config: map[string]any{"timeout_s": 1.0}})
		if r.OK || !strings.Contains(r.Error.String(), "lien local refusée") {
			t.Errorf("%s %s : %+v", kind, target, r)
		}
	}
	r = Execute(ctx, Test{ID: 2, Kind: "dns", Target: "example.org", Config: map[string]any{"nameserver": "169.254.169.254", "timeout_s": 1.0}})
	if r.OK || !strings.Contains(r.Error.String(), "lien local refusée") {
		t.Errorf("nameserver de lien local : %+v", r)
	}
	// Une adresse privée reste permise (fonction d'un emplacement privé) : la sonde atteint le serveur.
	ok := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) { w.Write([]byte("ok")) }))
	t.Cleanup(ok.Close)
	if r := probeHTTP(ctx, ok.URL+"/", map[string]any{}); !r.OK {
		t.Fatalf("boucle locale refusée : %+v", r)
	}
	// Le composeur garde la règle même sans contexte réglé (défaut : refus).
	d := guardedDialer(context.Background(), 0)
	if _, err := d.DialContext(context.Background(), "tcp", "169.254.169.254:80"); !errors.Is(err, ErrLinkLocal) {
		var ne net.Error
		t.Fatalf("composeur par défaut : %v (net.Error=%v)", err, errors.As(err, &ne))
	}
}
