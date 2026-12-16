//go:build linux

package actions

import (
	"context"
	"os/exec"
	"strings"
)

func platformUnitFacts(ctx context.Context, unit string) (map[string]string, error) {
	out, err := exec.CommandContext(ctx, "systemctl", "show",
		"--property=LoadState,ActiveState,UnitFileState,Transient,Type,Triggers,TriggeredBy,Result", "--", unit).Output()
	if err != nil {
		return nil, err
	}
	return parseFacts(string(out)), nil
}

func parseFacts(out string) map[string]string {
	f := map[string]string{}
	for _, l := range strings.Split(out, "\n") {
		if k, v, ok := strings.Cut(strings.TrimSpace(l), "="); ok {
			f[k] = v
		}
	}
	return f
}

// resetFailed : systemctl reset-failed -- <unité>, puis l'état atteint.
func resetFailed(ctx context.Context, unit string) (int, string) {
	return serviceAction(ctx, "reset-failed", unit)
}
