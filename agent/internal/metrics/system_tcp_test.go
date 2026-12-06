package metrics

import (
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

func sansTags(kv ...string) map[string]string { return map[string]string{} }

func TestTCPRates(t *testing.T) {
	s := New(nil, nil)
	now := time.Unix(1000, 0)
	b := model.NewSeriesBuilder(model.Ms(now), sansTags)
	s.tcpRates(b, tcpCounters{outSegs: 1000, retransSegs: 10}, 15)
	if n := len(b.Series()); n != 0 {
		t.Fatalf("premier relevé : %d séries, aucune attendue", n)
	}
	b = model.NewSeriesBuilder(model.Ms(now), sansTags)
	s.tcpRates(b, tcpCounters{outSegs: 2500, retransSegs: 40}, 15)
	got := map[string]float64{}
	for _, x := range b.Series() {
		got[x.Metric] = x.Points[0].Value
	}
	if got["system.net.tcp.out_segs"] != 100 || got["system.net.tcp.retrans_segs"] != 2 || got["system.net.tcp.retrans_pct"] != 2 {
		t.Fatalf("%v", got)
	}
	b = model.NewSeriesBuilder(model.Ms(now), sansTags)
	s.tcpRates(b, tcpCounters{outSegs: 2600, retransSegs: 50}, 15)
	for _, x := range b.Series() {
		if x.Metric == "system.net.tcp.retrans_pct" {
			t.Fatal("100 segments émis : part retransmise non attendue")
		}
	}
	if n := len(b.Series()); n != 2 {
		t.Fatalf("faible trafic : %d séries, 2 attendues", n)
	}
	b = model.NewSeriesBuilder(model.Ms(now), sansTags)
	s.tcpRates(b, tcpCounters{outSegs: 5, retransSegs: 0}, 15)
	if n := len(b.Series()); n != 0 {
		t.Fatalf("compteur reparti de zéro : %d séries, aucune attendue", n)
	}
}
