//go:build !linux && !windows && !darwin

package updates

import (
	"context"

	"s33d.fr/hypha/agent/internal/i18n"
)

func collect(context.Context) Result {
	return Result{Err: i18n.Errorf("mises à jour non relevées sur ce système")}
}

func quickReboot() (bool, bool) { return false, false }
