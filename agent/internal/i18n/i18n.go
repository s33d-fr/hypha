// Package i18n porte les textes que l'agent montre à l'utilisateur (messages des contrôles, titres et
// textes des événements) sous une forme que le serveur rend dans la langue de l'interface.
//
// Un texte part toujours en français, comme avant ; à côté, sa forme traduisible : la clé de son
// gabarit et ses valeurs. Le gabarit est le format français où chaque verbe devient {0}, {1}… ; la clé
// est faite des 12 premiers chiffres hexadécimaux de son SHA-256. Les valeurs sont mises en forme par
// l'agent avec leur verbe (nombres, durées, noms) et restent telles quelles, sauf une valeur Msg (ou une
// erreur faite par Errorf), rendue à son tour dans la langue.
//
// Le format de F et d'Errorf est d'un type non exporté : seule une constante passe, ce qui permet
// d'extraire tous les gabarits du code (cmd/i18n-gabarits) et de vérifier qu'ils ont leur traduction.
package i18n

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"strconv"
	"strings"
	"unicode/utf8"
)

// MaxWire borne la forme traduisible d'un texte ; au-delà, seul le français part.
const MaxWire = 8192

type format string

// Msg est un texte destiné à l'utilisateur. La valeur zéro est le texte vide.
type Msg struct {
	fr   string
	key  string // clé du gabarit ; vide pour un texte brut ou une liste
	args []Msg
	sep  string // séparateur d'une liste (Join)
	list bool
}

// F met en forme un texte français à partir d'un format constant, comme fmt.Sprintf.
func F(f format, args ...any) Msg {
	segs, tpl, n, ok := parse(string(f))
	if !ok || n != len(args) {
		return Raw(fmt.Sprintf(string(f), args...))
	}
	m := Msg{key: Key(tpl), args: make([]Msg, len(args))}
	var b strings.Builder
	for _, seg := range segs {
		if seg.arg < 0 {
			b.WriteString(seg.text)
			continue
		}
		v := value(seg.text, args[seg.arg])
		m.args[seg.arg] = v
		b.WriteString(v.fr)
	}
	m.fr = b.String()
	return m
}

// Raw est un texte qui ne se traduit pas : nom, sortie d'un outil tiers, erreur d'une bibliothèque.
func Raw(s string) Msg { return Msg{fr: s} }

// Todo marque un texte français pas encore converti ; il part comme Raw.
func Todo(s string) Msg { return Msg{fr: s} }

// Join assemble des textes avec un séparateur (« ; », « , »), comme strings.Join.
func Join(items []Msg, sep string) Msg {
	frs := make([]string, len(items))
	keyed := false
	for i, it := range items {
		frs[i] = it.fr
		keyed = keyed || it.translatable()
	}
	if !keyed {
		return Raw(strings.Join(frs, sep))
	}
	return Msg{fr: strings.Join(frs, sep), args: append([]Msg(nil), items...), sep: sep, list: true}
}

// Strings fait une liste de textes bruts (noms d'hôtes, de services…).
func Strings(items []string) []Msg {
	out := make([]Msg, len(items))
	for i, s := range items {
		out[i] = Raw(s)
	}
	return out
}

// String rend le texte en français.
func (m Msg) String() string { return m.fr }

// IsZero dit si le texte est vide.
func (m Msg) IsZero() bool { return m.fr == "" && !m.translatable() }

// Truncate coupe le texte à n octets au plus ; coupé, il ne se traduit plus.
func (m Msg) Truncate(n int) Msg {
	if len(m.fr) <= n {
		return m
	}
	return Raw(truncate(m.fr, n))
}

func (m Msg) translatable() bool { return m.key != "" || m.list }

// Wire rend la forme traduisible : {"k": clé, "a": [valeurs]}, {"j": séparateur, "a": [textes]},
// une valeur brute étant une chaîne. Nil pour un texte brut ou une forme trop grande.
func (m Msg) Wire() json.RawMessage {
	if !m.translatable() {
		return nil
	}
	b, err := json.Marshal(m.wire())
	if err != nil || len(b) > MaxWire {
		return nil
	}
	return b
}

func (m Msg) wire() any {
	if !m.translatable() {
		return m.fr
	}
	a := make([]any, len(m.args))
	for i, x := range m.args {
		a[i] = x.wire()
	}
	if m.list {
		return map[string]any{"j": m.sep, "a": a}
	}
	if len(a) == 0 {
		return map[string]any{"k": m.key}
	}
	return map[string]any{"k": m.key, "a": a}
}

// MarshalJSON écrit le français : un Msg dans une structure JSON reste une chaîne.
func (m Msg) MarshalJSON() ([]byte, error) { return json.Marshal(m.fr) }

// UnmarshalJSON lit une chaîne comme texte brut.
func (m *Msg) UnmarshalJSON(b []byte) error {
	var s string
	if err := json.Unmarshal(b, &s); err != nil {
		return err
	}
	*m = Raw(s)
	return nil
}

// Error est une erreur dont le texte se traduit.
type Error struct {
	msg     Msg
	wrapped []error
}

func (e *Error) Error() string   { return e.msg.fr }
func (e *Error) Unwrap() []error { return e.wrapped }

// Msg rend le texte de l'erreur.
func (e *Error) Msg() Msg { return e.msg }

// Errorf fait une erreur comme fmt.Errorf (%w compris), dont le texte se traduit.
func Errorf(f format, args ...any) error {
	segs, _, n, ok := parse(string(f))
	var wrapped []error
	if ok && n == len(args) {
		for _, seg := range segs {
			if seg.arg < 0 || !strings.HasSuffix(seg.text, "w") {
				continue
			}
			if err, isErr := args[seg.arg].(error); isErr && err != nil {
				wrapped = append(wrapped, err)
			}
		}
	}
	return &Error{msg: F(f, args...), wrapped: wrapped}
}

// FromErr rend le texte d'une erreur : traduisible si elle vient d'Errorf, brut sinon. Une erreur
// d'Errorf enrobée par un préfixe sans traduction (fmt.Errorf("dsn : %w", err)) garde sa forme,
// précédée du préfixe brut.
func FromErr(err error) Msg {
	if err == nil {
		return Msg{}
	}
	if e, ok := err.(*Error); ok {
		return e.msg
	}
	s := err.Error()
	var in *Error
	if errors.As(err, &in) && in.msg.translatable() && strings.HasSuffix(s, in.msg.fr) {
		if len(s) == len(in.msg.fr) {
			return in.msg
		}
		return Join([]Msg{Raw(s[:len(s)-len(in.msg.fr)]), in.msg}, "")
	}
	return Raw(s)
}

// Key est la clé d'un gabarit.
func Key(tpl string) string {
	h := sha256.Sum256([]byte(tpl))
	return hex.EncodeToString(h[:6])
}

// Template rend le gabarit d'un format (verbes remplacés par {0}, {1}…), ok faux si le format a un
// verbe que l'agent n'emploie pas pour ses textes (* ou index explicite).
func Template(f string) (string, bool) {
	_, tpl, _, ok := parse(f)
	return tpl, ok
}

// value met une valeur en forme selon son verbe ; un Msg ou une erreur restent traduisibles.
func value(verb string, arg any) Msg {
	simple := verb == "%s" || verb == "%v" || verb == "%w"
	switch x := arg.(type) {
	case Msg:
		if simple {
			return x
		}
		arg = x.fr
	case error:
		if simple && x != nil {
			return FromErr(x)
		}
	}
	if strings.HasSuffix(verb, "w") {
		verb = verb[:len(verb)-1] + "v"
	}
	return Raw(fmt.Sprintf(verb, arg))
}

// segment : morceau de texte (arg < 0) ou place d'une valeur (arg = rang, text = verbe).
type segment struct {
	text string
	arg  int
}

// parse découpe un format en morceaux ; rend aussi le gabarit et le nombre de verbes.
func parse(f string) ([]segment, string, int, bool) {
	var segs []segment
	var tpl, lit strings.Builder
	n := 0
	flush := func() {
		if lit.Len() > 0 {
			segs = append(segs, segment{text: lit.String(), arg: -1})
			lit.Reset()
		}
	}
	for i := 0; i < len(f); i++ {
		c := f[i]
		if c != '%' {
			lit.WriteByte(c)
			tpl.WriteByte(c)
			continue
		}
		if i+1 < len(f) && f[i+1] == '%' {
			lit.WriteByte('%')
			tpl.WriteByte('%')
			i++
			continue
		}
		j := i + 1
		for j < len(f) && strings.IndexByte("+-# 0", f[j]) >= 0 {
			j++
		}
		for j < len(f) && f[j] >= '0' && f[j] <= '9' {
			j++
		}
		if j < len(f) && f[j] == '.' {
			j++
			for j < len(f) && f[j] >= '0' && f[j] <= '9' {
				j++
			}
		}
		if j >= len(f) || !isVerb(f[j]) {
			return nil, "", 0, false
		}
		flush()
		segs = append(segs, segment{text: f[i : j+1], arg: n})
		tpl.WriteString("{" + strconv.Itoa(n) + "}")
		n++
		i = j
	}
	flush()
	return segs, tpl.String(), n, true
}

func isVerb(c byte) bool { return strings.IndexByte("vsdqxXfFeEgGtTcbouUw", c) >= 0 }

func truncate(s string, n int) string {
	if len(s) <= n {
		return s
	}
	for n > 0 && !utf8.RuneStart(s[n]) {
		n--
	}
	return s[:n]
}
