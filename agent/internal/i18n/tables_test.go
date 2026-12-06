package i18n

import (
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

// Le contenu embarqué est celui des tables du serveur (relancer cmd/i18n-tables sinon).
func TestTablesEmbarqueesEgalesAuServeur(t *testing.T) {
	dir := filepath.Join("..", "..", "..", "server", "hypha", "agent_i18n")
	fichiers, _ := filepath.Glob(filepath.Join(dir, "*.json"))
	if len(fichiers) == 0 {
		t.Skip("tables du serveur absentes (dépôt de l'agent seul)")
	}
	if len(fichiers) != len(tables()) {
		t.Errorf("%d tables embarquées, %d sur le serveur (relancer cmd/i18n-tables)", len(tables()), len(fichiers))
	}
	for _, f := range fichiers {
		lang := filepath.Base(f)
		lang = lang[:len(lang)-len(".json")]
		b, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		var want map[string]string
		if err := json.Unmarshal(b, &want); err != nil {
			t.Fatalf("%s : %v", f, err)
		}
		if !reflect.DeepEqual(want, Table(lang)) {
			t.Errorf("table %s différente de celle du serveur (relancer cmd/i18n-tables)", lang)
		}
	}
	for _, l := range Langs {
		if Table(l) == nil {
			t.Errorf("langue %s sans table", l)
		}
	}
}
