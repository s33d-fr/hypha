package actions

import (
	"context"
	"fmt"
	"runtime"
	"strings"
	"time"
)

// Vérifications faites sur la machine, sur l'état réel de l'unité (docs/CONTRAT-04.md § 55). Elles ne
// dépendent ni du serveur, ni du texte d'un modèle :
//   - reset_failed (toujours) : l'échec ne s'oublie que si plus rien ne relancera l'unité. L'échec d'une
//     tâche encore programmée reste visible. Sur accord permanent, une unité transitoire ne s'oublie que si
//     elle a atteint sa durée limite : l'échec d'un contrôle ponctuel est parfois son résultat ;
//   - restart_service parti sur un accord permanent, sans clic humain : un service en échec seulement,
//     jamais une tâche ponctuelle ni programmée (la relancer la rejouerait hors de son heure).

// unitFacts : propriétés d'une unité systemd (remplacée dans les tests).
var unitFacts = platformUnitFacts

const factsTimeout = 10 * time.Second

func gone(f map[string]string) bool {
	return f["LoadState"] == "masked" || f["LoadState"] == "not-found" || strings.HasPrefix(f["UnitFileState"], "masked")
}

// guard rend le motif d'un refus, ou "".
func guard(ctx context.Context, a Action, unit string) string {
	auto := a.Grant > 0
	if a.Kind != "reset_failed" && !auto {
		return ""
	}
	if runtime.GOOS != "linux" {
		return fmt.Sprintf("geste %s sur accord permanent : vérification impossible sur ce système", a.Kind)
	}
	ctx, cancel := context.WithTimeout(ctx, factsTimeout)
	defer cancel()
	f, err := unitFacts(ctx, unit)
	if err != nil {
		return fmt.Sprintf("état de %s illisible (%v) : geste refusé", unit, err)
	}
	if f["ActiveState"] != "failed" {
		return fmt.Sprintf("%s n'est pas en échec (état %s) : rien à faire", unit, f["ActiveState"])
	}
	switch a.Kind {
	case "reset_failed":
		if !strings.HasSuffix(unit, ".service") && !strings.HasSuffix(unit, ".timer") {
			return fmt.Sprintf("%s : seuls un service ou une minuterie s'oublient", unit)
		}
		if gone(f) {
			return ""
		}
		if f["Transient"] == "yes" && f["TriggeredBy"] == "" {
			if auto && f["Result"] != "timeout" {
				return fmt.Sprintf("%s est un lancement ponctuel terminé en échec (%s) : à lire par un humain", unit, f["Result"])
			}
			return ""
		}
		if triggers := strings.Fields(f["Triggers"]); strings.HasSuffix(unit, ".timer") && len(triggers) > 0 {
			for _, u := range triggers {
				tf, err := unitFacts(ctx, u)
				if err != nil || !gone(tf) {
					return fmt.Sprintf("%s déclenche encore %s : son échec reste visible", unit, u)
				}
			}
			return ""
		}
		return fmt.Sprintf("%s peut encore tourner (unité installée) : son échec reste visible", unit)
	case "restart_service":
		switch {
		case !strings.HasSuffix(unit, ".service"):
			return fmt.Sprintf("%s : seul un service se relance sur accord permanent", unit)
		case gone(f):
			return fmt.Sprintf("%s est masquée ou absente : pas de relance", unit)
		case f["TriggeredBy"] != "":
			return fmt.Sprintf("%s est lancée par %s : jamais rejouée hors de son heure", unit, f["TriggeredBy"])
		case f["Type"] == "oneshot":
			return fmt.Sprintf("%s est une tâche ponctuelle : jamais rejouée sans un humain", unit)
		}
		return ""
	}
	return fmt.Sprintf("geste %s interdit sur accord permanent", a.Kind)
}
