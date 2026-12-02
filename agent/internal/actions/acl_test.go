package actions

import (
	"errors"
	"io"
	"log/slog"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/state"
)

// Droits Windows d'un script lancé en SYSTEM (revue A7) : décision éprouvée sur tout système.
func TestACLVerdict(t *testing.T) {
	const (
		users     = "S-1-5-32-545"
		authUsers = "S-1-5-11"
		alice     = "S-1-5-21-1111111111-2222222222-3333333333-1001"
		full      = 0x1f01ff
		modify    = 0x1301bf
		readExec  = 0x1200a9
	)
	safe := []aceInfo{{Type: aceAllowed, Mask: full, SID: sidSystem}, {Type: aceAllowed, Mask: full, SID: sidAdministrators},
		{Type: aceAllowed, Mask: readExec, SID: users}}
	cases := []struct {
		name string
		si   secInfo
		mask uint32
		want string // fragment du motif, "" = accepté
	}{
		{"SYSTEM et Administrateurs seuls", secInfo{Owner: sidSystem, ACEs: safe}, maskObject, ""},
		{"TrustedInstaller propriétaire", secInfo{Owner: sidTrustedInst, ACEs: safe}, maskObject, ""},
		{"Utilisateurs peuvent écrire", secInfo{Owner: sidAdministrators, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Mask: 0x2, SID: users})}, maskObject, users},
		{"Modifier hérité de C:\\ (dossier créé à la racine)", secInfo{Owner: sidAdministrators, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Flags: 0x10, Mask: modify, SID: authUsers})}, maskObject, authUsers},
		{"modèle d'héritage seul ignoré", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Flags: aceInheritOnly | 0x3, Mask: modify, SID: authUsers})}, maskObject, ""},
		{"propriétaire ordinaire", secInfo{Owner: alice, ACEs: safe}, maskObject, "propriétaire " + alice},
		{"DACL nulle", secInfo{Owner: sidSystem, NoDACL: true}, maskObject, "aucune liste de droits"},
		{"refus explicite ignoré", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: aceDenied, Mask: full, SID: users})}, maskObject, ""},
		{"CREATOR OWNER sans effet", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Mask: full, SID: sidCreatorOwner})}, maskObject, ""},
		{"entrée d'objet non analysée", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: 0x5, Mask: full})}, maskObject, "non analysée"},
		{"racine : création de dossiers par les utilisateurs", secInfo{Owner: sidTrustedInst, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Mask: 0x4, SID: authUsers})}, maskAncestor, ""},
		{"dossier parent supprimable", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Mask: 0x10000, SID: users})}, maskAncestor, "modifiable par " + users},
		{"dossier parent : droits sur la DACL", secInfo{Owner: sidSystem, ACEs: append(safe[:2:2], aceInfo{Type: aceAllowed, Mask: 0x40000, SID: users})}, maskAncestor, "modifiable"},
	}
	for _, c := range cases {
		got := aclVerdict(`C:\Scripts\x.ps1`, c.si, c.mask)
		if (c.want == "") != (got == "") || (c.want != "" && !strings.Contains(got, c.want)) {
			t.Errorf("%s : %q (attendu %q)", c.name, got, c.want)
		}
	}
}

// Revue A7 : allow et deny portent sur le nom réel du service ouvert, pas sur le nom demandé.
func TestDecideRealServiceName(t *testing.T) {
	old := resolveService
	t.Cleanup(func() { resolveService = old })
	resolveService = func(name string) (string, error) {
		switch strings.TrimSuffix(name, ".service") {
		case "alias":
			return "sshd.service", nil
		case "front":
			return "web-front.service", nil
		case "detour":
			return "db.service", nil
		case "absent":
			return "", errors.New("service absent introuvable")
		}
		return name, nil
	}
	cfg := testCfg()
	cfg.Services = []string{"web*", "alias*", "detour*"}
	e := New(cfg, &state.Store{Dir: t.TempDir()}, slog.New(slog.NewTextHandler(io.Discard, nil)), Deps{})
	now := time.Now()
	act := func(unit string) Action {
		return Action{ID: 1, Kind: "restart_service", Params: map[string]any{"unit": unit}, deadline: now.Add(time.Minute)}
	}
	if _, why := e.decide(act("alias"), now); !strings.Contains(why, "sshd.service interdit") {
		t.Errorf("deny contourné par un autre nom : %q", why)
	}
	if _, why := e.decide(act("detour"), now); !strings.Contains(why, "db.service hors de actions.services") {
		t.Errorf("allow appliqué au nom demandé : %q", why)
	}
	if p, why := e.decide(act("front"), now); why != "" || p.target != "web-front.service" {
		t.Errorf("geste sur le nom réel : cible %q, motif %q", p.target, why)
	}
	if _, why := e.decide(act("absent"), now); !strings.Contains(why, "introuvable") {
		t.Errorf("service introuvable : %q", why)
	}
}

// Revue A7, Linux : un dossier parent modifiable par un autre compte permet de remplacer le script.
func TestScriptParentDirs(t *testing.T) {
	if runtime.GOOS != "linux" {
		t.Skip("droits Unix")
	}
	base := t.TempDir()
	mk := func(dir string, mode os.FileMode) string {
		t.Helper()
		d := filepath.Join(base, dir)
		if err := os.MkdirAll(d, 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.Chmod(d, mode); err != nil {
			t.Fatal(err)
		}
		return d
	}
	ok := writeScript(t, mk("sur", 0o755), "a.sh", "true", 0o755)
	if why := scriptUnsafe(ok); why != "" {
		t.Fatalf("script sûr refusé : %s", why)
	}
	open := mk("ouvert", 0o777)
	sub := filepath.Join(open, "scripts")
	if err := os.Mkdir(sub, 0o755); err != nil {
		t.Fatal(err)
	}
	bad := writeScript(t, sub, "b.sh", "true", 0o755)
	if why := scriptUnsafe(bad); !strings.Contains(why, "dossier "+open+" modifiable") {
		t.Fatalf("parent modifiable par tous accepté : %q", why)
	}
	sticky := writeScript(t, mk("collant", 0o777|os.ModeSticky), "c.sh", "true", 0o755)
	if why := scriptUnsafe(sticky); why != "" {
		t.Fatalf("dossier à bit collant refusé : %s", why)
	}
	// Chemin donné sûr, chemin réel dans un dossier ouvert : refusé.
	link := filepath.Join(mk("lien", 0o755), "vers-ouvert")
	if err := os.Symlink(sub, link); err != nil {
		t.Fatal(err)
	}
	if why := scriptUnsafe(filepath.Join(link, "b.sh")); !strings.Contains(why, "modifiable") {
		t.Fatalf("lien vers un dossier ouvert accepté : %q", why)
	}
}
