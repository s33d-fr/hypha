//go:build linux

package checks

import (
	"errors"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

func TestSystemStatus(t *testing.T) {
	muet := errors.New("systemctl is-system-running : « offline » (exit status 1)")
	cas := []struct {
		nom    string
		state  string
		err    error
		bad    time.Duration
		emit   bool
		status int
	}{
		{"running", "running", nil, 0, true, model.CheckOK},
		{"degraded : les unités en échec ont leur propre contrôle", "degraded", nil, 0, true, model.CheckOK},
		{"muet dans le délai de grâce : rien", "", muet, 30 * time.Second, false, 0},
		{"muet au-delà de 2 min : CRIT", "", muet, 3 * time.Minute, true, model.CheckCrit},
		{"démarrage normal", "starting", nil, 5 * time.Minute, true, model.CheckOK},
		{"démarrage bloqué", "starting", nil, 16 * time.Minute, true, model.CheckWarn},
		{"arrêt bref", "stopping", nil, 30 * time.Second, true, model.CheckOK},
		{"maintenance qui dure", "maintenance", nil, 5 * time.Minute, true, model.CheckWarn},
	}
	for _, c := range cas {
		emit, st, _ := systemStatus(c.state, c.err, c.bad)
		if emit != c.emit || (emit && st != c.status) {
			t.Errorf("%s : emit=%v statut=%d, attendu emit=%v statut=%d", c.nom, emit, st, c.emit, c.status)
		}
	}
}

// PID 1 figé : systemctl refusé à chaque cycle. Rien pendant 2 min,
// puis CRIT à chaque cycle, et retour à OK dès que systemd répond.
func TestSystemCheckDuree(t *testing.T) {
	w := &systemdWatcher{}
	tags := func(kv ...string) map[string]string { return map[string]string{} }
	muet := errors.New("systemctl is-system-running : pas de réponse en 10 s")
	t0 := time.Unix(1_800_000_000, 0)
	if _, ok := w.systemCheck("", muet, t0, tags); ok {
		t.Fatal("premier cycle muet : aucun contrôle attendu")
	}
	if _, ok := w.systemCheck("", muet, t0.Add(90*time.Second), tags); ok {
		t.Fatal("90 s muet : aucun contrôle attendu")
	}
	c, ok := w.systemCheck("", muet, t0.Add(150*time.Second), tags)
	if !ok || c.Status != model.CheckCrit || c.Name != "systemd.system" {
		t.Fatalf("150 s muet : CRIT attendu, reçu ok=%v %+v", ok, c)
	}
	c, ok = w.systemCheck("running", nil, t0.Add(180*time.Second), tags)
	if !ok || c.Status != model.CheckOK {
		t.Fatalf("retour : OK attendu, reçu ok=%v %+v", ok, c)
	}
	if _, ok := w.systemCheck("", muet, t0.Add(200*time.Second), tags); ok {
		t.Fatal("nouvelle coupure : le délai de grâce repart de zéro")
	}
}

func TestPremiereLigne(t *testing.T) {
	cas := map[string]string{
		"":       "",
		"\n  \n": "",
		"Failed to connect to bus: Connection refused\nsuite": "Failed to connect to bus: Connection refused",
		"\n  offline  \n":        "offline",
		strings.Repeat("é", 250): strings.Repeat("é", 200) + "…",
	}
	for entree, attendu := range cas {
		if got := premiereLigne([]byte(entree)); got != attendu {
			t.Errorf("premiereLigne(%q) = %q, attendu %q", entree, got, attendu)
		}
	}
}
