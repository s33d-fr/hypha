package checks

import (
	"slices"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/model"
)

// Un contrôle qui reste OK ne repart que toutes les RepeatEvery (contrat § 3.4).
//
// Seul l'état OK est retenu. Le serveur tient pour rétabli un groupe en défaut qu'aucun contrôle
// récent ne cite plus alors que son hôte émet encore : espacer un défaut fermerait l'alerte.
// Le message ne compte pas : « prochain passage dans 42 min » change à chaque cycle.
const (
	// RepeatEvery tient deux fois dans la fenêtre des moniteurs de contrôle (300 s au moins côté
	// serveur) : un envoi perdu ne laisse pas de trou.
	RepeatEvery = 2 * time.Minute

	repeatSlack  = 5 * time.Second // gigue des boucles : un cycle de 60 s repart bien au deuxième
	repeatForget = 30 * time.Minute
)

type repeated struct {
	status int
	sent   time.Time
	seen   time.Time
}

// Repeats retient le dernier état envoyé de chaque contrôle.
type Repeats struct {
	mu    sync.Mutex
	last  map[string]*repeated
	swept time.Time
}

// NewRepeats rend une mémoire vide : tout contrôle part à sa première vue.
func NewRepeats() *Repeats { return &Repeats{last: map[string]*repeated{}} }

// Filter rend les contrôles à envoyer maintenant et les note comme envoyés. owner distingue les
// machines pour lesquelles l'agent parle (équipement SNMP, ressource d'un connecteur).
func (r *Repeats) Filter(now time.Time, owner string, cs []model.Check) []model.Check {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.sweep(now)
	out := make([]model.Check, 0, len(cs))
	for _, c := range cs {
		k := repeatKey(owner, c)
		p := r.last[k]
		if p == nil {
			r.last[k] = &repeated{status: c.Status, sent: now, seen: now}
			out = append(out, c)
			continue
		}
		p.seen = now
		age := now.Sub(p.sent)
		if c.Status == model.CheckOK && p.status == model.CheckOK && age >= 0 && age < RepeatEvery-repeatSlack {
			continue
		}
		p.status, p.sent = c.Status, now
		out = append(out, c)
	}
	return out
}

// Note retient un envoi fait sans attendre (effet d'un geste) : le retour à OK qui suit partira.
func (r *Repeats) Note(now time.Time, owner string, cs []model.Check) {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, c := range cs {
		r.last[repeatKey(owner, c)] = &repeated{status: c.Status, sent: now, seen: now}
	}
}

// sweep oublie les contrôles disparus (unité retirée, volume démonté).
func (r *Repeats) sweep(now time.Time) {
	if now.Sub(r.swept) < repeatForget {
		return
	}
	r.swept = now
	for k, p := range r.last {
		if now.Sub(p.seen) >= repeatForget {
			delete(r.last, k)
		}
	}
}

func repeatKey(owner string, c model.Check) string {
	names := make([]string, 0, len(c.Tags))
	for k := range c.Tags {
		names = append(names, k)
	}
	slices.Sort(names)
	var b strings.Builder
	b.WriteString(owner)
	b.WriteByte(0)
	b.WriteString(c.Name)
	for _, k := range names {
		b.WriteByte(0)
		b.WriteString(k)
		b.WriteByte(1)
		b.WriteString(c.Tags[k])
	}
	return b.String()
}
