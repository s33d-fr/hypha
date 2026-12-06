//go:build !linux && !windows && !darwin

package update

import (
	"errors"

	"s33d.fr/hypha/agent/internal/i18n"
)

func install(installPlan) error {
	return i18n.Errorf("mise à jour automatique non prise en charge sur ce système")
}

// ApplyStaged : sans objet hors Linux.
func ApplyStaged(string) error { return nil }

func cleanupOld() {}

// Relaunch : sans objet hors Linux et Windows.
func Relaunch() int { return 0 }
