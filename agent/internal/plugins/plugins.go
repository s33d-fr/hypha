package plugins

import (
	"bytes"
	"context"
	"errors"
	"log/slog"
	"math/rand/v2"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"strings"
	"sync"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

const (
	maxStdout     = 64 << 10 // certains greffons écrivent bien plus que les 8 Kio habituels
	maxStderr     = 4 << 10
	maxConcurrent = 4 // greffons lancés en même temps au plus
	maxMessage    = 3500
)

// Options : ce que le lanceur demande à l'agent.
type Options struct {
	Tags      model.TagFunc
	Post      func(series []model.Series, checks []model.Check)
	SetStatus func(name, state string)
	Log       *slog.Logger
	// ConfigFiles : fichiers de conf qui déclarent des greffons (propriétaire vérifié).
	ConfigFiles []string
}

// Check : un greffon déclaré.
type Check struct {
	cfg  config.PluginCheck
	o    Options
	sem  chan struct{}
	deny i18n.Msg // motif de refus calculé au démarrage (conf modifiable par un autre compte)

	mu    sync.Mutex
	state string
}

// Manager fait tourner les greffons.
type Manager struct {
	list []*Check
}

// New prépare les greffons ; si un fichier de conf qui en déclare n'est pas sûr, aucun de ses
// greffons ne sera lancé (état d'erreur et contrôle UNKNOWN qui le disent).
func New(cfgs []config.PluginCheck, o Options) *Manager {
	var deny i18n.Msg
	for _, f := range o.ConfigFiles {
		if why := unsafeConfig(f); !why.IsZero() {
			deny = why
			break
		}
	}
	sem := make(chan struct{}, maxConcurrent)
	m := &Manager{}
	for _, c := range cfgs {
		m.list = append(m.list, &Check{cfg: c, o: o, sem: sem, deny: deny})
	}
	return m
}

// Len rend le nombre de greffons.
func (m *Manager) Len() int { return len(m.list) }

func (c *Check) name() string { return "plugin:" + c.cfg.Name }

func (c *Check) setState(s string) {
	c.mu.Lock()
	c.state = s
	c.mu.Unlock()
	if c.o.SetStatus != nil {
		c.o.SetStatus(c.name(), s)
	}
}

func (c *Check) tags(kv ...string) map[string]string {
	base := []string{"plugin", c.cfg.Name}
	for _, k := range model.SortedKeys(c.cfg.Tags) {
		base = append(base, k, c.cfg.Tags[k])
	}
	return c.o.Tags(append(base, kv...)...)
}

// Resolve trouve l'exécutable : chemin absolu tel quel, simple nom cherché dans les dossiers
// de greffons connus (jamais dans le PATH, qu'un autre compte pourrait détourner).
func Resolve(name string) (string, error) {
	if filepath.IsAbs(name) {
		return name, nil
	}
	if runtime.GOOS == "windows" || strings.ContainsAny(name, `/\`) {
		return "", i18n.Errorf("%s : chemin absolu attendu", name)
	}
	for _, d := range config.PluginDirs {
		p := filepath.Join(d, name)
		if fi, err := os.Stat(p); err == nil && fi.Mode().IsRegular() {
			return p, nil
		}
	}
	return "", i18n.Errorf("greffon %s introuvable : indiquer son chemin absolu", name)
}

// limited garde le début d'une sortie et compte le reste.
type limited struct {
	b       bytes.Buffer
	max     int
	dropped int
}

func (l *limited) Write(p []byte) (int, error) {
	n := min(max(l.max-l.b.Len(), 0), len(p))
	l.b.Write(p[:n])
	l.dropped += len(p) - n
	return len(p), nil
}

// Result : résultat d'un lancement.
type Result struct {
	Status   int
	Output   string
	Stderr   string
	Duration time.Duration
	Err      string   // le greffon n'a pas pu tourner (introuvable, refusé, délai)
	Cause    i18n.Msg // Err sous forme traduisible
	Dropped  int      // octets de sortie jetés au-delà de la limite
}

// failure : le greffon n'a pas tourné.
func failure(status int, cause i18n.Msg) Result {
	return Result{Status: status, Err: cause.String(), Cause: cause}
}

// reason : la raison de l'échec en texte traduisible ; un Result sans Cause n'a que son Err.
func (r Result) reason() i18n.Msg {
	if !r.Cause.IsZero() {
		return r.Cause
	}
	return i18n.Raw(r.Err)
}

func (c *Check) env() []string {
	var env []string
	if runtime.GOOS == "windows" {
		for _, kv := range os.Environ() {
			if !strings.HasPrefix(strings.ToUpper(kv), "HYPHA_") {
				env = append(env, kv)
			}
		}
	} else {
		env = []string{"PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LANG=C", "LC_ALL=C", "HOME=/tmp"}
	}
	for _, k := range model.SortedKeys(c.cfg.Env) {
		env = append(env, k+"="+c.cfg.Env[k])
	}
	return env
}

// Exec lance le greffon une fois.
func (c *Check) Exec(ctx context.Context) Result {
	if !c.deny.IsZero() {
		return failure(model.CheckUnknown, c.deny)
	}
	exe, err := Resolve(c.cfg.Command[0])
	if err != nil {
		return failure(model.CheckUnknown, i18n.FromErr(err))
	}
	if why := unsafeExecutable(exe); !why.IsZero() {
		return failure(model.CheckUnknown, why)
	}
	ctx, cancel := context.WithTimeout(ctx, c.cfg.Timeout.D())
	defer cancel()
	cmd := exec.CommandContext(ctx, exe, c.cfg.Command[1:]...)
	cmd.Env = c.env()
	cmd.Dir = os.TempDir()
	if err := prepareCmd(cmd, c.cfg.User); err != nil {
		return failure(model.CheckUnknown, i18n.FromErr(err))
	}
	cmd.WaitDelay = 2 * time.Second
	stdout, stderr := &limited{max: maxStdout}, &limited{max: maxStderr}
	cmd.Stdout, cmd.Stderr = stdout, stderr
	start := time.Now()
	err = cmd.Run()
	r := Result{Output: strings.ToValidUTF8(stdout.b.String(), ""), Stderr: strings.ToValidUTF8(stderr.b.String(), ""),
		Duration: time.Since(start)}
	var ee *exec.ExitError
	switch {
	case ctx.Err() == context.DeadlineExceeded:
		r = r.with(failure(model.CheckCrit, i18n.F("délai de %s dépassé : greffon arrêté", c.cfg.Timeout.D())))
	case err == nil:
		r.Status = model.CheckOK
	case errors.As(err, &ee) && ee.ExitCode() >= 0:
		switch code := ee.ExitCode(); code {
		case 1, 2, 3:
			r.Status = code
		default:
			r.Status = model.CheckUnknown // code hors convention (0 à 3) : UNKNOWN
		}
	default:
		r = r.with(failure(model.CheckUnknown, i18n.FromErr(err)))
	}
	r.Dropped = stdout.dropped
	return r
}

// with reprend le statut et la raison d'un échec en gardant la sortie déjà lue.
func (r Result) with(f Result) Result {
	r.Status, r.Err, r.Cause = f.Status, f.Err, f.Cause
	return r
}

var spaceRe = regexp.MustCompile(`\s+`)

// Measure traduit un résultat en contrôle et en séries.
func (c *Check) Measure(r Result, now time.Time) ([]model.Series, model.Check) {
	ts := model.Ms(now)
	text, long, perf := SplitOutput(r.Output)
	msg := i18n.Raw(text) // sortie du greffon
	switch {
	case r.Err != "":
		msg = r.reason()
		if text != "" {
			msg = i18n.Join([]i18n.Msg{msg, i18n.Raw(text)}, " ; ")
		}
	case msg.String() == "" && strings.TrimSpace(r.Stderr) != "":
		msg = i18n.F("(aucune sortie) %s", strings.TrimSpace(r.Stderr))
	case msg.String() == "":
		msg = i18n.F("(aucune sortie)")
	}
	var more []i18n.Msg
	if long != "" {
		more = append(more, i18n.Raw(long))
	}
	if r.Dropped > 0 {
		more = append(more, i18n.F("[sortie coupée : %d octets de plus]", r.Dropped))
	}
	if len(more) > 0 {
		msg = i18n.Join(append([]i18n.Msg{msg}, more...), "\n")
	}
	check := model.Check{TS: ts, Name: "plugin.check", Status: r.Status, Message: msg.Truncate(maxMessage), Tags: c.tags()}
	var series []model.Series
	add := func(name, unit string, v float64, kv ...string) {
		series = append(series, model.Series{Metric: name, Type: model.TypeGauge, Unit: unit, Tags: c.tags(kv...),
			Points: []model.Point{{TS: ts, Value: v}}})
	}
	if r.Duration > 0 {
		add("plugin.duration", "second", r.Duration.Seconds())
	}
	if r.Err == "" && c.cfg.PerfdataOn() {
		seen := map[string]bool{}
		for _, p := range ParsePerfdata(perf) {
			label := model.Truncate(spaceRe.ReplaceAllString(strings.TrimSpace(p.Label), " "), model.MaxTagValue)
			if label == "" || seen[label] || len(seen) >= 100 {
				continue
			}
			seen[label] = true
			v, unit := Normalize(p.Value, p.UOM)
			add("plugin.perfdata", unit, v, "perf_label", label)
			for _, b := range []struct {
				suffix string
				v      *float64
			}{{".warn", p.Warn}, {".crit", p.Crit}, {".min", p.Min}, {".max", p.Max}} {
				if b.v != nil {
					x, _ := Normalize(*b.v, p.UOM)
					add("plugin.perfdata"+b.suffix, unit, x, "perf_label", label)
				}
			}
		}
	}
	return series, check
}

func (c *Check) once(ctx context.Context, now time.Time) {
	defer func() {
		if r := recover(); r != nil {
			c.setState(i18n.F("erreur : panique : %v", r).String())
		}
	}()
	select {
	case c.sem <- struct{}{}:
	case <-ctx.Done():
		return
	}
	r := c.Exec(ctx)
	<-c.sem
	if ctx.Err() != nil && r.Err != "" {
		return // arrêt de l'agent pendant le lancement : rien à rendre
	}
	series, check := c.Measure(r, now)
	switch {
	case r.Err != "":
		c.setState(i18n.F("erreur : %s", r.Err).String())
	default:
		c.setState("ok")
	}
	c.o.Post(series, []model.Check{check})
}

func (c *Check) run(ctx context.Context) {
	every := c.cfg.Interval.D()
	t := time.NewTimer(time.Duration(rand.Int64N(int64(min(every, 30*time.Second)))))
	defer t.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case now := <-t.C:
			c.once(ctx, now)
			next := every - time.Since(now)
			if next < time.Second {
				next = time.Second
			}
			t.Reset(next)
		}
	}
}

// Run fait tourner les greffons jusqu'à l'arrêt (4 lancés en même temps au plus).
func (m *Manager) Run(ctx context.Context) {
	var wg sync.WaitGroup
	for _, c := range m.list {
		if !c.deny.IsZero() {
			c.setState(i18n.F("erreur : %s", c.deny.String()).String())
			if c.o.Log != nil {
				c.o.Log.Warn("greffon refusé", "greffon", c.cfg.Name, "motif", c.deny.String())
			}
		} else {
			c.setState("ok")
		}
		wg.Add(1)
		go func(c *Check) {
			defer wg.Done()
			c.run(ctx)
		}(c)
	}
	wg.Wait()
}

// Once lance chaque greffon une fois (run --once).
func (m *Manager) Once(ctx context.Context) {
	var wg sync.WaitGroup
	for _, c := range m.list {
		wg.Add(1)
		go func(c *Check) {
			defer wg.Done()
			c.once(ctx, time.Now())
		}(c)
	}
	wg.Wait()
}

// Active : greffons en service (capacités de l'agent).
func (m *Manager) Active() []string {
	var out []string
	for _, c := range m.list {
		c.mu.Lock()
		st := c.state
		c.mu.Unlock()
		if st != "" && st != "disabled" {
			out = append(out, c.name())
		}
	}
	return out
}
