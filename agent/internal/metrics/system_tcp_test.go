package metrics

import (
	"math"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

func sansTags(kv ...string) map[string]string { return map[string]string{} }

// cycleTCP joue un cycle et rend les séries obtenues, par nom.
func cycleTCP(s *System, out, re uint64, dt float64) map[string]float64 {
	b := model.NewSeriesBuilder(model.Ms(time.Unix(1000, 0)), sansTags)
	s.tcpRates(b, tcpCounters{outSegs: out, retransSegs: re}, dt)
	got := map[string]float64{}
	for _, x := range b.Series() {
		got[x.Metric] = x.Points[0].Value
	}
	return got
}

func TestTCPRates(t *testing.T) {
	s := New(nil, nil)
	if got := cycleTCP(s, 1000, 10, 15); len(got) != 0 {
		t.Fatalf("premier relevé : %v, rien attendu", got)
	}
	// 1 500 segments sur la fenêtre : sous le plancher, débits seuls.
	got := cycleTCP(s, 2500, 40, 15)
	if got["system.net.tcp.out_segs"] != 100 || got["system.net.tcp.retrans_segs"] != 2 || len(got) != 2 {
		t.Fatalf("sous le plancher : %v", got)
	}
	// 3 000 segments, 60 retransmis sur la fenêtre : 2 %.
	got = cycleTCP(s, 4000, 70, 15)
	if _, ok := got["system.net.tcp.retrans_pct"]; hasTCPDataRetrans != ok {
		t.Fatalf("part rendue = %v, attendu %v : %v", ok, hasTCPDataRetrans, got)
	}
	if hasTCPDataRetrans && got["system.net.tcp.retrans_pct"] != 2 {
		t.Fatalf("part sur la fenêtre : %v, 2 attendu", got["system.net.tcp.retrans_pct"])
	}
	// Compteur reparti de zéro : rien, et la fenêtre repart.
	if got = cycleTCP(s, 5, 0, 15); len(got) != 0 {
		t.Fatalf("compteur reparti de zéro : %v, rien attendu", got)
	}
	if len(s.tcpWin) != 0 {
		t.Fatalf("fenêtre gardée après remise à zéro : %d cycles", len(s.tcpWin))
	}
}

// Une rafale de retransmissions sur un cycle maigre se dilue dans la fenêtre, puis en sort.
func TestTCPRatesFenetre(t *testing.T) {
	if !hasTCPDataRetrans {
		t.Skip("part retransmise non rendue sur ce système")
	}
	s := New(nil, nil)
	var out, re uint64 = 0, 0
	cycleTCP(s, out, re, 15)
	for i := 0; i < 19; i++ { // 19 cycles propres de 600 segments
		out += 600
		cycleTCP(s, out, re, 15)
	}
	out, re = out+210, re+7 // cycle maigre : 3,3 % à lui seul
	got := cycleTCP(s, out, re, 15)
	want := 7.0 / (19*600 + 210) * 100 // fenêtre de 300 s : les 20 cycles
	if math.Abs(got["system.net.tcp.retrans_pct"]-want) > 1e-9 {
		t.Fatalf("rafale diluée : %v, %v attendu", got["system.net.tcp.retrans_pct"], want)
	}
	for i := 0; i < 20; i++ {
		out += 600
		got = cycleTCP(s, out, re, 15)
	}
	if got["system.net.tcp.retrans_pct"] != 0 {
		t.Fatalf("rafale sortie de la fenêtre : %v, 0 attendu", got["system.net.tcp.retrans_pct"])
	}
	if n := len(s.tcpWin); n != 20 {
		t.Fatalf("fenêtre de 300 s : %d cycles, 20 attendus", n)
	}
}
