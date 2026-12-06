//go:build darwin

package update

import (
	"fmt"
	"os"
	"path/filepath"
	"syscall"

	"s33d.fr/hypha/agent/internal/i18n"
)

// install pose le binaire vérifié à la place de l'exécutable en cours : copie à côté puis
// renommage (nouvel inode, la signature de code du processus en cours reste valable).
// L'agent tourne en root sous launchd : /usr/local/bin lui est accessible en écriture.
func install(p installPlan) error {
	exe := p.exe
	if r, err := filepath.EvalSymlinks(exe); err == nil {
		exe = r
	}
	dir := filepath.Dir(exe)
	tmp := filepath.Join(dir, ".hypha-agent.new")
	if err := copyFile(p.newPath, tmp, 0o755); err != nil {
		return i18n.Errorf("écriture de %s : %w", tmp, err)
	}
	if err := os.Rename(tmp, exe); err != nil {
		os.Remove(tmp)
		return i18n.Errorf("remplacement de %s : %w", exe, err)
	}
	if f, err := os.Open(dir); err == nil {
		_ = f.Sync()
		f.Close()
	}
	return nil
}

// ApplyStaged : sans objet sous macOS (pas de préparation, le binaire est posé directement).
func ApplyStaged(string) error { return nil }

func cleanupOld() {}

// underLaunchd : le démon launchd porte HYPHA_SERVICE=launchd (plist de install.sh) ;
// XPC_SERVICE_NAME vaut le label du job sous launchd, « 0 » dans un terminal.
func underLaunchd() bool {
	if os.Getenv("HYPHA_SERVICE") == "launchd" {
		return true
	}
	v := os.Getenv("XPC_SERVICE_NAME")
	return v != "" && v != "0"
}

// Relaunch : sous launchd (KeepAlive), la sortie suffit, launchd relance le nouveau binaire ;
// lancé à la main, l'agent se remplace lui-même.
func Relaunch() int {
	if underLaunchd() {
		return 0
	}
	exe, err := os.Executable()
	if err != nil {
		return 1
	}
	if err := syscall.Exec(exe, os.Args, os.Environ()); err != nil {
		fmt.Fprintf(os.Stderr, "relance de %s impossible : %v\n", exe, err)
		return 1
	}
	return 0
}
