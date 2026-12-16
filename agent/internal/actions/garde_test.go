package actions

import (
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"encoding/base64"
	"encoding/json"
	"io"
	"log/slog"
	"runtime"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/state"
)

func TestGuard(t *testing.T) {
	if runtime.GOOS != "linux" {
		t.Skip("systemd")
	}
	units := map[string]map[string]string{
		"diag.service":    {"LoadState": "loaded", "ActiveState": "failed", "Transient": "yes", "Type": "simple", "Result": "timeout"},
		"controle.service": {"LoadState": "loaded", "ActiveState": "failed", "Transient": "yes", "Type": "simple", "Result": "exit-code"},
		"vieux.timer":     {"LoadState": "loaded", "ActiveState": "failed", "Triggers": "parti.service"},
		"parti.service":   {"LoadState": "masked", "ActiveState": "inactive"},
		"masque.timer":    {"LoadState": "masked", "ActiveState": "failed", "UnitFileState": "masked"},
		"graphe.service":  {"LoadState": "loaded", "ActiveState": "failed", "Type": "oneshot", "TriggeredBy": "graphe.timer"},
		"graphe.timer":    {"LoadState": "loaded", "ActiveState": "failed", "Triggers": "graphe.service"},
		"web.service":     {"LoadState": "loaded", "ActiveState": "failed", "Type": "simple", "UnitFileState": "enabled"},
		"sain.service":    {"LoadState": "loaded", "ActiveState": "active", "Type": "simple"},
		"socle.service":   {"LoadState": "loaded", "ActiveState": "failed", "Type": "oneshot"},
		"a-lancer.socket": {"LoadState": "loaded", "ActiveState": "failed"},
	}
	old := unitFacts
	defer func() { unitFacts = old }()
	unitFacts = func(_ context.Context, u string) (map[string]string, error) { return units[u], nil }
	cases := []struct {
		kind, unit string
		grant      int64
		why        string // "" : admis
	}{
		{"reset_failed", "diag.service", 0, ""},
		{"reset_failed", "diag.service", 4, ""},
		{"reset_failed", "controle.service", 4, "lire par un humain"},
		{"reset_failed", "controle.service", 0, ""},
		{"reset_failed", "a-lancer.socket", 0, "seuls un service"},
		{"reset_failed", "vieux.timer", 4, ""},
		{"reset_failed", "masque.timer", 4, ""},
		{"reset_failed", "graphe.service", 4, "reste visible"},
		{"reset_failed", "graphe.service", 0, "reste visible"},
		{"reset_failed", "graphe.timer", 4, "déclenche encore"},
		{"reset_failed", "web.service", 4, "reste visible"},
		{"reset_failed", "sain.service", 4, "pas en échec"},
		{"restart_service", "web.service", 4, ""},
		{"restart_service", "graphe.service", 4, "hors de son heure"},
		{"restart_service", "graphe.service", 0, ""}, // approuvé par un humain : comme avant
		{"restart_service", "socle.service", 4, "tâche ponctuelle"},
		{"restart_service", "sain.service", 4, "pas en échec"},
		{"restart_service", "a-lancer.socket", 4, "seul un service"},
		{"start_service", "web.service", 4, "interdit"},
		{"stop_service", "web.service", 4, "interdit"},
	}
	for _, c := range cases {
		why := guard(context.Background(), Action{Kind: c.kind, Grant: c.grant}, c.unit)
		if (c.why == "") != (why == "") || !strings.Contains(why, c.why) {
			t.Errorf("%s %s (accord %d) : motif %q, attendu %q", c.kind, c.unit, c.grant, why, c.why)
		}
	}
}

// L'accord permanent ne se lit que dans le contenu signé : posé à côté, il est ignoré ; ôté à côté, il reste.
func TestGrantComesFromTheSignedContent(t *testing.T) {
	pub, priv, _ := ed25519.GenerateKey(rand.Reader)
	e := New(testCfg(), &state.Store{Dir: t.TempDir()}, slog.New(slog.NewTextHandler(io.Discard, nil)), Deps{AgentID: testAgentID})
	exp := time.Now().Add(time.Minute).UnixMilli()
	payload, _ := json.Marshal(map[string]any{"v": 2, "id": 9, "agent_id": testAgentID, "kind": "restart_service",
		"params": map[string]any{"unit": "web"}, "expires_at": exp, "key_id": KeyID(pub), "grant_id": 12})
	a := Action{ID: 9, Kind: "restart_service", ExpiresAt: exp, Signed: string(payload),
		Signature: base64.StdEncoding.EncodeToString(ed25519.Sign(priv, payload))}
	plain := signed(t, priv, 10, testAgentID, "restart_service", map[string]any{"unit": "web"})
	plain.Grant = 99
	e.Submit([]Action{a, plain}, 0, announce(pub))
	got := take(e)
	if len(got) != 2 || got[0].refuse != "" || got[0].Grant != 12 || got[1].Grant != 0 {
		t.Fatalf("accord mal lu : %+v", got)
	}
}
