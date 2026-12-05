//go:build darwin

package updates

import (
	"context"
	"os"
	"os/exec"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

// macOS : mises à jour recommandées que softwareupdated garde après sa vérification de fond, lues
// dans ses préférences sans interroger Apple (jamais « softwareupdate --list », qui interroge
// les serveurs). Le besoin de redémarrer n'y figure pas : inconnu.
const (
	suPlist = "/Library/Preferences/com.apple.SoftwareUpdate.plist"
	plutil  = "/usr/bin/plutil"
)

func extract(ctx context.Context, key, format string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, plutil, "-extract", key, format, "-o", "-", suPlist).Output()
}

func collect(ctx context.Context) Result {
	r := Result{Source: "softwareupdate", RebootUnknown: true}
	if _, err := os.Stat(suPlist); err != nil {
		r.Err = i18n.Errorf("préférences de mise à jour illisibles : %w", err)
		return r
	}
	out, err := extract(ctx, "RecommendedUpdates", "json")
	if err != nil {
		// Liste absente : rien en attente si la dernière vérification de macOS en a compté zéro,
		// inconnu si macOS n'a jamais vérifié.
		if n, err := extract(ctx, "LastRecommendedUpdatesAvailable", "raw"); err == nil && strings.TrimSpace(string(n)) == "0" {
			r.Known = true
			return r
		}
		r.Err = i18n.Errorf("aucune vérification des mises à jour relevée par macOS")
		return r
	}
	list, err := parseRecommendedUpdates(out)
	if err != nil {
		r.Err = err
		return r
	}
	r.Known, r.List, r.Pending, r.Security = true, list, len(list), countSecurity(list)
	return r
}

func quickReboot() (bool, bool) { return false, false }
