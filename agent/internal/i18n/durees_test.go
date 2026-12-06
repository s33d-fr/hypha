package i18n

import (
	"encoding/json"
	"os"
	"testing"
	"time"
)

// Les 550 cas de testdata/durees_cas.json ([durée Go, langue, attendu]) viennent de duree() du serveur.
func TestDureeCasCommunsAvecLeServeur(t *testing.T) {
	b, err := os.ReadFile("testdata/durees_cas.json")
	if err != nil {
		t.Fatal(err)
	}
	var cas [][3]string
	if err := json.Unmarshal(b, &cas); err != nil {
		t.Fatal(err)
	}
	if len(cas) < 500 {
		t.Fatalf("%d cas seulement", len(cas))
	}
	faux := 0
	for _, c := range cas {
		d, err := time.ParseDuration(c[0])
		if err != nil {
			t.Fatalf("%q : %v", c[0], err)
		}
		if got := Duree(d, c[1]); got != c[2] {
			faux++
			if faux <= 10 {
				t.Errorf("Duree(%s, %s) = %q, attendu %q", c[0], c[1], got, c[2])
			}
		}
	}
	if faux > 0 {
		t.Errorf("%d cas faux sur %d", faux, len(cas))
	}
}

func TestDureeValeurDeMessage(t *testing.T) {
	m := F("depuis %s, délai %v, reste %d", 14*time.Minute, 350*time.Millisecond, 3)
	if m.String() != "depuis 14 min, délai 350 ms, reste 3" {
		t.Fatalf("français %q", m.String())
	}
	if w := string(m.Wire()); w != `{"a":["14m0s","350ms","3"],"k":"`+Key("depuis {0}, délai {1}, reste {2}")+`"}` {
		t.Fatalf("forme %s", w)
	}
	if Duree(90*time.Minute, "xx") != "1 h 30 min" {
		t.Fatalf("langue inconnue : %q", Duree(90*time.Minute, "xx"))
	}
}
