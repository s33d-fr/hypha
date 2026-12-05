package i18n

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"strings"
	"testing"
	"time"
)

func TestFRendLeFrancaisEtLaForme(t *testing.T) {
	m := F("%s : %d élément(s) ouvert(s), %.1f %% (%q) depuis %v", "box1", 3, 12.345, "a b", 90*time.Second)
	want := fmt.Sprintf("%s : %d élément(s) ouvert(s), %.1f %% (%q) depuis %v", "box1", 3, 12.345, "a b", 90*time.Second)
	if m.String() != want {
		t.Fatalf("français %q, attendu %q", m.String(), want)
	}
	tpl, ok := Template("%s : %d élément(s) ouvert(s), %.1f %% (%q) depuis %v")
	if !ok || tpl != "{0} : {1} élément(s) ouvert(s), {2} % ({3}) depuis {4}" {
		t.Fatalf("gabarit %q", tpl)
	}
	var w struct {
		K string `json:"k"`
		A []any  `json:"a"`
	}
	if err := json.Unmarshal(m.Wire(), &w); err != nil {
		t.Fatal(err)
	}
	if w.K != Key(tpl) || len(w.K) != 12 || fmt.Sprint(w.A) != `[box1 3 12.3 "a b" 1m30s]` {
		t.Fatalf("forme %s", m.Wire())
	}
}

func TestImbricationListeEtErreurs(t *testing.T) {
	etat := F("arrêté")
	base := io.EOF
	err := Errorf("lecture de %s : %w", "/etc/x", base)
	if !errors.Is(err, io.EOF) || err.Error() != "lecture de /etc/x : EOF" {
		t.Fatalf("erreur %v", err)
	}
	m := F("%s : %s ; %v", Join([]Msg{etat, Raw("nginx")}, ", "), FromErr(err), err)
	if m.String() != "arrêté, nginx : lecture de /etc/x : EOF ; lecture de /etc/x : EOF" {
		t.Fatalf("français %q", m.String())
	}
	w := string(m.Wire())
	for _, part := range []string{`{"a":[{"k":"` + Key("arrêté") + `"},"nginx"],"j":", "}`,
		`{"a":["/etc/x","EOF"],"k":"` + Key("lecture de {0} : {1}") + `"}`} {
		if !strings.Contains(w, part) {
			t.Fatalf("forme %s sans %s", w, part)
		}
	}
	enrobee := FromErr(fmt.Errorf("dsn : %w", err))
	if enrobee.String() != "dsn : lecture de /etc/x : EOF" ||
		!strings.HasPrefix(string(enrobee.Wire()), `{"a":["dsn : ",{"a":["/etc/x","EOF"],"k":"`+Key("lecture de {0} : {1}")+`"}],"j":""}`) {
		t.Fatalf("erreur enrobée par un préfixe : %q %s", enrobee.String(), enrobee.Wire())
	}
	if FromErr(fmt.Errorf("%w (après relance)", err)).Wire() != nil {
		t.Fatal("une erreur enrobée au milieu d'un texte ne se traduit pas")
	}
	if FromErr(nil).IsZero() != true || Raw("x").Wire() != nil || Join(Strings([]string{"a", "b"}), ", ").Wire() != nil {
		t.Fatal("texte brut sans forme traduisible")
	}
}

func TestTruncateEtJSON(t *testing.T) {
	m := F("échec de %s", strings.Repeat("é", 50))
	if c := m.Truncate(20); c.Wire() != nil || len(c.String()) > 20 || !strings.HasPrefix(m.String(), c.String()) {
		t.Fatalf("coupe %q", c.String())
	}
	if m.Truncate(1000).Wire() == nil {
		t.Fatal("non coupé, le texte garde sa forme")
	}
	b, _ := json.Marshal(struct{ M Msg }{m})
	var back struct{ M Msg }
	if err := json.Unmarshal(b, &back); err != nil || back.M.String() != m.String() {
		t.Fatalf("aller-retour %s", b)
	}
	if F("%s", strings.Repeat("x", MaxWire)).Wire() != nil {
		t.Fatal("forme trop grande : seul le français part")
	}
}

func TestFormatHorsGabarit(t *testing.T) {
	m := F("%[1]s et %[1]s", "a")
	if m.String() != "a et a" || m.Wire() != nil {
		t.Fatalf("index explicite : %q %s", m.String(), m.Wire())
	}
	if _, ok := Template("%*d"); ok {
		t.Fatal("largeur variable refusée")
	}
}
