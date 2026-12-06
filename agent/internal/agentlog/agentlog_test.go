package agentlog

import (
	"bytes"
	"errors"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

func TestJournalFrancaisEtDurees(t *testing.T) {
	i18n.SetLang("fr")
	var b bytes.Buffer
	l := New(&b, false)
	l.Info("arrêt sur erreur", "fichier", "/etc/x", "err", errors.New("boom"), "après", 14*time.Minute, "msg", i18n.F("%s prêt", "a"))
	l.Debug("invisible")
	line := b.String()
	want := `level=INFO msg="arrêt sur erreur" fichier=/etc/x err=boom après="14 min" msg="a prêt"` + "\n"
	if !strings.HasSuffix(line, want) || strings.Count(line, "\n") != 1 {
		t.Fatalf("journal %q", line)
	}
}

func TestJournalLangueSansTraduction(t *testing.T) {
	i18n.SetLang("de")
	defer i18n.SetLang("fr")
	var b bytes.Buffer
	New(&b, true).Debug("texte sans traduction", "après", 90*time.Second)
	if !strings.Contains(b.String(), `msg="texte sans traduction"`) || !strings.Contains(b.String(), "1 Min. 30 Sek.") {
		t.Fatalf("journal %q", b.String())
	}
}
