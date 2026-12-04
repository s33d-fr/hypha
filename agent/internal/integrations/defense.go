package integrations

import (
	"runtime"

	"s33d.fr/hypha/agent/internal/config"
)

// defenseIntegrations (0.17.0) : une intégration par box déclarée, puis la défense de l'hôte
// (ports en écoute, échecs d'authentification, sondages web).
func defenseIntegrations(cfg config.IntegrationsConfig, d Deps) []integration {
	var out []integration
	for _, b := range cfg.Boxes {
		out = append(out, withTags(newBox(b, d), b.Tags))
	}
	def := cfg.Defense
	if def.Listeners.Enabled {
		out = append(out, newListeners(def.Listeners, d))
	}
	// macOS : sshd écrit dans le journal unifié, que l'agent ne lit pas ; aucun contrôle plutôt
	// qu'un « 0 échec » tiré d'une source jamais lue.
	if def.Auth.Enabled && runtime.GOOS != "darwin" {
		out = append(out, newAuthWatch(def.Auth, d))
	}
	if def.Web.Enabled != "false" {
		out = append(out, newWebWatch(def.Web, d))
	}
	return out
}
