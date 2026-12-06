// Package agentlog écrit le journal de l'agent lui-même : sur stderr sous Linux
// (journald le récupère via systemd), dans C:\ProgramData\Hypha\agent.log quand
// l'agent tourne en service Windows (pas de console).
package agentlog

import (
	"context"
	"io"
	"log/slog"
	"os"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

// New crée le journal de l'agent, dans la langue d'i18n.Lang() (lue à chaque ligne : le journal d'un
// service est ouvert avant la lecture de la conf). En français la sortie est celle du handler texte de
// slog, durées exceptées (« 14 min », pas « 14m0s »).
func New(w io.Writer, debug bool) *slog.Logger {
	level := slog.LevelInfo
	if debug {
		level = slog.LevelDebug
	}
	return slog.New(&langHandler{inner: slog.NewTextHandler(w, &slog.HandlerOptions{Level: level})})
}

// langHandler traduit ce qui part dans le journal : le message (constante) et les noms d'attributs par la
// clé de leur gabarit (cmd/i18n-gabarits les relève), une erreur par FromErr, un i18n.Msg par In, une
// durée par Duree. Un texte sans traduction reste en français.
type langHandler struct{ inner slog.Handler }

func (h *langHandler) Enabled(ctx context.Context, l slog.Level) bool { return h.inner.Enabled(ctx, l) }

func (h *langHandler) Handle(ctx context.Context, r slog.Record) error {
	lang := i18n.Lang()
	out := slog.NewRecord(r.Time, r.Level, i18n.Lit(r.Message, lang), r.PC)
	r.Attrs(func(a slog.Attr) bool {
		out.AddAttrs(trAttr(a, lang))
		return true
	})
	return h.inner.Handle(ctx, out)
}

// WithAttrs traduit tout de suite, dans la langue du moment.
func (h *langHandler) WithAttrs(attrs []slog.Attr) slog.Handler {
	lang := i18n.Lang()
	tr := make([]slog.Attr, len(attrs))
	for i, a := range attrs {
		tr[i] = trAttr(a, lang)
	}
	return &langHandler{inner: h.inner.WithAttrs(tr)}
}

func (h *langHandler) WithGroup(name string) slog.Handler {
	return &langHandler{inner: h.inner.WithGroup(i18n.Lit(name, i18n.Lang()))}
}

func trAttr(a slog.Attr, lang string) slog.Attr {
	a.Key = i18n.Lit(a.Key, lang)
	a.Value = trValue(a.Value, lang)
	return a
}

func trValue(v slog.Value, lang string) slog.Value {
	v = v.Resolve()
	switch v.Kind() {
	case slog.KindDuration:
		return slog.StringValue(i18n.Duree(v.Duration(), lang))
	case slog.KindGroup:
		g := v.Group()
		tr := make([]slog.Attr, len(g))
		for i, a := range g {
			tr[i] = trAttr(a, lang)
		}
		return slog.GroupValue(tr...)
	case slog.KindAny:
		switch x := v.Any().(type) {
		case i18n.Msg:
			return slog.StringValue(x.In(lang))
		case error:
			return slog.StringValue(i18n.FromErr(x).In(lang))
		}
	}
	return v
}

// RotatingFile est un fichier journal à rotation simple : au-delà de max octets,
// le fichier devient <nom>.1 (l'ancien .1 est écrasé). Deux fichiers au plus.
type RotatingFile struct {
	mu   sync.Mutex
	path string
	max  int64
	f    *os.File
	size int64
}

// OpenRotating ouvre (ou crée) le fichier en ajout.
func OpenRotating(path string, max int64) (*RotatingFile, error) {
	r := &RotatingFile{path: path, max: max}
	if err := r.open(); err != nil {
		return nil, err
	}
	return r, nil
}

func (r *RotatingFile) open() error {
	f, err := os.OpenFile(r.path, os.O_CREATE|os.O_WRONLY|os.O_APPEND, 0o600)
	if err != nil {
		return err
	}
	fi, err := f.Stat()
	if err != nil {
		f.Close()
		return err
	}
	r.f, r.size = f, fi.Size()
	return nil
}

// Write ajoute une ligne, en tournant le fichier si besoin.
func (r *RotatingFile) Write(p []byte) (int, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	if r.size+int64(len(p)) > r.max {
		r.f.Close()
		os.Remove(r.path + ".1")
		os.Rename(r.path, r.path+".1")
		if err := r.open(); err != nil {
			return 0, err
		}
	}
	n, err := r.f.Write(p)
	r.size += int64(n)
	return n, err
}

// Close ferme le fichier.
func (r *RotatingFile) Close() error {
	r.mu.Lock()
	defer r.mu.Unlock()
	return r.f.Close()
}

// Limiter laisse passer un message par clé et par période : une erreur qui se répète
// à chaque cycle ne doit pas remplir le journal (contrat § 3 : « une fois par minute »).
type Limiter struct {
	mu    sync.Mutex
	every time.Duration
	last  map[string]time.Time
}

// NewLimiter crée un limiteur.
func NewLimiter(every time.Duration) *Limiter {
	return &Limiter{every: every, last: map[string]time.Time{}}
}

// Allow dit si le message de cette clé peut être écrit maintenant.
func (l *Limiter) Allow(key string) bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	now := time.Now()
	if t, ok := l.last[key]; ok && now.Sub(t) < l.every {
		return false
	}
	l.last[key] = now
	return true
}
