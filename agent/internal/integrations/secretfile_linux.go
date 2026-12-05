//go:build linux

package integrations

import (
	"os"
	"syscall"

	"s33d.fr/hypha/agent/internal/i18n"
)

// secretFileProblem : un fichier de phrase de passe (Borg, restic) doit être un fichier ordinaire,
// lisible par son seul propriétaire (aucun droit pour le groupe ni pour les autres), et appartenir à
// root quand l'agent tourne en root. Rend la raison d'un refus, ou nil.
func secretFileProblem(p string) error {
	fi, err := os.Stat(p)
	if err != nil {
		return i18n.Errorf("fichier %s illisible : %v", p, err)
	}
	if !fi.Mode().IsRegular() {
		return i18n.Errorf("%s : fichier ordinaire attendu", p)
	}
	if fi.Mode().Perm()&0o077 != 0 {
		return i18n.Errorf("%s ouvert au groupe ou à tous (droits %o, 600 ou 400 attendus) : refusé", p, fi.Mode().Perm())
	}
	if st, ok := fi.Sys().(*syscall.Stat_t); ok && st.Uid != 0 && os.Geteuid() == 0 {
		return i18n.Errorf("%s : propriétaire uid %d, root attendu : refusé", p, st.Uid)
	}
	return nil
}
