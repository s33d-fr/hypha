package state

import (
	"errors"
	"os"
	"runtime"
	"testing"
)

// Fichier sensible (secret propre, clé épinglée) : 0600 sous Linux, rien d'écrit en --dry-run.
func TestWriteSecret(t *testing.T) {
	s := &Store{Dir: t.TempDir()}
	if err := s.WriteSecret("agent_secret", []byte("abc\n")); err != nil {
		t.Fatal(err)
	}
	if v, err := s.ReadText("agent_secret"); err != nil || v != "abc" {
		t.Fatalf("relu : %q %v", v, err)
	}
	fi, err := os.Stat(s.Path("agent_secret"))
	if err != nil {
		t.Fatal(err)
	}
	if runtime.GOOS != "windows" && fi.Mode().Perm() != 0o600 {
		t.Fatalf("droits %o, 600 attendus", fi.Mode().Perm())
	}
	ro := &Store{Dir: t.TempDir(), ReadOnly: true}
	if err := ro.WriteSecret("agent_secret", []byte("x")); !errors.Is(err, ErrReadOnly) {
		t.Fatalf("lecture seule : %v", err)
	}
	if _, err := os.Stat(ro.Path("agent_secret")); !os.IsNotExist(err) {
		t.Fatal("fichier écrit en lecture seule")
	}
}
