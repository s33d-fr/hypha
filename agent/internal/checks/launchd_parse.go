package checks

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"strconv"
	"strings"

	"s33d.fr/hypha/agent/internal/model"
)

// Lecture de launchd (macOS), sans contrainte de construction : les tests tournent partout.

// launchJob : une ligne de « launchctl list » (domaine system, lu par root).
type launchJob struct {
	PID    int // 0 : aucun processus
	Status int // dernier code de sortie ; négatif : signal reçu
}

// parseLaunchctlList lit « PID<TAB>Status<TAB>Label » ; « - » : pas de processus, ou pas de sortie.
func parseLaunchctlList(out []byte) map[string]launchJob {
	jobs := map[string]launchJob{}
	sc := bufio.NewScanner(bytes.NewReader(out))
	for sc.Scan() {
		f := strings.Split(sc.Text(), "\t")
		if len(f) != 3 || f[0] == "PID" {
			continue
		}
		var j launchJob
		if f[0] != "-" {
			pid, err := strconv.Atoi(f[0])
			if err != nil {
				continue
			}
			j.PID = pid
		}
		if f[1] != "-" {
			j.Status, _ = strconv.Atoi(f[1])
		}
		jobs[strings.TrimSpace(f[2])] = j
	}
	return jobs
}

// keepAliveAlways : KeepAlive du plist (« plutil -extract KeepAlive json ») vaut le booléen vrai.
// Un dictionnaire de conditions (SuccessfulExit, PathState…) ne promet pas un processus permanent.
func keepAliveAlways(out []byte) bool {
	var v any
	if json.Unmarshal(bytes.TrimSpace(out), &v) != nil {
		return false
	}
	b, ok := v.(bool)
	return ok && b
}

// exitText : « code 1 », « signal 9 » (statut négatif de launchctl).
func exitText(status int) string {
	if status < 0 {
		return fmt.Sprintf("signal %d", -status)
	}
	return fmt.Sprintf("code %d", status)
}

// jobState décrit un démon : état court (événements) et contrôle.
//   - chargé avec un processus → OK ;
//   - KeepAlive sans processus depuis misses relevés : CRIT dès le deuxième (le premier peut tomber
//     dans l'intervalle de relance), rien au premier (ok faux) ;
//   - sans KeepAlive (à la demande, à intervalle, sur un chemin) : OK au repos, CRIT si sa dernière
//     sortie est en erreur et qu'il est suivi ; un démon non suivi n'est jamais signalé pour ça ;
//   - non chargé : CRIT s'il est suivi (il devrait tourner), sinon rien.
func jobState(j launchJob, loaded, keepAlive, monitored bool, misses int) (state string, status int, msg string, ok bool) {
	switch {
	case !loaded:
		if !monitored {
			return "", 0, "", false
		}
		return "absent", model.CheckCrit, "non chargé dans launchd", true
	case j.PID > 0:
		return "running", model.CheckOK, fmt.Sprintf("en marche (pid %d)", j.PID), true
	case keepAlive:
		if misses < 2 {
			return "", 0, "", false
		}
		return "stopped", model.CheckCrit, fmt.Sprintf("arrêté alors que KeepAlive le veut en marche (dernière sortie : %s)", exitText(j.Status)), true
	case j.Status != 0:
		if !monitored {
			return "", 0, "", false
		}
		return "failed", model.CheckCrit, fmt.Sprintf("dernière exécution en erreur (%s)", exitText(j.Status)), true
	}
	if !monitored {
		return "", 0, "", false
	}
	return "idle", model.CheckOK, "au repos, dernière exécution sans erreur", true
}
