//go:build linux

package actions

import (
	"context"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

// prepareCmd : la commande et ses enfants forment un groupe, tué en entier au délai dépassé.
func prepareCmd(cmd *exec.Cmd) {
	cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
	cmd.Cancel = func() error {
		if cmd.Process == nil {
			return nil
		}
		return syscall.Kill(-cmd.Process.Pid, syscall.SIGKILL)
	}
}

// serviceAction : systemctl restart|start|stop -- <unité>, puis l'état atteint.
func serviceAction(ctx context.Context, verb, unit string) (int, string) {
	code, out := runCommand(ctx, "systemctl", verb, "--no-ask-password", "--", unit)
	sctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	st, err := exec.CommandContext(sctx, "systemctl", "show", "--property=ActiveState,SubState", "--value", "--", unit).Output()
	if err == nil {
		f := strings.Fields(string(st))
		if len(f) == 2 {
			out = strings.TrimRight(out, "\n")
			if out != "" {
				out += "\n"
			}
			out += fmt.Sprintf("systemctl %s %s : code %d ; état %s (%s)", verb, unit, code, f[0], f[1])
		}
	}
	return code, out
}

// platformResolveService : sous Linux, systemctl nomme l'unité telle que demandée.
func platformResolveService(name string) (string, error) { return name, nil }

// scriptUnsafe refuse un script qu'un autre compte que root pourrait modifier ou remplacer : l'agent
// le lancerait en root. Le fichier, puis chaque dossier jusqu'à /, sur le chemin donné et sur le
// chemin réel (liens résolus) : un dossier parent modifiable permet de remplacer le script (revue A7).
func scriptUnsafe(p string) string {
	fi, err := os.Stat(p)
	if err != nil {
		return fmt.Sprintf("script %s introuvable", p)
	}
	if !fi.Mode().IsRegular() {
		return fmt.Sprintf("script %s : fichier ordinaire attendu", p)
	}
	if fi.Mode().Perm()&0o022 != 0 {
		return fmt.Sprintf("script %s modifiable par le groupe ou par tous (droits %o) : refusé", p, fi.Mode().Perm())
	}
	if st, ok := fi.Sys().(*syscall.Stat_t); ok && st.Uid != 0 && os.Geteuid() == 0 {
		return fmt.Sprintf("script %s : propriétaire uid %d, root attendu", p, st.Uid)
	}
	if fi.Mode().Perm()&0o100 == 0 {
		return fmt.Sprintf("script %s non exécutable (chmod 755)", p)
	}
	paths := []string{filepath.Clean(p)}
	if r, err := filepath.EvalSymlinks(p); err == nil && r != paths[0] {
		paths = append(paths, r)
	}
	for _, q := range paths {
		for d := filepath.Dir(q); ; d = filepath.Dir(d) {
			if why := dirUnsafe(d); why != "" {
				return fmt.Sprintf("script %s : %s", p, why)
			}
			if filepath.Dir(d) == d {
				break
			}
		}
	}
	return ""
}

// dirUnsafe : un dossier du chemin d'un script ne doit être modifiable que par root. Un dossier à
// bit collant (/tmp) est admis : un autre compte n'y renomme ni n'efface ce qui appartient à root.
func dirUnsafe(d string) string {
	fi, err := os.Stat(d)
	if err != nil {
		return fmt.Sprintf("dossier %s illisible (%v) : refusé", d, err)
	}
	if fi.Mode().Perm()&0o022 != 0 && fi.Mode()&os.ModeSticky == 0 {
		return fmt.Sprintf("dossier %s modifiable par le groupe ou par tous (droits %o) : refusé", d, fi.Mode().Perm())
	}
	if st, ok := fi.Sys().(*syscall.Stat_t); ok && st.Uid != 0 && os.Geteuid() == 0 {
		return fmt.Sprintf("dossier %s : propriétaire uid %d, root attendu : refusé", d, st.Uid)
	}
	return ""
}

// runScript lance le script, sans argument, depuis la racine.
func runScript(ctx context.Context, p string) (int, string) {
	return runCommand(ctx, p)
}
