// Package status tient l'état des collecteurs et les dernières erreurs, envoyés avec
// l'inventaire (host.status, contrat § 3.1) et affichés par `hypha-agent status`.
package status

import (
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

const maxErrors = 10

// Registry est partagé par tous les collecteurs.
type Registry struct {
	mu         sync.Mutex
	collectors map[string]string
	phrases    map[string]i18n.Msg // forme traduisible des états en phrase (SetMsg), pour status.json
	errors     []string
	errMsgs    []i18n.Msg // les mêmes lignes, traduisibles
	lastErr    map[string]string
}

// New crée un registre vide.
func New() *Registry {
	return &Registry{collectors: map[string]string{}, phrases: map[string]i18n.Msg{}, lastErr: map[string]string{}}
}

// Set fixe l'état d'un collecteur : "ok", "disabled", "absent", ou une phrase d'erreur.
func (r *Registry) Set(collector, state string) {
	r.mu.Lock()
	r.collectors[collector] = state
	delete(r.phrases, collector)
	r.mu.Unlock()
}

// SetMsg fixe l'état d'un collecteur par une phrase : son français part au serveur comme avec Set (le
// serveur lit ces états), sa forme traduisible ne sert qu'à status.json, dans la langue de l'agent.
func (r *Registry) SetMsg(collector string, m i18n.Msg) {
	r.mu.Lock()
	r.collectors[collector] = m.String()
	r.phrases[collector] = m
	r.mu.Unlock()
}

// Error note une erreur ; la même erreur répétée par le même collecteur n'est gardée
// qu'une fois (sinon elle chasserait les autres de la liste).
func (r *Registry) Error(collector string, err error) {
	if err == nil {
		return
	}
	msg := err.Error()
	r.mu.Lock()
	defer r.mu.Unlock()
	if r.lastErr[collector] == msg {
		return
	}
	r.lastErr[collector] = msg
	line := i18n.F("%s %s : %v", time.Now().UTC().Format(time.RFC3339), collector, err)
	r.errors = append(r.errors, line.String())
	r.errMsgs = append(r.errMsgs, line)
	if len(r.errors) > maxErrors {
		r.errors = r.errors[len(r.errors)-maxErrors:]
		r.errMsgs = r.errMsgs[len(r.errMsgs)-maxErrors:]
	}
}

// Clear oublie la dernière erreur d'un collecteur rétabli (une rechute sera de nouveau notée).
func (r *Registry) Clear(collector string) {
	r.mu.Lock()
	delete(r.lastErr, collector)
	r.mu.Unlock()
}

// Local rend les états et les erreurs pour status.json, dans la langue de l'agent ; ce que le serveur
// reçoit (Snapshot) reste en français.
func (r *Registry) Local(lang string) (map[string]string, []string) {
	r.mu.Lock()
	defer r.mu.Unlock()
	c := make(map[string]string, len(r.collectors))
	for k, v := range r.collectors {
		if m, ok := r.phrases[k]; ok {
			v = m.In(lang)
		}
		c[k] = v
	}
	e := make([]string, len(r.errMsgs))
	for i, m := range r.errMsgs {
		e[i] = m.In(lang)
	}
	return c, e
}

// Snapshot rend une copie pour l'envoi.
func (r *Registry) Snapshot() model.HostStatus {
	r.mu.Lock()
	defer r.mu.Unlock()
	c := make(map[string]string, len(r.collectors))
	for k, v := range r.collectors {
		c[k] = v
	}
	e := make([]string, len(r.errors))
	copy(e, r.errors)
	return model.HostStatus{Collectors: c, Errors: e}
}
