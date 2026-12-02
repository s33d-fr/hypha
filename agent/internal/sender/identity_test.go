package sender

import (
	"context"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"sync"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

// Revue A4 : le secret propre part sur toutes les requêtes (envois en file et requêtes directes) dès
// qu'il est posé ; la demande de secret part avec le canal de contrôle.
func TestAgentSecretHeaders(t *testing.T) {
	var mu sync.Mutex
	seen := map[string][2]string{}
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		seen[r.Method+" "+r.URL.Path] = [2]string{r.Header.Get(HeaderAgentSecret), r.Header.Get(HeaderAgentFeatures)}
		mu.Unlock()
		w.WriteHeader(http.StatusAccepted)
		w.Write([]byte(`{"status":"ok"}`))
	}))
	defer srv.Close()
	s, err := New(Options{URL: srv.URL, APIKey: "hph_k", Agent: model.AgentInfo{ID: "agent-1", Version: "0.4.0"},
		BufferDir: t.TempDir(), BufferMaxBytes: 1 << 20, Logger: slog.New(slog.NewTextHandler(io.Discard, nil))})
	if err != nil {
		t.Fatal(err)
	}
	// Sans secret : aucun en-tête de secret, mais la demande (agent-secret) part au contrôle.
	if _, _, err := s.Do(context.Background(), http.MethodGet, RouteControl, nil); err != nil {
		t.Fatal(err)
	}
	if got := seen["GET "+RouteControl]; got[0] != "" || got[1] != Features {
		t.Fatalf("contrôle sans secret : %q", got)
	}
	s.SetAgentSecret("s3cr3t")
	if _, _, err := s.Do(context.Background(), http.MethodGet, RouteControl, nil); err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, false)
	s.Post(RouteHost, map[string]any{"host": map[string]any{}}, nil)
	s.Close()
	deadline := time.Now().Add(5 * time.Second)
	for {
		mu.Lock()
		host, ctl := seen["POST "+RouteHost], seen["GET "+RouteControl]
		mu.Unlock()
		if host[0] == "s3cr3t" && ctl[0] == "s3cr3t" {
			break
		}
		if time.Now().After(deadline) {
			t.Fatalf("secret absent : hôte %q, contrôle %q", host, ctl)
		}
		time.Sleep(20 * time.Millisecond)
	}
}
