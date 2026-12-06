package config

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"s33d.fr/hypha/agent/internal/i18n"
)

// language : fr par défaut, la conf le pose, HYPHA_LANG l'emporte, un code hors des 22 langues est une erreur.
func TestLanguage(t *testing.T) {
	charge := func(yaml string) *Config {
		t.Helper()
		path := filepath.Join(t.TempDir(), "hypha.yaml")
		if err := os.WriteFile(path, []byte("api_key: hph_"+strings.Repeat("a", 40)+"\nurl: https://exemple.test\n"+yaml), 0o600); err != nil {
			t.Fatal(err)
		}
		c, err := Load(path)
		if err != nil {
			t.Fatal(err)
		}
		return c
	}
	t.Setenv("HYPHA_LANG", "")
	t.Setenv("LANG", "de_DE.UTF-8") // la locale du système ne compte jamais
	if c := charge(""); c.Language != "fr" || len(i18n.Texts(c.Validate(true))) != 0 {
		t.Fatalf("défaut : %q", c.Language)
	}
	if c := charge("language: ja\n"); c.Language != "ja" || len(i18n.Texts(c.Validate(true))) != 0 {
		t.Fatalf("conf : %q", c.Language)
	}
	t.Setenv("HYPHA_LANG", " ES ")
	if c := charge("language: ja\n"); c.Language != "es" || len(i18n.Texts(c.Validate(true))) != 0 {
		t.Fatalf("variable : %q", c.Language)
	}
	t.Setenv("HYPHA_LANG", "")
	c := charge("language: klingon\n")
	if errs := i18n.Texts(c.Validate(true)); len(errs) != 1 || !strings.Contains(errs[0], "language invalide") {
		t.Fatalf("code inconnu : %v", errs)
	}
}
