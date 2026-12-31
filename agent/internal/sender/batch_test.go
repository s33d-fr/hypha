package sender

import (
	"compress/gzip"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"slices"
	"sync"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

// faux serveur : garde l'ordre des requêtes et rend un verdict par partie.
type fakeIntake struct {
	mu      sync.Mutex
	calls   []string            // routes appelées, dans l'ordre
	got     []string            // « route/n » de chaque corps accepté, dans l'ordre
	batch   func([]string) int  // statut de l'enveloppe, 0 = 202
	verdict func(id string) int // statut d'un corps, 0 = 202
	short   bool                // réponse 202 sans verdicts
}

func (f *fakeIntake) one(route string, body map[string]any) int {
	id := fmt.Sprintf("%s/%v", route[len("/api/v1/intake/"):], body["n"])
	if f.verdict != nil {
		if st := f.verdict(id); st != 0 {
			return st
		}
	}
	f.got = append(f.got, id)
	return http.StatusAccepted
}

func (f *fakeIntake) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	zr, err := gzip.NewReader(r.Body)
	if err != nil {
		w.WriteHeader(http.StatusBadRequest)
		return
	}
	f.mu.Lock()
	defer f.mu.Unlock()
	f.calls = append(f.calls, r.URL.Path)
	if r.URL.Path != RouteBatch {
		var b map[string]any
		json.NewDecoder(zr).Decode(&b)
		w.WriteHeader(f.one(r.URL.Path, b))
		fmt.Fprint(w, `{"status":"ok","accepted":1,"dropped":0}`)
		return
	}
	var b struct {
		Parts []struct {
			Route string         `json:"route"`
			Body  map[string]any `json:"body"`
		} `json:"parts"`
	}
	if err := json.NewDecoder(zr).Decode(&b); err != nil {
		w.WriteHeader(http.StatusBadRequest)
		return
	}
	var routes []string
	for _, p := range b.Parts {
		routes = append(routes, p.Route)
	}
	if f.batch != nil {
		if st := f.batch(routes); st != 0 {
			w.WriteHeader(st)
			fmt.Fprint(w, `{"error":"refus","detail":"essai"}`)
			return
		}
	}
	w.WriteHeader(http.StatusAccepted)
	if f.short {
		fmt.Fprint(w, `<html>`)
		return
	}
	var out []map[string]any
	for _, p := range b.Parts {
		out = append(out, map[string]any{"status": f.one(p.Route, p.Body), "accepted": 1, "dropped": 0})
	}
	json.NewEncoder(w).Encode(map[string]any{"status": "ok", "parts": out})
}

func (f *fakeIntake) seen() (calls, got []string) {
	f.mu.Lock()
	defer f.mu.Unlock()
	return slices.Clone(f.calls), slices.Clone(f.got)
}

func batchSender(t *testing.T, h http.Handler) *Sender {
	t.Helper()
	srv := httptest.NewServer(h)
	t.Cleanup(srv.Close)
	s, err := New(Options{URL: srv.URL, APIKey: "hph_x", Agent: model.AgentInfo{ID: "id-1", Version: "t"},
		BufferDir: t.TempDir(), BufferMaxBytes: 32 << 20, Logger: slog.New(slog.NewTextHandler(io.Discard, nil))})
	if err != nil {
		t.Fatal(err)
	}
	return s
}

// post confie trois corps et rend un compteur des corps mis en sécurité.
func post(s *Sender, order *[]int, mu *sync.Mutex) {
	for i, route := range []string{RouteMetrics, RouteLogs, RouteChecks} {
		s.Post(route, map[string]any{"n": i}, func() {
			mu.Lock()
			*order = append(*order, i)
			mu.Unlock()
		})
	}
}

func wait(t *testing.T, d time.Duration, what string, ok func() bool) {
	t.Helper()
	for end := time.Now().Add(d); time.Now().Before(end); time.Sleep(20 * time.Millisecond) {
		if ok() {
			return
		}
	}
	t.Fatalf("délai dépassé : %s", what)
}

func TestBatchOneRequestPerBeat(t *testing.T) {
	f := &fakeIntake{}
	s := batchSender(t, f)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, true)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	time.Sleep(300 * time.Millisecond)
	if calls, _ := f.seen(); len(calls) != 0 {
		t.Fatalf("envoi avant la fin de l'intervalle : %v", calls)
	}
	start := time.Now()
	s.Beat()
	wait(t, 5*time.Second, "lot", func() bool { _, got := f.seen(); return len(got) == 3 })
	if d := time.Since(start); d < batchBeat-100*time.Millisecond {
		t.Errorf("lot parti après %v, attendu %v", d, batchBeat)
	}
	calls, got := f.seen()
	if !slices.Equal(calls, []string{RouteBatch}) || !slices.Equal(got, []string{"metrics/0", "logs/1", "checks/2"}) {
		t.Fatalf("requêtes %v, corps %v", calls, got)
	}
	wait(t, time.Second, "positions", func() bool { mu.Lock(); defer mu.Unlock(); return slices.Equal(order, []int{0, 1, 2}) })
	if st := s.TakeStats(); st.SentBytes == 0 || st.Dropped != 0 || st.BufferedCount != 0 {
		t.Errorf("compteurs : %+v", st)
	}
}

func TestBatchUrgentLeavesAtOnce(t *testing.T) {
	f := &fakeIntake{}
	s := batchSender(t, f)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, false)
	s.Post(RouteMetrics, map[string]any{"n": 0}, nil)
	s.PostNow(RouteChecks, map[string]any{"n": 1})
	wait(t, time.Second, "envoi immédiat", func() bool { _, got := f.seen(); return len(got) == 2 })
}

func TestBatchClosesWithEverythingSent(t *testing.T) {
	f := &fakeIntake{}
	s := batchSender(t, f)
	s.Start(context.Background(), false)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.Close()
	if calls, got := f.seen(); len(calls) != 1 || len(got) != 3 || len(order) != 3 {
		t.Fatalf("arrêt : %v %v %v", calls, got, order)
	}
}

// Un refus de l'enveloppe ne perd aucun corps, quel que soit le statut.
func TestBatchRefusedFallsBackToSingleRoutes(t *testing.T) {
	for _, st := range []int{400, 403, 404, 405, 413, 302} {
		f := &fakeIntake{batch: func([]string) int { return st }}
		s := batchSender(t, f)
		s.Start(context.Background(), false)
		var order []int
		var mu sync.Mutex
		post(s, &order, &mu)
		s.Beat()
		wait(t, 5*time.Second, "repli", func() bool { _, got := f.seen(); return len(got) == 3 })
		if s.batching() {
			t.Errorf("%d : l'envoi groupé devrait être coupé", st)
		}
		// Lot coupé : le corps suivant part aussitôt, sans nouvel essai groupé.
		s.Post(RouteEvents, map[string]any{"n": 3}, nil)
		wait(t, time.Second, "envoi simple", func() bool { _, got := f.seen(); return len(got) == 4 })
		s.Close()
		calls, _ := f.seen()
		if !slices.Equal(calls, []string{RouteBatch, RouteMetrics, RouteLogs, RouteChecks, RouteEvents}) {
			t.Errorf("%d : requêtes %v", st, calls)
		}
		if d := s.TakeStats(); d.Dropped != 0 || d.BufferedCount != 0 || len(order) != 3 {
			t.Errorf("%d : %+v, positions %v", st, d, order)
		}
	}
}

func TestBatchUnreadableAnswerFallsBack(t *testing.T) {
	f := &fakeIntake{short: true}
	s := batchSender(t, f)
	s.Start(context.Background(), false)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.Close()
	if _, got := f.seen(); len(got) != 3 {
		t.Fatalf("corps reçus : %v", got)
	}
}

func TestBatchUnknownKeyDropsWithoutRepeating(t *testing.T) {
	f := &fakeIntake{batch: func([]string) int { return 401 }}
	s := batchSender(t, f)
	s.Start(context.Background(), false)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.Close()
	if calls, _ := f.seen(); len(calls) != 1 || len(order) != 3 || s.TakeStats().Dropped != 3 {
		t.Fatalf("requêtes %v, positions %v", calls, order)
	}
}

// Serveur en panne : tout va sur disque, puis repart, sans perte ni doublon.
func TestBatchServerDownThenBack(t *testing.T) {
	down := true
	f := &fakeIntake{}
	f.batch = func([]string) int {
		if down {
			return 503
		}
		return 0
	}
	f.verdict = func(string) int {
		if down {
			return 503
		}
		return 0
	}
	s := batchSender(t, f)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, true)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.Beat()
	wait(t, 5*time.Second, "tampon", func() bool { n, _ := s.buf.Stats(); return n == 3 })
	f.mu.Lock()
	down = false
	f.mu.Unlock()
	wait(t, 15*time.Second, "reprise", func() bool { n, _ := s.buf.Stats(); return n == 0 })
	if _, got := f.seen(); !slices.Equal(got, []string{"metrics/0", "logs/1", "checks/2"}) {
		t.Fatalf("corps : %v", got)
	}
}

// Verdicts mêlés : accepté, à renvoyer, refusé, et route que le serveur ne prend pas en lot.
func TestBatchMixedVerdicts(t *testing.T) {
	first := true
	f := &fakeIntake{}
	f.verdict = func(id string) int {
		switch id {
		case "logs/1":
			if first {
				first = false
				return 503
			}
		case "checks/2":
			return 400
		case "events/3":
			if len(f.calls) == 1 {
				return 404
			}
		}
		return 0
	}
	s := batchSender(t, f)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, true)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.PostNow(RouteEvents, map[string]any{"n": 3})
	wait(t, 5*time.Second, "reprise", func() bool { _, got := f.seen(); return len(got) == 3 })
	_, got := f.seen()
	slices.Sort(got)
	if !slices.Equal(got, []string{"events/3", "logs/1", "metrics/0"}) {
		t.Fatalf("corps : %v", got)
	}
	mu.Lock()
	n := len(order)
	mu.Unlock()
	if st := s.TakeStats(); st.Dropped != 1 || n != 3 {
		t.Fatalf("%+v, positions %d", st, n)
	}
}

// Un type de donnée au plafond (429) attend sur disque sans retenir les autres envois.
func TestQuotaDoesNotHoldOtherPayloads(t *testing.T) {
	f := &fakeIntake{verdict: func(id string) int {
		if id == "logs/1" {
			return 429
		}
		return 0
	}}
	s := batchSender(t, f)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s.Start(ctx, true)
	var order []int
	var mu sync.Mutex
	post(s, &order, &mu)
	s.Beat()
	wait(t, 5*time.Second, "premier lot", func() bool { _, got := f.seen(); return len(got) == 2 })
	wait(t, 5*time.Second, "refus du tampon", func() bool { calls, _ := f.seen(); return len(calls) >= 2 })
	if s.inBackoff() {
		t.Fatal("le plafond d'un type de donnée arrête tous les envois")
	}
	s.PostNow(RouteMetrics, map[string]any{"n": 9})
	wait(t, time.Second, "envoi suivant", func() bool { _, got := f.seen(); return slices.Contains(got, "metrics/9") })
	if n, _ := s.buf.Stats(); n != 1 {
		t.Fatalf("tampon : %d corps", n)
	}
}

// Gros corps et compte rendu d'action partent seuls ; les lots restent sous la borne du serveur.
func TestBatchLimits(t *testing.T) {
	f := &fakeIntake{}
	s := batchSender(t, f)
	pad := func(n int) string {
		b := make([]byte, n)
		for i := range b {
			b[i] = 'a'
		}
		return string(b)
	}
	s.Post(RouteLogs, map[string]any{"n": 0, "pad": pad(batchMaxPart)}, nil)
	for i := 1; i <= 7; i++ {
		s.Post(RouteLogs, map[string]any{"n": i, "pad": pad(900 << 10)}, nil)
	}
	s.Start(context.Background(), false)
	s.Close()
	calls, got := f.seen()
	if len(got) != 8 || calls[0] != RouteLogs || len(calls) != 4 {
		t.Fatalf("requêtes %v, corps %v", calls, got)
	}
	if !slices.IsSorted(got) {
		t.Errorf("ordre perdu : %v", got)
	}
	if batchable(RouteActionResult(4)) || !batchable(RouteDBM) {
		t.Error("routes d'un lot")
	}
}
