package gabarits

import (
	"encoding/json"
	"os"
	"path/filepath"
	"sort"
	"testing"
)

// Tous les formats du code de l'agent se relèvent, et chaque gabarit a sa ligne dans la table française
// du serveur (server/hypha/agent_i18n/fr.json), quand le dépôt la contient : un texte ajouté sans
// relancer cmd/i18n-gabarits et la traduction partirait en français seulement.
func TestGabaritsReleves(t *testing.T) {
	root := filepath.Join("..", "..", "..")
	tpls, errs := Extract(root)
	for _, e := range errs {
		t.Error(e)
	}
	if len(tpls) == 0 {
		t.Fatal("aucun gabarit relevé")
	}
	b, err := os.ReadFile(filepath.Join(root, "..", "server", "hypha", "agent_i18n", "fr.json"))
	if os.IsNotExist(err) {
		t.Skip("table du serveur absente (dépôt de l'agent seul)")
	}
	if err != nil {
		t.Fatal(err)
	}
	var fr map[string]string
	if err := json.Unmarshal(b, &fr); err != nil {
		t.Fatal(err)
	}
	var manque []string
	for k, g := range tpls {
		if fr[k] != g.Tpl {
			manque = append(manque, g.Tpl)
		}
	}
	sort.Strings(manque)
	if len(manque) > 0 {
		t.Fatalf("%d gabarit(s) absents de server/hypha/agent_i18n/fr.json (relancer cmd/i18n-gabarits), dont : %q",
			len(manque), manque[:min(5, len(manque))])
	}
}
