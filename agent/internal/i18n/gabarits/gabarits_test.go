package gabarits

import (
	"encoding/json"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"testing"

	"s33d.fr/hypha/agent/internal/i18n"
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

const sourceLog = `package x

import "log/slog"

type S struct{ log *slog.Logger }

func (s *S) f(logger *slog.Logger, n int) {
	s.log.Warn("disque plein", "fichier", n, slog.String("chemin", "x"), "err", nil)
	logger.With("a", 1).InfoContext(nil, "démarré", "durée", 1)
	slog.Log(nil, slog.LevelInfo, "niveau", "k", 1)
	http.Error(nil, "pas un journal", 500)
}
`

func TestExtractionDuJournal(t *testing.T) {
	dir := t.TempDir()
	if err := os.WriteFile(filepath.Join(dir, "x.go"), []byte(sourceLog), 0o644); err != nil {
		t.Fatal(err)
	}
	tpls, errs := Extract(dir)
	if len(errs) > 0 {
		t.Fatal(errs)
	}
	for _, want := range []string{"disque plein", "fichier", "chemin", "err", "démarré", "durée", "niveau", "k"} {
		g, ok := tpls[i18n.Key(want)]
		if !ok || g.Tpl != want || !g.Journal {
			t.Errorf("%q non relevé : %+v", want, g)
		}
	}
	if len(tpls) != 8 {
		t.Errorf("%d gabarits, attendu 8 : %v", len(tpls), tpls)
	}
	bad := strings.Replace(sourceLog, `"disque plein"`, `msg`, 1)
	if err := os.WriteFile(filepath.Join(dir, "x.go"), []byte(bad), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, errs := Extract(dir); len(errs) != 1 || !strings.Contains(errs[0].Error(), "non littéral") {
		t.Errorf("message non constant : %v", errs)
	}
}
