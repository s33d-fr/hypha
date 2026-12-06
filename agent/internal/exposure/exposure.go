// Package exposure suit ce qu'un hôte ou une box ouvre au réseau, par rapport à une référence
// acceptée (0.17.0).
//
// Chaque portée (« listeners », « box-freebox ») garde dans le dossier d'état un fichier
// exposition-<portée>.json : la référence acceptée et le dernier relevé. Au premier relevé (ou si
// le fichier a disparu), la référence est posée sur ce qui est vu, et le relevé le dit en entier
// (First) : rien de déjà ouvert ne passe sans être montré. Un élément vu hors référence reste
// « nouveau » tant qu'il est là et qu'il n'est pas accepté ; il cesse de l'être dès qu'il disparaît.
// « hypha-agent exposition accepter » pose le dernier relevé comme référence : l'agent relit le
// fichier dès que sa date change. En lecture seule (--dry-run), rien n'est écrit. Version : règles
// qui ont produit les clés ; une portée dont les règles changent porte ses fichiers anciens à la
// version courante (Migrate) au lieu de tout annoncer comme nouveau.
package exposure

import (
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/state"
)

// Item : un élément exposé. Key est stable (« tcp/22 », « redir:tcp/443>172.24.0.3:443 ») ;
// Label le décrit pour un humain (gardé en français dans le fichier d'état ; relu, il ne se traduit
// plus). Risky : réglage à risque en soi (zone exposée, UPnP…).
type Item struct {
	Key   string   `json:"key"`
	Label i18n.Msg `json:"label"`
	Risky bool     `json:"risky,omitempty"`
}

// File : contenu du fichier d'état d'une portée.
type File struct {
	Scope      string          `json:"scope"`
	Version    int             `json:"version,omitempty"`
	Accepted   map[string]Item `json:"accepted"`
	Observed   map[string]Item `json:"observed"`
	AcceptedAt int64           `json:"accepted_at"`
	ObservedAt int64           `json:"observed_at"`
}

// Result : ce que montre un relevé.
type Result struct {
	First   bool   // référence posée par ce relevé (premier relevé, ou état perdu)
	Current []Item // tout ce qui est exposé, trié
	New     []Item // exposé hors référence acceptée
	Added   []Item // apparu depuis le relevé précédent
	Removed []Item // disparu depuis le relevé précédent
}

// Tracker suit une portée.
type Tracker struct {
	store   *state.Store
	scope   string
	version int

	mu     sync.Mutex
	f      *File
	mtime  time.Time
	memory bool // lecture seule ou sans dossier d'état : référence gardée en mémoire
}

var scopeRe = regexp.MustCompile(`^[a-z0-9][a-z0-9_\-]{0,63}$`)

// FileName rend le nom du fichier d'état d'une portée.
func FileName(scope string) string { return "exposition-" + scope + ".json" }

// New prépare le suivi d'une portée ; store nil = référence en mémoire seule (essais).
func New(store *state.Store, scope string) *Tracker {
	if !scopeRe.MatchString(scope) {
		panic("exposure : portée invalide " + scope)
	}
	return &Tracker{store: store, scope: scope, memory: store == nil || store.ReadOnly}
}

// NewVersioned : comme New, pour une portée dont les clés suivent des règles numérotées ; une
// référence posée par ce suivi porte la version donnée.
func NewVersioned(store *state.Store, scope string, version int) *Tracker {
	t := New(store, scope)
	t.version = version
	return t
}

// Migrate porte une référence d'une version antérieure à celle du suivi : fn modifie Accepted et
// Observed en place, puis le fichier est écrit à la version du suivi. Sans référence (premier
// relevé à venir) ou déjà à jour : rien.
func (t *Tracker) Migrate(fn func(f *File)) error {
	t.mu.Lock()
	defer t.mu.Unlock()
	t.reload()
	if t.f == nil || t.f.Version >= t.version {
		return nil
	}
	if t.f.Accepted == nil {
		t.f.Accepted = map[string]Item{}
	}
	fn(t.f)
	t.f.Version = t.version
	return t.save()
}

// Update compare le relevé à la référence et garde le relevé.
func (t *Tracker) Update(now time.Time, items []Item) (Result, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	cur := map[string]Item{}
	for _, it := range items {
		cur[it.Key] = it
	}
	var res Result
	res.Current = sorted(cur)
	t.reload()
	if t.f == nil {
		t.f = &File{Scope: t.scope, Version: t.version, Accepted: cur, Observed: cur, AcceptedAt: now.Unix(), ObservedAt: now.Unix()}
		res.First = true
		return res, t.save()
	}
	for k, it := range cur {
		if _, ok := t.f.Accepted[k]; !ok {
			res.New = append(res.New, it)
		}
		if _, ok := t.f.Observed[k]; !ok {
			res.Added = append(res.Added, it)
		}
	}
	for k, it := range t.f.Observed {
		if _, ok := cur[k]; !ok {
			res.Removed = append(res.Removed, it)
		}
	}
	sortItems(res.New)
	sortItems(res.Added)
	sortItems(res.Removed)
	if len(res.Added) == 0 && len(res.Removed) == 0 && !labelsChanged(t.f.Observed, cur) {
		return res, nil
	}
	t.f.Observed, t.f.ObservedAt = cur, now.Unix()
	return res, t.save()
}

// reload relit le fichier s'il a changé (acceptation par la commande) ; garde la mémoire sinon.
func (t *Tracker) reload() {
	if t.memory {
		return
	}
	p := t.store.Path(FileName(t.scope))
	fi, err := os.Stat(p)
	if err != nil {
		if errors.Is(err, fs.ErrNotExist) {
			t.f, t.mtime = nil, time.Time{} // état perdu : nouvelle référence, annoncée
		}
		return
	}
	if t.f != nil && fi.ModTime().Equal(t.mtime) {
		return
	}
	var f File
	if err := t.store.ReadJSON(FileName(t.scope), &f); err != nil || f.Accepted == nil {
		t.f = nil
		return
	}
	if f.Observed == nil {
		f.Observed = map[string]Item{}
	}
	t.f, t.mtime = &f, fi.ModTime()
}

func (t *Tracker) save() error {
	if t.memory {
		return nil
	}
	if err := t.store.WriteJSON(FileName(t.scope), t.f); err != nil {
		return err
	}
	if fi, err := os.Stat(t.store.Path(FileName(t.scope))); err == nil {
		t.mtime = fi.ModTime()
	}
	return nil
}

func labelsChanged(a, b map[string]Item) bool {
	for k, it := range b {
		if o, ok := a[k]; !ok || o.Key != it.Key || o.Risky != it.Risky || o.Label.String() != it.Label.String() {
			return true
		}
	}
	return false
}

func sorted(m map[string]Item) []Item {
	out := make([]Item, 0, len(m))
	for _, it := range m {
		out = append(out, it)
	}
	sortItems(out)
	return out
}

func sortItems(l []Item) { sort.Slice(l, func(i, j int) bool { return l[i].Key < l[j].Key }) }

// Labels rend les libellés, au plus n (« … et 3 autres »).
func Labels(items []Item, n int) i18n.Msg {
	parts := make([]i18n.Msg, 0, min(len(items), n)+1)
	for i, it := range items {
		if i == n {
			parts = append(parts, i18n.F("et %d autre(s)", len(items)-n))
			break
		}
		parts = append(parts, it.Label)
	}
	return i18n.Join(parts, " ; ")
}

// ── Commande « hypha-agent exposition » ──────────────────────────────────────────────────────

// List rend les portées suivies dans un dossier d'état.
func List(dir string) ([]File, error) {
	paths, err := filepath.Glob(filepath.Join(dir, "exposition-*.json"))
	if err != nil {
		return nil, err
	}
	st := &state.Store{Dir: dir}
	var out []File
	for _, p := range paths {
		var f File
		if err := st.ReadJSON(filepath.Base(p), &f); err != nil {
			return nil, fmt.Errorf("%s : %w", p, err)
		}
		if f.Scope == "" {
			f.Scope = strings.TrimSuffix(strings.TrimPrefix(filepath.Base(p), "exposition-"), ".json")
		}
		out = append(out, f)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Scope < out[j].Scope })
	return out, nil
}

// Pending rend ce qui est vu hors référence dans une portée.
func (f File) Pending() []Item {
	var out []Item
	for k, it := range f.Observed {
		if _, ok := f.Accepted[k]; !ok {
			out = append(out, it)
		}
	}
	sortItems(out)
	return out
}

// Accept pose le dernier relevé d'une portée comme référence ; rend ce qui vient d'être accepté.
func Accept(dir, scope string, now time.Time) ([]Item, error) {
	if !scopeRe.MatchString(scope) {
		return nil, i18n.Errorf("portée invalide %q", scope)
	}
	st := &state.Store{Dir: dir}
	var f File
	if err := st.ReadJSON(FileName(scope), &f); err != nil {
		if errors.Is(err, fs.ErrNotExist) {
			return nil, i18n.Errorf("portée %q inconnue (aucun relevé dans %s)", scope, dir)
		}
		return nil, err
	}
	pending := f.Pending()
	f.Accepted, f.AcceptedAt = f.Observed, now.Unix()
	if f.Accepted == nil {
		f.Accepted = map[string]Item{}
	}
	return pending, st.WriteJSON(FileName(scope), f)
}
