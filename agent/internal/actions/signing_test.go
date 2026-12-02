package actions

import (
	"bytes"
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"encoding/base64"
	"encoding/json"
	"io"
	"log/slog"
	"os"
	"runtime"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/state"
)

const testAgentID = "6f1c2b8e-0000-4000-8000-000000000001"

func announce(pub ed25519.PublicKey) *SigningKey {
	return &SigningKey{KeyID: KeyID(pub), PublicKey: base64.StdEncoding.EncodeToString(pub), Algorithm: "ed25519"}
}

// signed fabrique une action telle que le serveur la livre : champs d'avant, plus les octets signés.
func signed(t *testing.T, priv ed25519.PrivateKey, id int64, agentID, kind string, params map[string]any) Action {
	t.Helper()
	pub := priv.Public().(ed25519.PublicKey)
	exp := time.Now().Add(10 * time.Minute).UnixMilli()
	payload, _ := json.Marshal(map[string]any{"v": 1, "id": id, "org_id": 1, "agent_id": agentID, "kind": kind,
		"params": params, "expires_at": exp, "approved_by": 1, "key_id": KeyID(pub)})
	return Action{ID: id, Kind: kind, Params: params, ExpiresAt: exp, Signed: string(payload),
		Signature: base64.StdEncoding.EncodeToString(ed25519.Sign(priv, payload)), KeyID: KeyID(pub)}
}

// take rend les actions rangées par Submit (motif de refus compris).
func take(e *Executor) []Action {
	var out []Action
	for {
		select {
		case a := <-e.queue:
			out = append(out, a)
		default:
			return out
		}
	}
}

func TestSignedActions(t *testing.T) {
	var logs bytes.Buffer
	logger := slog.New(slog.NewTextHandler(&logs, nil))
	pub, priv, _ := ed25519.GenerateKey(rand.Reader)
	pub2, priv2, _ := ed25519.GenerateKey(rand.Reader)
	store := &state.Store{Dir: t.TempDir()}
	cfg := testCfg()
	e := New(cfg, store, logger, Deps{AgentID: testAgentID})
	nginx := map[string]any{"unit": "nginx"}

	// Serveur 0.15.x : aucune clé annoncée, rien d'épinglé : action non signée acceptée, dite une fois.
	e.Submit([]Action{{ID: 1, Kind: "restart_service", Params: nginx, ExpiresAt: time.Now().Add(time.Hour).UnixMilli()},
		{ID: 2, Kind: "restart_service", Params: nginx, ExpiresAt: time.Now().Add(time.Hour).UnixMilli()}}, 0, nil)
	if got := take(e); len(got) != 2 || got[0].refuse != "" || got[1].refuse != "" {
		t.Fatalf("serveur ancien : %+v", got)
	}
	if n := strings.Count(logs.String(), "actions non signées acceptées"); n != 1 {
		t.Fatalf("avertissement écrit %d fois", n)
	}

	// Première clé annoncée : épinglée et gardée (0600) ; action signée exécutée sur son contenu signé.
	ok := signed(t, priv, 3, testAgentID, "restart_service", nginx)
	ok.Kind, ok.Params = "stop_service", map[string]any{"unit": "sshd"} // champs voisins altérés
	e.Submit([]Action{ok}, 0, announce(pub))
	got := take(e)
	if len(got) != 1 || got[0].refuse != "" || got[0].Kind != "restart_service" || got[0].Params["unit"] != "nginx" {
		t.Fatalf("action signée : %+v", got)
	}
	if e.PinnedKeyID() != KeyID(pub) || e.Capabilities().SigningKeyID != KeyID(pub) {
		t.Fatalf("clé non épinglée : %q", e.PinnedKeyID())
	}
	fi, err := os.Stat(store.Path(pinnedKeyFile))
	if err != nil {
		t.Fatal(err)
	}
	if runtime.GOOS == "linux" && fi.Mode().Perm() != 0o600 {
		t.Fatalf("droits de la clé épinglée : %o", fi.Mode().Perm())
	}

	// Clé épinglée : non signée, signature fausse, autre agent, autre clé annoncée = refus explicite.
	bad := signed(t, priv, 5, testAgentID, "restart_service", nginx)
	bad.Signed = strings.Replace(bad.Signed, "nginx", "sshd!", 1)
	cases := []struct {
		a         Action
		announced *SigningKey
		want      string
	}{
		{Action{ID: 4, Kind: "restart_service", Params: nginx, ExpiresAt: time.Now().Add(time.Hour).UnixMilli()}, announce(pub), "non signée"},
		{bad, announce(pub), "signature de l'action fausse"},
		{signed(t, priv, 6, "6f1c2b8e-0000-4000-8000-0000000000ff", "restart_service", nginx), announce(pub), "pour l'agent"},
		{signed(t, priv2, 7, testAgentID, "restart_service", nginx), announce(pub2), "différente de la clé épinglée"},
		{signed(t, priv2, 8, testAgentID, "restart_service", nginx), nil, "signature de l'action fausse"},
		{signed(t, priv, 9, testAgentID, "restart_service", nginx), nil, ""}, // nœud qui n'annonce plus : signature seule
	}
	for _, c := range cases {
		e.Submit([]Action{c.a}, 0, c.announced)
		got := take(e)
		if len(got) != 1 || (c.want == "") != (got[0].refuse == "") || !strings.Contains(got[0].refuse, c.want) {
			t.Errorf("action %d : %+v (attendu %q)", c.a.ID, got, c.want)
		}
	}

	// Le refus part en compte rendu refused_by_agent, avec le motif, et au journal en ERROR.
	rep := &reports{list: map[int64][]Result{}}
	e.d.Report = rep.add
	e.handle(context.Background(), Action{ID: 10, refuse: "action non signée alors que la clé x est épinglée : refusée"})
	if r, _ := rep.last(10); r.Status != StatusRefused || !strings.Contains(r.Output, "non signée") {
		t.Fatalf("compte rendu : %+v", r)
	}
	if !strings.Contains(logs.String(), "level=ERROR") {
		t.Fatal("refus non écrit en ERROR")
	}

	// Relance : la clé épinglée est relue ; une clé posée dans la conf l'emporte.
	e2 := New(cfg, store, logger, Deps{AgentID: testAgentID})
	if e2.PinnedKeyID() != KeyID(pub) {
		t.Fatalf("clé épinglée perdue à la relance : %q", e2.PinnedKeyID())
	}
	withConf := cfg
	withConf.SigningKey = base64.StdEncoding.EncodeToString(pub2)
	e3 := New(withConf, store, logger, Deps{AgentID: testAgentID})
	if e3.PinnedKeyID() != KeyID(pub2) {
		t.Fatalf("clé de la conf ignorée : %q", e3.PinnedKeyID())
	}
	e3.Submit([]Action{signed(t, priv, 11, testAgentID, "restart_service", nginx)}, 0, nil)
	if got := take(e3); len(got) != 1 || !strings.Contains(got[0].refuse, "fausse") {
		t.Fatalf("clé de la conf non appliquée : %+v", got)
	}

	// Actions coupées : rien n'est épinglé.
	off := testCfg()
	off.Enabled = false
	e4 := New(off, &state.Store{Dir: t.TempDir()}, slog.New(slog.NewTextHandler(io.Discard, nil)), Deps{AgentID: testAgentID})
	e4.Submit(nil, 0, announce(pub))
	if e4.PinnedKeyID() != "" {
		t.Fatal("clé épinglée alors que les actions sont coupées")
	}
}
