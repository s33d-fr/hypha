package integrations

import "s33d.fr/hypha/agent/internal/config"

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
	if def.Auth.Enabled {
		out = append(out, newAuthWatch(def.Auth, d))
	}
	if def.Web.Enabled != "false" {
		out = append(out, newWebWatch(def.Web, d))
	}
	return out
}
