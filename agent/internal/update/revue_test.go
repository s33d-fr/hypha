package update

import (
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"io"
	"io/fs"
	"log/slog"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

func TestCompareVersions(t *testing.T) {
	for _, c := range []struct {
		a, b string
		want int
		ok   bool
	}{
		{"0.16.0", "0.15.2", 1, true},
		{"0.15.2", "0.16.0", -1, true},
		{"0.15.10", "0.15.9", 1, true},
		{"v1.0.0", "1.0.0", 0, true},
		{"0.16.0-essai", "0.16.0", -1, true},
		{"0.16.0", "0.16.0-essai", 1, true},
		{"0.16.0-rc.2", "0.16.0-rc.10", -1, true},
		{"0.16.0-1", "0.16.0-alpha", -1, true},
		{"0.16.0+build5", "0.16.0", 0, true},
		{"0.16", "0.15.2", 0, false},
		{"dev", "0.15.2", 0, false},
		{"0.16.0-", "0.15.2", 0, false},
	} {
		got, ok := CompareVersions(c.a, c.b)
		if got != c.want || ok != c.ok {
			t.Errorf("CompareVersions(%q, %q) = %d, %v ; attendu %d, %v", c.a, c.b, got, ok, c.want, c.ok)
		}
	}
}

// Revue A6 : la mise à jour automatique refuse une cible plus ancienne (ou illisible), sans rien
// télécharger ; seule l'action approuvée (Prepare) peut rétrograder.
func TestWantRefusesDowngrade(t *testing.T) {
	var statuses []model.UpdateStatus
	u := New(Options{StateDir: t.TempDir(), Version: "0.16.0", Enabled: true, BaseURL: "http://127.0.0.1:1",
		Log: slog.New(slog.NewTextHandler(io.Discard, nil)), OnStatus: func(s model.UpdateStatus) { statuses = append(statuses, s) }})
	for _, target := range []string{"0.15.2", "0.16.0-essai", "pas-une-version"} {
		statuses = nil
		u.Want(context.Background(), target, func() { t.Fatalf("relance vers %s", target) })
		if len(statuses) != 1 || statuses[0].Code != CodeDowngradeRefused || statuses[0].State != StateIdle {
			t.Fatalf("cible %s : %+v", target, statuses)
		}
		if u.busy.Load() {
			t.Fatalf("cible %s : mise à jour lancée", target)
		}
	}
	if !strings.Contains(u.Status().Error, "illisible") {
		t.Fatalf("message d'une cible illisible : %q", u.Status().Error)
	}
}

// rebuild remplace le binaire et les sommes d'une publication de test, re-signées ; sans
// version.txt dans les sommes si withVersion est faux.
func rebuild(t *testing.T, priv ed25519.PrivateKey, f map[string][]byte, bin []byte, withVersion bool) {
	t.Helper()
	asset, _ := AssetName(runtime.GOOS, runtime.GOARCH)
	sum := func(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }
	f[asset] = bin
	sums := sum(bin) + "  " + asset + "\n"
	if withVersion {
		sums += sum(f["version.txt"]) + "  version.txt\n"
	}
	f["SHA256SUMS"] = []byte(sums)
	f["SHA256SUMS.sig"] = sign(t, priv, []byte(sums))
}

func TestPrepareRequiresVersionTxt(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("le faux binaire est un script shell")
	}
	pub, priv, _ := ed25519.GenerateKey(rand.Reader)
	installFn = func(installPlan) error { t.Fatal("binaire posé sans version.txt signé"); return nil }
	t.Cleanup(func() { installFn = install })
	r := newRelease(t, priv, "0.4.0", func(f map[string][]byte) {
		asset, _ := AssetName(runtime.GOOS, runtime.GOARCH)
		rebuild(t, priv, f, f[asset], false)
	})
	var statuses []model.UpdateStatus
	u := newTestUpdater(t, r.serve(t).URL, pub, &statuses)
	if err := u.Prepare(context.Background(), "0.4.0"); err == nil || !strings.Contains(err.Error(), "version.txt absent") {
		t.Fatalf("erreur attendue « version.txt absent », obtenue %v", err)
	}
}

// Antivirus : un premier lancement retenu au-delà du délai donne l'état failed avec le code
// blocked_by_security_software et le remède ; le code survit à la relance, qui accorde un essai.
func TestPrepareBlockedBySecuritySoftware(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("le faux binaire est un script shell")
	}
	pub, priv, _ := ed25519.GenerateKey(rand.Reader)
	installFn = func(installPlan) error { t.Fatal("binaire posé malgré le blocage"); return nil }
	old := checkTimeout
	checkTimeout = 300 * time.Millisecond
	t.Cleanup(func() { installFn = install; checkTimeout = old })
	r := newRelease(t, priv, "0.4.0", func(f map[string][]byte) {
		rebuild(t, priv, f, []byte("#!/bin/sh\nexec sleep 5\n"), true)
	})
	var statuses []model.UpdateStatus
	u := newTestUpdater(t, r.serve(t).URL, pub, &statuses)
	start := time.Now()
	err := u.Prepare(context.Background(), "0.4.0")
	if err == nil || codeOf(err) != CodeBlockedBySecurity || !strings.Contains(err.Error(), "logiciel de sécurité") {
		t.Fatalf("blocage non reconnu : %v", err)
	}
	if time.Since(start) > 4*time.Second {
		t.Fatalf("processus retenu non arrêté au délai (%s)", time.Since(start))
	}
	last := statuses[len(statuses)-1]
	if last.State != StateFailed || last.Code != CodeBlockedBySecurity {
		t.Fatalf("état publié : %+v", last)
	}
	// Relance : code relu, et un nouvel essai permis tout de suite même après trois échecs.
	u.mu.Lock()
	u.st.Attempts = maxAttempts
	u.save()
	u.mu.Unlock()
	u2 := New(Options{StateDir: u.o.StateDir, Version: "0.3.9", Log: slog.New(slog.NewTextHandler(io.Discard, nil))})
	u2.Startup()
	if s := u2.Status(); s.State != StateFailed || s.Code != CodeBlockedBySecurity {
		t.Fatalf("code perdu à la relance : %+v", s)
	}
	if u2.st.LastAttempt != 0 || u2.st.Attempts != maxAttempts-1 {
		t.Fatalf("nouvel essai non accordé : %+v", u2.st)
	}
}

func TestBlockedClassification(t *testing.T) {
	u := New(Options{StateDir: t.TempDir(), Version: "0.3.9", Log: slog.New(slog.NewTextHandler(io.Discard, nil))})
	present := filepath.Join(t.TempDir(), "bin")
	if err := os.WriteFile(present, []byte("x"), 0o700); err != nil {
		t.Fatal(err)
	}
	live := context.Background()
	gone, cancel := context.WithCancel(context.Background())
	cancel()
	denied := &fs.PathError{Op: "fork/exec", Path: present, Err: syscall.EACCES}
	for name, c := range map[string]struct {
		ctx  context.Context
		path string
		err  error
		want bool
	}{
		"accès refusé":  {live, present, denied, true},
		"délai dépassé": {gone, present, errors.New("signal: killed"), true},
		"quarantaine":   {live, filepath.Join(t.TempDir(), "absent"), errors.New("exit status 1"), true},
		"autre échec":   {live, present, errors.New("exit status 2"), false},
	} {
		b := u.blocked(c.ctx, c.path, c.err)
		if (b != nil) != c.want || (b != nil && codeOf(b) != CodeBlockedBySecurity) {
			t.Errorf("%s : %v", name, b)
		}
	}
}
