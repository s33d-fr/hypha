//go:build darwin

package checks

import (
	"context"
	"log/slog"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// launchdWatcher (macOS, 0.17.7) : démons tiers de /Library/LaunchDaemons dont le plist veut un
// processus permanent (KeepAlive vrai), chargés et sans processus deux relevés de suite → CRIT
// (contrôle launchd.job, comme systemd.unit : signalé en panne, puis un relevé au retour) ; démons
// suivis (checks.launchd_jobs) décrits à chaque relevé. Les démons d'Apple (/System/Library) sont
// hors champ : leurs sorties ne disent pas une panne. Lecture seule : launchctl list et plutil.
type launchdWatcher struct {
	monitored  []string
	log        *slog.Logger
	dir        string
	plists     map[string]plistInfo // chemin → contenu lu, relu si la date change
	misses     map[string]int       // démon à KeepAlive → relevés consécutifs sans processus
	failedPrev map[string]bool      // démons non suivis signalés au relevé précédent
	prev       map[string]string    // démon suivi → état au relevé précédent
	started    bool
}

type plistInfo struct {
	mtime     time.Time
	label     string
	keepAlive bool
}

const (
	launchctl         = "/bin/launchctl"
	plutilPath        = "/usr/bin/plutil"
	thirdPartyDaemons = "/Library/LaunchDaemons"
)

func newServiceWatcher(cfg config.ChecksConfig, log *slog.Logger) serviceWatcher {
	return &launchdWatcher{
		monitored: cfg.LaunchdJobs, log: log, dir: thirdPartyDaemons,
		plists: map[string]plistInfo{}, misses: map[string]int{}, failedPrev: map[string]bool{}, prev: map[string]string{},
	}
}

func runQuiet(ctx context.Context, name string, args ...string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, name, args...).Output()
}

// keepAliveJobs : label → KeepAlive vrai, pour chaque plist de /Library/LaunchDaemons.
func (w *launchdWatcher) keepAliveJobs(ctx context.Context) map[string]bool {
	files, _ := filepath.Glob(filepath.Join(w.dir, "*.plist"))
	seen := map[string]bool{}
	out := map[string]bool{}
	for _, f := range files {
		fi, err := os.Stat(f)
		if err != nil {
			continue
		}
		seen[f] = true
		info, ok := w.plists[f]
		if !ok || !info.mtime.Equal(fi.ModTime()) {
			info = plistInfo{mtime: fi.ModTime()}
			if b, err := runQuiet(ctx, plutilPath, "-extract", "Label", "raw", "-o", "-", f); err == nil {
				info.label = strings.TrimSpace(string(b))
			}
			if b, err := runQuiet(ctx, plutilPath, "-extract", "KeepAlive", "json", "-o", "-", f); err == nil {
				info.keepAlive = keepAliveAlways(b)
			}
			w.plists[f] = info
		}
		if info.label != "" && info.keepAlive {
			out[info.label] = true
		}
	}
	for f := range w.plists {
		if !seen[f] {
			delete(w.plists, f)
		}
	}
	return out
}

func (w *launchdWatcher) collect(ctx context.Context, now time.Time, tags model.TagFunc) ([]model.Check, []model.Event, error) {
	out, err := runQuiet(ctx, launchctl, "list")
	if err != nil {
		return nil, nil, err
	}
	jobs := parseLaunchctlList(out)
	keep := w.keepAliveJobs(ctx)
	isMonitored := map[string]bool{}
	for _, l := range w.monitored {
		isMonitored[strings.TrimSpace(l)] = true
	}

	labels := map[string]bool{}
	for l := range keep {
		labels[l] = true
	}
	for l := range isMonitored {
		labels[l] = true
	}
	for l := range w.failedPrev {
		labels[l] = true
	}
	sorted := make([]string, 0, len(labels))
	for l := range labels {
		sorted = append(sorted, l)
	}
	sort.Strings(sorted)

	ts := model.Ms(now)
	var checks []model.Check
	var events []model.Event
	failedNow := map[string]bool{}
	for _, l := range sorted {
		j, loaded := jobs[l]
		if keep[l] && loaded && j.PID == 0 {
			w.misses[l]++
		} else {
			delete(w.misses, l)
		}
		monitored := isMonitored[l]
		state, st, _, ok := jobState(j, loaded, keep[l], monitored, w.misses[l])
		msg := jobText(state, j)
		if !monitored && keep[l] && state == "stopped" {
			failedNow[l] = true
		}
		if !monitored && !failedNow[l] {
			if !w.failedPrev[l] {
				continue
			}
			// Retour d'un démon signalé : un relevé OK, puis plus rien.
			if j.PID > 0 {
				state, st, msg, ok = "running", model.CheckOK, i18n.F("en marche"), true
			} else {
				state, st, msg, ok = "gone", model.CheckOK, i18n.F("plus attendu en marche (déchargé ou KeepAlive retiré)"), true
			}
		}
		if !ok {
			continue // KeepAlive sans processus au premier relevé : relance possible, on attend
		}
		checks = append(checks, model.Check{TS: ts, Name: "launchd.job", Status: st, Message: msg, Tags: tags("launchd_job", l)})
		switch {
		case monitored:
			if old, seen := w.prev[l]; seen && old != state && w.started {
				events = append(events, stateEvent(now, "launchd", l, old, state, msg, launchdAlert(st), tags("launchd_job", l)))
			}
			w.prev[l] = state
		case failedNow[l] && !w.failedPrev[l] && w.started:
			events = append(events, stateEvent(now, "launchd", l, "", state, msg, "error", tags("launchd_job", l)))
		case !failedNow[l] && w.failedPrev[l]:
			events = append(events, stateEvent(now, "launchd", l, "stopped", state, msg, "success", tags("launchd_job", l)))
		}
	}
	w.failedPrev = failedNow
	w.started = true
	return checks, events, nil
}

func launchdAlert(status int) string {
	if status == model.CheckOK {
		return "success"
	}
	return "error"
}

// checkOne décrit un démon à la demande (le pilotage des démons n'existe pas sous macOS).
func (w *launchdWatcher) checkOne(ctx context.Context, now time.Time, label string, tags model.TagFunc) []model.Check {
	out, err := runQuiet(ctx, launchctl, "list")
	if err != nil {
		return nil
	}
	j, loaded := parseLaunchctlList(out)[label]
	state, st, _, ok := jobState(j, loaded, false, true, 0)
	if !ok {
		return nil
	}
	return []model.Check{{TS: model.Ms(now), Name: "launchd.job", Status: st, Message: jobText(state, j), Tags: tags("launchd_job", label)}}
}

// jobText est le texte du contrôle pour l'état rendu par jobState (mêmes mots, sous forme traduisible).
func jobText(state string, j launchJob) i18n.Msg {
	switch state {
	case "absent":
		return i18n.F("non chargé dans launchd")
	case "running":
		return i18n.F("en marche (pid %d)", j.PID)
	case "stopped":
		return i18n.F("arrêté alors que KeepAlive le veut en marche (dernière sortie : %s)", exitMsg(j.Status))
	case "failed":
		return i18n.F("dernière exécution en erreur (%s)", exitMsg(j.Status))
	}
	return i18n.F("au repos, dernière exécution sans erreur")
}

func exitMsg(status int) i18n.Msg {
	if status < 0 {
		return i18n.F("signal %d", -status)
	}
	return i18n.F("code %d", status)
}
