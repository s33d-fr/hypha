package agent

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"os"
	"runtime"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/actions"
	"s33d.fr/hypha/agent/internal/cmdb"
	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
	"s33d.fr/hypha/agent/internal/sender"
	"s33d.fr/hypha/agent/internal/snmp"
	"s33d.fr/hypha/agent/internal/synthetics"
	"s33d.fr/hypha/agent/internal/update"
	"s33d.fr/hypha/agent/internal/winsvc"
)

// ErrRestart : l'agent s'est arrêté pour laisser place à un nouveau binaire (§ 27).
var ErrRestart = i18n.Errorf("relance après mise à jour")

// controlResponse : réponse de GET /api/v1/agent/control (§ 27).
type controlResponse struct {
	ServerTime    int64             `json:"server_time"`
	TargetVersion *string           `json:"target_version"`
	Actions       []actions.Action  `json:"actions"`
	Synthetics    []synthetics.Test `json:"synthetics"`
	// Revue A2 : clé d'approbation de l'organisation (absente d'un serveur 0.15.x).
	SigningKey *actions.SigningKey `json:"signing_key"`
	// Revue A4 : secret propre de l'agent, livré une seule fois (absent sinon).
	AgentSecret string `json:"agent_secret"`
}

// agentSecretFile : secret propre de l'agent dans son dossier d'état (0600, ou SYSTEM et
// Administrateurs seuls sous Windows).
const agentSecretFile = "agent_secret"

// loadAgentSecret relit le secret propre gardé, présenté ensuite sur toutes les requêtes.
func (a *Agent) loadAgentSecret() {
	if s, err := a.store.ReadText(agentSecretFile); err == nil && s != "" {
		a.sender.SetAgentSecret(s)
	}
}

// adoptAgentSecret garde le secret reçu, puis seulement le présente : un secret qu'on ne saurait
// pas relire après une relance verrouillerait l'agent dehors une fois confirmé par le serveur.
func (a *Agent) adoptAgentSecret(s string) {
	s = strings.TrimSpace(s)
	if s == "" || len(s) > 200 || strings.ContainsAny(s, " \t\r\n") {
		return
	}
	if err := a.store.WriteSecret(agentSecretFile, []byte(s+"\n")); err != nil {
		a.log.Error("secret propre reçu mais non gardé : non présenté (nouveau secret au prochain contact)", "err", err)
		return
	}
	a.sender.SetAgentSecret(s)
	a.log.Info("identité propre de l'agent reçue et gardée dans le dossier d'état", "fichier", a.store.Path(agentSecretFile))
}

// updateOffReason : motif qui interdit la mise à jour automatique ici (vide sinon).
func updateOffReason(opt Options) string {
	switch {
	case opt.DryRun:
		return i18n.F("mise à jour impossible en --dry-run").String()
	case os.Getenv("HOST_PROC") != "" || fileExists("/.dockerenv"):
		return i18n.F("agent en conteneur : mettre à jour l'image (registre-vm.s33d.fr/hypha/agent)").String()
	case runtime.GOOS == "windows" && !winsvc.IsService():
		return i18n.F("agent lancé hors du service Windows : mise à jour par le service seulement").String()
	}
	if _, err := update.AssetName(runtime.GOOS, runtime.GOARCH); err != nil {
		return i18n.FromErr(err).String()
	}
	if _, err := update.EmbeddedPublicKey(); err != nil {
		return i18n.FromErr(err).String()
	}
	return ""
}

func fileExists(p string) bool {
	_, err := os.Stat(p)
	return err == nil
}

// setupV04 prépare les composants de la 0.4.0 : mise à jour signée, actions, synthétiques,
// SNMP, inventaire.
func (a *Agent) setupV04() error {
	cfg := a.cfg
	a.loadAgentSecret()
	a.updateOff = updateOffReason(a.opt)
	tr, err := sender.NewTransport(cfg.Proxy, cfg.TLSSkipVerify, cfg.TLSPin)
	if err != nil {
		return err
	}
	a.updater = update.New(update.Options{
		BaseURL: cfg.URL, Transport: tr, StateDir: config.StateDir(), Version: a.opt.Version,
		ConfigPath: cfg.Path, Enabled: cfg.AutoUpdate, Disabled: a.updateOff, Log: a.log,
		OnStatus: a.onUpdateStatus,
	})
	deps := actions.Deps{Report: a.reportAction, CheckService: a.checkServiceNow, Restart: a.requestRestart, UpdateOff: a.updateOff,
		AgentID: a.agentID}
	if a.updateOff == "" {
		deps.Update = a.updater.Prepare
	}
	a.actions = actions.New(cfg.Actions, a.store, a.log, deps)
	switch {
	case !cfg.Actions.Enabled:
		a.status.Set("actions", "disabled")
	default:
		a.status.Set("actions", "ok")
	}
	if cfg.Synthetics.Enabled && cfg.Control.Enabled {
		a.synth = synthetics.New(a.hostname, cfg.Synthetics.MaxConcurrent, func(r []model.SyntheticResult) {
			a.sender.Post(sender.RouteSynthetics, map[string]any{"results": r}, nil)
		}, func(s string) { a.status.Set("synthetics", s) }, a.log)
		a.synth.SetAllowLinkLocal(cfg.Synthetics.AllowLinkLocal)
		a.status.Set("synthetics", "ok")
	} else {
		a.status.Set("synthetics", "disabled")
	}
	if cfg.SNMP.Enabled && (len(cfg.SNMP.Devices) > 0 || cfg.SNMP.Traps.Enabled) {
		a.snmp = snmp.New(cfg.SNMP, snmp.Options{
			AgentID: a.agentID, AgentVersion: a.opt.Version, Hostname: a.hostname, Tags: cfg.Tags,
			Store: a.store, Log: a.log,
			Post:      func(route string, fields map[string]any) { a.sender.Post(route, fields, nil) },
			SetStatus: func(s string) { a.status.Set("snmp", s) },
		})
		a.status.Set("snmp", "ok")
	} else {
		a.status.Set("snmp", "disabled")
	}
	if cfg.Inventory.Enabled {
		a.inventory = cmdb.New(cfg.Inventory, a.store, a.updates, func(fields map[string]any) {
			a.sender.Post(sender.RouteInventory, fields, nil)
		}, func(s string) { a.status.Set("inventory", s) }, a.log)
		a.status.Set("inventory", "ok")
	} else {
		a.status.Set("inventory", "disabled")
	}
	if !cfg.Control.Enabled {
		a.status.Set("control", "disabled")
	}
	return nil
}

// startV04 lance les boucles de la 0.4.0.
func (a *Agent) startV04(ctx context.Context, every func(string, time.Duration, time.Duration, func(context.Context, time.Time)), goRun func(func())) {
	if a.cfg.Control.Enabled && !a.opt.DryRun {
		every("control", 5*time.Second, a.cfg.Control.Interval.D(), a.controlCycle)
	}
	goRun(func() { a.actions.Run(ctx) })
	if a.synth != nil {
		goRun(func() { a.synth.Run(ctx) })
	}
	if a.snmp != nil {
		goRun(func() { a.snmp.Run(ctx) })
		if a.cfg.SNMP.Traps.Enabled {
			goRun(func() {
				a.status.Set("snmp_traps", "ok")
				if err := a.snmp.ListenTraps(ctx); err != nil {
					a.status.SetMsg("snmp_traps", i18n.F("erreur : %v", err))
					a.log.Warn("réception des traps SNMP impossible", "adresse", a.cfg.SNMP.Traps.Listen, "err", err)
				}
			})
		}
	}
	if a.inventory != nil {
		goRun(func() { a.inventory.Run(ctx) })
	}
}

// capabilities : ce que l'agent accepte de faire (host.capabilities, § 27).
func (a *Agent) capabilities() *model.Capabilities {
	c := &model.Capabilities{
		Actions:      a.actions.Capabilities(),
		Synthetics:   a.synth != nil,
		AutoUpdate:   a.cfg.AutoUpdate && a.updateOff == "" && a.cfg.Control.Enabled,
		Integrations: append(a.integr.Active(), a.capabilitiesV05()...),
	}
	if !a.cfg.Control.Enabled {
		c.Actions.Enabled, c.Actions.Kinds, c.Actions.Scripts = false, []string{}, []string{}
	}
	if a.snmp != nil {
		c.SNMPDevices = a.snmp.Count()
	}
	return c
}

func (a *Agent) onUpdateStatus(model.UpdateStatus) {
	// L'état de mise à jour se suit en direct : inventaire envoyé aussitôt.
	go a.safe("host", func() { a.hostCycle(context.Background(), time.Now()) })
}

// requestRestart arrête l'agent proprement ; main relance le nouveau binaire.
func (a *Agent) requestRestart() {
	if a.restart.CompareAndSwap(false, true) {
		a.log.Info("arrêt pour relance sur la nouvelle version")
		if a.cancelRun != nil {
			a.cancelRun()
		}
	}
}

// controlCycle : GET /api/v1/agent/control ; actions, synthétiques et version cible (§ 27).
func (a *Agent) controlCycle(ctx context.Context, now time.Time) {
	if now.Before(a.controlPause) {
		return
	}
	cctx, cancel := context.WithTimeout(ctx, 20*time.Second)
	defer cancel()
	code, body, err := a.sender.Do(cctx, http.MethodGet, sender.RouteControl, nil)
	switch {
	case err != nil:
		a.controlFail(now, i18n.F("erreur : %v", err).String(), time.Duration(min(a.controlFails+1, 10))*30*time.Second)
		return
	case code == http.StatusNotFound:
		a.controlFail(now, "absent : serveur sans canal de contrôle (antérieur à la 0.4.0)", 10*time.Minute)
		return
	case code == http.StatusForbidden && strings.Contains(string(body), "agent_secret"):
		a.controlFail(now, i18n.F("erreur : HTTP 403 (identité de l'agent refusée : secret absent ou faux ; Réglages › Agents › Réinitialiser l'identité si l'agent a perdu son dossier d'état)").String(), 5*time.Minute)
		return
	case code == http.StatusUnauthorized || code == http.StatusForbidden:
		a.controlFail(now, i18n.F("erreur : HTTP %d (clé refusée)", code).String(), 5*time.Minute)
		return
	case code/100 != 2:
		a.controlFail(now, i18n.F("erreur : HTTP %d", code).String(), time.Duration(min(a.controlFails+1, 10))*30*time.Second)
		return
	}
	var r controlResponse
	if err := json.Unmarshal(body, &r); err != nil {
		a.controlFail(now, i18n.F("erreur : réponse illisible : %v", err).String(), time.Minute)
		return
	}
	a.controlFails = 0
	a.status.Set("control", "ok")
	a.status.Clear("control")
	if r.AgentSecret != "" {
		a.adoptAgentSecret(r.AgentSecret)
	}
	if len(r.Actions) > 0 || r.SigningKey != nil {
		a.actions.Submit(r.Actions, r.ServerTime, r.SigningKey)
	}
	if a.synth != nil {
		a.synth.Update(r.Synthetics)
	} else if len(r.Synthetics) > 0 && a.limiter.Allow("synthetics-off") {
		a.log.Warn("tests synthétiques reçus mais synthetics.enabled est faux : ignorés", "tests", len(r.Synthetics))
	}
	if r.TargetVersion != nil {
		a.updater.Want(ctx, *r.TargetVersion, a.requestRestart)
	}
}

func (a *Agent) controlFail(now time.Time, state string, pause time.Duration) {
	a.controlFails++
	a.controlPause = now.Add(pause)
	a.status.Set("control", state)
	a.collectorError("control", errors.New(state))
}

// reportAction envoie le compte rendu d'une action, avec trois essais ; un compte rendu final
// qui ne passe pas part par le tampon disque.
func (a *Agent) reportAction(ctx context.Context, id int64, r actions.Result) {
	body := func() map[string]any {
		return map[string]any{"status": r.Status, "exit_code": r.ExitCode, "output": r.Output}
	}
	route := sender.RouteActionResult(id)
	for _, wait := range []time.Duration{0, 2 * time.Second, 10 * time.Second} {
		if wait > 0 {
			t := time.NewTimer(wait)
			select {
			case <-ctx.Done():
				t.Stop()
			case <-t.C:
			}
			if ctx.Err() != nil {
				break
			}
		}
		rctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
		code, _, err := a.sender.Do(rctx, http.MethodPost, route, body())
		cancel()
		if err == nil && code/100 == 2 {
			return
		}
		if err == nil && code >= 400 && code < 500 && code != http.StatusTooManyRequests {
			a.log.Warn("compte rendu d'action refusé par le serveur", "id", id, "statut", code)
			return
		}
	}
	if r.Status != actions.StatusRunning {
		a.sender.Post(route, body(), nil)
	}
}

// checkServiceNow envoie aussitôt le contrôle de l'unité touchée par une action.
func (a *Agent) checkServiceNow(ctx context.Context, name string) {
	if cs := a.checks.CheckService(ctx, name, a.tags); len(cs) > 0 {
		a.sender.Post(sender.RouteChecks, map[string]any{"checks": cs}, nil)
	}
}
