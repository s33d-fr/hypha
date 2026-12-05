//go:build !linux

package integrations

import (
	"os"

	"s33d.fr/hypha/agent/internal/i18n"
)

// secretFileProblem : hors Linux, seule la présence d'un fichier ordinaire est vérifiée (les droits
// des fichiers Windows se règlent par ACL, hors de portée d'un contrôle simple).
func secretFileProblem(p string) error {
	fi, err := os.Stat(p)
	if err != nil {
		return i18n.Errorf("fichier %s illisible : %v", p, err)
	}
	if !fi.Mode().IsRegular() {
		return i18n.Errorf("%s : fichier ordinaire attendu", p)
	}
	return nil
}
