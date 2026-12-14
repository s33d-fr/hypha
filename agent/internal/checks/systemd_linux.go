//go:build linux

package checks

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"os"
	"os/exec"
	"sort"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// systemdWatcher : toutes les unités en échec sont signalées (CRIT), plus les unités
// suivies (checks.systemd_units), quel que soit leur état.
type systemdWatcher struct {
	monitored  []string
	log        *slog.Logger
	prev       map[string]string // unité suivie → ActiveState au cycle précédent
	failedPrev map[string]bool   // unités non suivies signalées en échec au cycle précédent
	started    bool
	sysBad     time.Time // début de l'état anormal du gestionnaire (muet, ou ni running ni degraded)
}

// Délais avant d'alerter sur le gestionnaire lui-même : une mise à jour de systemd
// (`daemon-reexec`) coupe le bus une seconde, un démarrage normal reste « starting » une
// ou deux minutes, un arrêt passe par « stopping ».
const (
	systemGraceDown     = 2 * time.Minute
	systemGraceStarting = 15 * time.Minute
)

func newServiceWatcher(cfg config.ChecksConfig, log *slog.Logger) serviceWatcher {
	if _, err := exec.LookPath("systemctl"); err != nil {
		return nil // pas de systemd (conteneur, init ancien) : rien à surveiller
	}
	if _, err := os.Stat("/run/systemd/system"); err != nil {
		return nil // systemctl présent mais systemd n'est pas le PID 1 (conteneur) : rien à surveiller
	}
	w := &systemdWatcher{log: log, prev: map[string]string{}, failedPrev: map[string]bool{}}
	for _, u := range cfg.SystemdUnits {
		w.monitored = append(w.monitored, unitName(u))
	}
	return w
}

// unitName complète un nom sans suffixe (« nginx » → « nginx.service »), comme systemctl.
func unitName(u string) string {
	u = strings.TrimSpace(u)
	if !strings.Contains(u, ".") {
		return u + ".service"
	}
	return u
}

type unitProps struct {
	ID, LoadState, ActiveState, SubState, Result, Type string
}

func (w *systemdWatcher) collect(ctx context.Context, now time.Time, tags model.TagFunc) ([]model.Check, []model.Event, error) {
	// 🔴 Le gestionnaire d'abord, et son contrôle part MÊME quand systemctl échoue : un PID 1
	// planté (SEGV, « Freezing execution ») refuse systemctl, et cette fonction ne rendait
	// alors qu'une erreur sans contrôle : l'hôte restait des jours sans alerte (cas vu en
	// production).
	var checks []model.Check
	state, sysErr := systemState(ctx)
	if c, ok := w.systemCheck(state, sysErr, now, tags); ok {
		checks = append(checks, c)
	}
	if sysErr != nil {
		return checks, nil, sysErr // inutile d'interroger les unités : 10 s d'attente de plus chacune
	}
	failed, err := listFailed(ctx)
	if err != nil {
		return checks, nil, err
	}
	isMonitored := map[string]bool{}
	for _, u := range w.monitored {
		isMonitored[u] = true
	}
	failedNow := map[string]bool{}
	for _, u := range failed {
		if !isMonitored[u] {
			failedNow[u] = true
		}
	}
	// Une seule commande `systemctl show` pour toutes les unités à décrire : suivies,
	// en échec, et celles qui étaient en échec au cycle précédent (pour leur retour à OK).
	query := append([]string{}, w.monitored...)
	for u := range failedNow {
		query = append(query, u)
	}
	for u := range w.failedPrev {
		if !failedNow[u] {
			query = append(query, u)
		}
	}
	props, err := show(ctx, query)
	if err != nil {
		return checks, nil, err
	}

	ts := model.Ms(now)
	var events []model.Event
	for _, u := range query {
		p, ok := props[u]
		if !ok {
			continue
		}
		monitored := isMonitored[u]
		st, msg := unitStatus(p, monitored)
		checks = append(checks, model.Check{TS: ts, Name: "systemd.unit", Status: st, Message: msg, Tags: tags("unit", u)})

		key := strings.TrimSuffix(u, ".service")
		switch {
		case monitored:
			if old, seen := w.prev[u]; seen && old != p.ActiveState && w.started {
				events = append(events, stateEvent(now, "systemd", key, old, p.ActiveState, msg, alertFor(p.ActiveState), tags("unit", u)))
			}
			w.prev[u] = p.ActiveState
		case failedNow[u] && !w.failedPrev[u] && w.started:
			events = append(events, stateEvent(now, "systemd", key, "", "failed", msg, "error", tags("unit", u)))
		case !failedNow[u] && w.failedPrev[u]:
			events = append(events, stateEvent(now, "systemd", key, "failed", p.ActiveState, msg, alertFor(p.ActiveState), tags("unit", u)))
		}
	}
	w.failedPrev = failedNow
	w.started = true
	return checks, events, nil
}

// checkOne décrit une unité, suivie ou non (après une action à distance).
func (w *systemdWatcher) checkOne(ctx context.Context, now time.Time, unit string, tags model.TagFunc) []model.Check {
	unit = unitName(unit)
	props, err := show(ctx, []string{unit})
	if err != nil {
		return nil
	}
	p, ok := props[unit]
	if !ok {
		return nil
	}
	st, msg := unitStatus(p, true)
	if p.ActiveState == "inactive" {
		st = model.CheckOK // arrêtée à la demande (stop_service) : état voulu, pas une panne
	}
	return []model.Check{{TS: model.Ms(now), Name: "systemd.unit", Status: st, Message: msg, Tags: tags("unit", unit)}}
}

// systemCheck tient la durée de l'anomalie du gestionnaire et rend le contrôle
// `systemd.system` de l'hôte ; ok faux tant que l'anomalie est dans son délai de grâce.
func (w *systemdWatcher) systemCheck(state string, sysErr error, now time.Time, tags model.TagFunc) (model.Check, bool) {
	if sysErr == nil && (state == "running" || state == "degraded") {
		w.sysBad = time.Time{}
	} else if w.sysBad.IsZero() {
		w.sysBad = now
	}
	var bad time.Duration
	if !w.sysBad.IsZero() {
		bad = now.Sub(w.sysBad)
	}
	emit, st, msg := systemStatus(state, sysErr, bad)
	if !emit {
		return model.Check{}, false
	}
	return model.Check{TS: model.Ms(now), Name: "systemd.system", Status: st, Message: msg, Tags: tags()}, true
}

// systemStatus : running et degraded → OK (une unité en échec est signalée seule, par
// `systemd.unit`) ; starting au-delà de 15 min → WARN ; maintenance ou stopping au-delà
// de 2 min → WARN ; systemd muet au-delà de 2 min → CRIT, et rien avant (emit faux).
func systemStatus(state string, sysErr error, bad time.Duration) (emit bool, status int, msg i18n.Msg) {
	switch {
	case sysErr != nil:
		if bad < systemGraceDown {
			return false, 0, msg
		}
		return true, model.CheckCrit, i18n.F("systemd ne répond plus : %v", sysErr)
	case state == "running" || state == "degraded":
		return true, model.CheckOK, i18n.Raw(state) // états systemd
	case state == "initializing" || state == "starting":
		if bad < systemGraceStarting {
			return true, model.CheckOK, i18n.Raw(state)
		}
		return true, model.CheckWarn, i18n.F("démarrage du système inachevé (%s)", state)
	default: // maintenance, stopping
		if bad < systemGraceDown {
			return true, model.CheckOK, i18n.Raw(state)
		}
		return true, model.CheckWarn, i18n.F("système en arrêt ou en maintenance (%s)", state)
	}
}

// systemState lit l'état du gestionnaire (`systemctl is-system-running`). Le code de sortie
// n'est nul que pour « running » : seule la sortie compte. Délai dépassé, bus refusé
// (« offline », « unknown ») ou sortie inconnue = systemd ne répond pas.
func systemState(ctx context.Context) (string, error) {
	ctx, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "systemctl", "is-system-running").Output()
	if ctx.Err() != nil {
		return "", fmt.Errorf("systemctl is-system-running : pas de réponse en 10 s")
	}
	state := strings.TrimSpace(string(out))
	switch state {
	case "initializing", "starting", "running", "degraded", "maintenance", "stopping":
		return state, nil
	}
	if err != nil {
		// PID 1 figé : sortie vide, la cause est sur la sortie d'erreur (« Failed to connect to bus… »).
		detail := state
		var ee *exec.ExitError
		if detail == "" && errors.As(err, &ee) {
			detail = premiereLigne(ee.Stderr)
		}
		if detail == "" {
			return "", fmt.Errorf("systemctl is-system-running : %w", err)
		}
		return "", fmt.Errorf("systemctl is-system-running : %s (%w)", detail, err)
	}
	return "", fmt.Errorf("systemctl is-system-running : état inconnu « %s »", state)
}

// premiereLigne rend la première ligne non vide d'une sortie, bornée à 200 caractères.
func premiereLigne(b []byte) string {
	for _, l := range strings.Split(string(b), "\n") {
		if l = strings.TrimSpace(l); l != "" {
			if r := []rune(l); len(r) > 200 {
				return string(r[:200]) + "…"
			}
			return l
		}
	}
	return ""
}

func alertFor(active string) string {
	switch active {
	case "failed":
		return "error"
	case "inactive":
		return "warning"
	case "active":
		return "success"
	}
	return "info"
}

// unitStatus : active → OK ; en transition → WARN ; failed → CRIT ; inactive → CRIT pour
// une unité suivie (elle devrait tourner), sauf tâche ponctuelle (oneshot) terminée sans
// erreur ; unité inconnue → UNKNOWN.
func unitStatus(p unitProps, monitored bool) (int, i18n.Msg) {
	if p.LoadState == "not-found" {
		return model.CheckUnknown, i18n.F("unité introuvable")
	}
	msg := i18n.Raw(fmt.Sprintf("%s (%s)", p.ActiveState, p.SubState)) // états systemd
	switch p.ActiveState {
	case "active":
		return model.CheckOK, msg
	case "activating", "deactivating", "reloading", "refreshing":
		return model.CheckWarn, msg
	case "failed":
		return model.CheckCrit, i18n.Raw(fmt.Sprintf("failed (Result: %s)", p.Result))
	case "inactive":
		if p.Type == "oneshot" && (p.Result == "success" || p.Result == "") {
			return model.CheckOK, i18n.F("%s (%s), tâche ponctuelle terminée", p.ActiveState, p.SubState)
		}
		if !monitored {
			return model.CheckOK, msg // ancienne unité en échec, arrêtée proprement depuis
		}
		return model.CheckCrit, msg
	}
	return model.CheckUnknown, msg
}

// listFailed rend les unités en échec : sortie JSON de systemctl si elle est connue
// (systemd ≥ 246 environ), sinon lecture de la sortie texte.
func listFailed(ctx context.Context) ([]string, error) {
	ctx, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "systemctl", "list-units", "--state=failed", "--all", "--no-legend", "--no-pager", "--plain", "--output=json").Output()
	if err == nil {
		var rows []struct {
			Unit string `json:"unit"`
		}
		if json.Unmarshal(out, &rows) == nil {
			names := make([]string, 0, len(rows))
			for _, r := range rows {
				names = append(names, r.Unit)
			}
			sort.Strings(names)
			return names, nil
		}
	}
	out, err = exec.CommandContext(ctx, "systemctl", "list-units", "--state=failed", "--all", "--no-legend", "--no-pager", "--plain").Output()
	if err != nil {
		return nil, fmt.Errorf("systemctl list-units : %w", err)
	}
	var names []string
	sc := bufio.NewScanner(strings.NewReader(string(out)))
	for sc.Scan() {
		f := strings.Fields(sc.Text())
		if len(f) > 0 && (f[0] == "●" || f[0] == "*") {
			f = f[1:]
		}
		if len(f) > 0 {
			names = append(names, f[0])
		}
	}
	sort.Strings(names)
	return names, nil
}

// show décrit les unités demandées ; les blocs de `systemctl show` sortent dans l'ordre
// des arguments, séparés par une ligne vide.
func show(ctx context.Context, units []string) (map[string]unitProps, error) {
	out := map[string]unitProps{}
	if len(units) == 0 {
		return out, nil
	}
	ctx, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()
	args := append([]string{"show", "--no-pager", "--property=Id,LoadState,ActiveState,SubState,Result,Type", "--"}, units...)
	data, err := exec.CommandContext(ctx, "systemctl", args...).Output()
	if err != nil && len(data) == 0 {
		return nil, fmt.Errorf("systemctl show : %w", err)
	}
	blocks := strings.Split(strings.TrimSpace(string(data)), "\n\n")
	for i, b := range blocks {
		if i >= len(units) {
			break
		}
		var p unitProps
		for _, line := range strings.Split(b, "\n") {
			k, v, ok := strings.Cut(line, "=")
			if !ok {
				continue
			}
			switch k {
			case "Id":
				p.ID = v
			case "LoadState":
				p.LoadState = v
			case "ActiveState":
				p.ActiveState = v
			case "SubState":
				p.SubState = v
			case "Result":
				p.Result = v
			case "Type":
				p.Type = v
			}
		}
		out[units[i]] = p
	}
	return out, nil
}
