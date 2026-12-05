//go:build !linux

package plugins

import (
	"os"
	"os/exec"
	"runtime"

	"s33d.fr/hypha/agent/internal/i18n"
)

// prepareCmd : hors Linux, pas de changement de compte ; le processus est tué au délai dépassé
// (les droits des fichiers relèvent des ACL : dossier de l'agent réservé aux administrateurs).
func prepareCmd(_ *exec.Cmd, account string) error {
	if account != "" {
		return i18n.Errorf("user %s : changement de compte non pris en charge sur %s", account, runtime.GOOS)
	}
	return nil
}

func unsafeConfig(string) i18n.Msg { return i18n.Msg{} }

func unsafeExecutable(p string) i18n.Msg {
	fi, err := os.Stat(p)
	if err != nil {
		return i18n.F("greffon %s introuvable", p)
	}
	if !fi.Mode().IsRegular() {
		return i18n.F("greffon %s : fichier ordinaire attendu", p)
	}
	return i18n.Msg{}
}
