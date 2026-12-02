package agent

import (
	"io"
	"log/slog"
	"testing"

	"s33d.fr/hypha/agent/internal/model"
	"s33d.fr/hypha/agent/internal/sender"
	"s33d.fr/hypha/agent/internal/state"
)

// Revue A4 : le secret reçu n'est présenté qu'une fois gardé dans le dossier d'état, et il est relu
// à la relance ; en lecture seule (--dry-run), il n'est ni gardé ni présenté.
func TestAdoptAgentSecret(t *testing.T) {
	log := slog.New(slog.NewTextHandler(io.Discard, nil))
	newAgent := func(ro bool) *Agent {
		s, err := sender.New(sender.Options{DryRun: true, Out: io.Discard, Agent: model.AgentInfo{ID: "a"}, Logger: log})
		if err != nil {
			t.Fatal(err)
		}
		return &Agent{store: &state.Store{Dir: t.TempDir(), ReadOnly: ro}, sender: s, log: log}
	}
	a := newAgent(false)
	a.adoptAgentSecret("  s3cr3t-propre  ")
	if a.sender.AgentSecret() != "s3cr3t-propre" {
		t.Fatalf("secret non présenté : %q", a.sender.AgentSecret())
	}
	b := newAgent(false)
	b.store.Dir = a.store.Dir
	b.loadAgentSecret()
	if b.sender.AgentSecret() != "s3cr3t-propre" {
		t.Fatalf("secret non relu à la relance : %q", b.sender.AgentSecret())
	}
	for _, bad := range []string{"", "a b", "a\nb"} {
		c := newAgent(false)
		c.adoptAgentSecret(bad)
		if c.sender.AgentSecret() != "" {
			t.Fatalf("secret %q adopté", bad)
		}
	}
	ro := newAgent(true)
	ro.adoptAgentSecret("s3cr3t")
	if ro.sender.AgentSecret() != "" {
		t.Fatal("secret présenté sans avoir été gardé (--dry-run)")
	}
}
