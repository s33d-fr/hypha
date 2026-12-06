package i18n

import (
	"strings"
	"testing"
	"time"
)

// Les tables embarquées servent ici telles quelles : un gabarit « en » connu sert de témoin.
func TestInRendLaLangueOuLeFrancais(t *testing.T) {
	en := Table("en")
	if len(en) == 0 {
		t.Fatal("table en absente")
	}
	var cle, tpl string
	for k, v := range en {
		if strings.Contains(v, "{0}") && !strings.Contains(v, "{1}") && Table("fr")[k] != v {
			cle, tpl = k, v
			break
		}
	}
	if cle == "" {
		t.Skip("aucun gabarit à une place différent du français")
	}
	m := Msg{fr: "texte français 42", key: cle, args: []Msg{Raw("42")}}
	if got := m.In("en"); got != strings.ReplaceAll(tpl, "{0}", "42") {
		t.Fatalf("en : %q", got)
	}
	if m.In("fr") != "texte français 42" || m.In("") != "texte français 42" {
		t.Fatal("fr = le français")
	}
	// clé absente : le français entier, même quand une valeur imbriquée est traduisible
	inconnu := Msg{fr: "fr entier", key: "000000000000", args: nil}
	if inconnu.In("en") != "fr entier" {
		t.Fatal("clé absente")
	}
	liste := Join([]Msg{m, Raw("b")}, " ; ")
	if got := liste.In("en"); got != strings.ReplaceAll(tpl, "{0}", "42")+"; b" {
		t.Fatalf("liste en : %q", got)
	}
	if got := Join([]Msg{m, Raw("b")}, ", ").In("ja"); got != "texte français 42、b" && !strings.HasSuffix(got, "、b") {
		t.Fatalf("liste ja : %q", got)
	}
	if got := Join([]Msg{m, Raw("b")}, ", ").In("ar"); !strings.HasSuffix(got, "، b") {
		t.Fatalf("liste ar : %q", got)
	}
	// clé absente dans un élément : toute la liste en français
	l2 := Join([]Msg{m, inconnu}, ", ")
	if l2.In("en") != l2.String() {
		t.Fatalf("liste partielle : %q", l2.In("en"))
	}
}

func TestInDureeBrute(t *testing.T) {
	m := Join([]Msg{Dur(90 * time.Second), Raw("x")}, ", ")
	if m.String() != "1 min 30 s, x" {
		t.Fatal(m.String())
	}
	if got := m.In("de"); got != "1 Min. 30 Sek., x" {
		t.Fatalf("de : %q", got)
	}
}

func TestLitEtLang(t *testing.T) {
	if Lit("arrêt sur erreur", "fr") != "arrêt sur erreur" || Lit("arrêt sur erreur", "en") == "" {
		t.Fatal("Lit")
	}
	if LitKey("100 %% sûr") != Key("100 % sûr") || LitKey("a %d") != Key("a {0}") {
		t.Fatal("LitKey")
	}
	if Lang() != "fr" {
		t.Fatal("défaut fr")
	}
	SetLang("zz")
	SetLang(" DE ")
	if Lang() != "de" {
		t.Fatalf("lang %q", Lang())
	}
	SetLang("fr")
	if _, ok := Normalize("xx"); ok || len(Langs) != 22 {
		t.Fatal("langues")
	}
}
