//go:build !linux && !windows && !darwin

package cmdb

import (
	"context"
	"errors"

	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// Collect : inventaire non pris en charge hors Linux, Windows et macOS.
func Collect(context.Context, bool) (model.Inventory, []error) {
	return model.Inventory{Packages: []model.Package{}}, []error{i18n.Errorf("inventaire non pris en charge sur ce système")}
}
