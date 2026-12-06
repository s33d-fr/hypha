package i18n

import (
	_ "embed"
	"encoding/json"
	"strconv"
	"strings"
	"sync"
	"time"
)

// Unités de durée par langue (CLDR) : même fichier que server/hypha/durees_i18n.json.
//
//go:embed durees.json
var dureesJSON []byte

type dureeLangue struct {
	Dec string            `json:"dec"`
	Sep string            `json:"sep"`
	U   map[string]string `json:"u"`
}

var (
	dureesOnce  sync.Once
	dureesTable map[string]dureeLangue
)

func dureesDe(lang string) dureeLangue {
	dureesOnce.Do(func() {
		if err := json.Unmarshal(dureesJSON, &dureesTable); err != nil {
			panic("i18n : durees.json illisible : " + err.Error())
		}
	})
	if t, ok := dureesTable[lang]; ok {
		return t
	}
	return dureesTable["fr"]
}

const (
	nsS  = int64(time.Second)
	nsM  = 60 * nsS
	nsH  = 60 * nsM
	nsMS = int64(time.Millisecond)
)

type partieDuree struct{ unite, valeur string }

// Duree écrit une durée dans les unités de la langue : heures et minutes, minutes et secondes, secondes
// au dixième, millisecondes. Même règle, mêmes arrondis (entiers, en nanosecondes) que duree() de
// server/hypha/agent_i18n.py ; testdata/durees_cas.json en porte les cas communs.
func Duree(d time.Duration, lang string) string {
	t := dureesDe(lang)
	u, dec := t.U, t.Dec
	ns := int64(d)
	var parts []partieDuree
	switch {
	case ns >= nsH:
		h, reste := ns/nsH, ns%nsH
		m := (reste + nsM/2) / nsM
		if m == 60 {
			h, m = h+1, 0
		}
		parts = append(parts, partieDuree{u["h"], strconv.FormatInt(h, 10)})
		if m != 0 {
			parts = append(parts, partieDuree{u["min"], strconv.FormatInt(m, 10)})
		}
	case ns >= nsM:
		m, reste := ns/nsM, ns%nsM
		s := (reste + nsS/2) / nsS
		if s == 60 {
			m, s = m+1, 0
		}
		if m == 60 {
			parts = append(parts, partieDuree{u["h"], "1"})
		} else {
			parts = append(parts, partieDuree{u["min"], strconv.FormatInt(m, 10)})
			if s != 0 {
				parts = append(parts, partieDuree{u["s"], strconv.FormatInt(s, 10)})
			}
		}
	case ns >= nsS:
		x := (ns + nsS/20) / (nsS / 10)
		if x >= 600 {
			parts = append(parts, partieDuree{u["min"], "1"})
		} else {
			parts = append(parts, partieDuree{u["s"], decimal(x, 10, dec)})
		}
	case ns >= nsMS:
		x := (ns + nsMS/20) / (nsMS / 10)
		if x >= 10000 {
			parts = append(parts, partieDuree{u["s"], "1"})
		} else {
			parts = append(parts, partieDuree{u["ms"], decimal(x, 10, dec)})
		}
	case ns > 0:
		parts = append(parts, partieDuree{u["ms"], decimal((ns+500)/1000, 1000, dec)})
	default:
		parts = append(parts, partieDuree{u["s"], "0"})
	}
	out := make([]string, len(parts))
	for i, p := range parts {
		out[i] = strings.ReplaceAll(p.unite, "{0}", p.valeur)
	}
	return strings.Join(out, t.Sep)
}

// decimal écrit n/scale (scale = 10 ou 1000) avec ses décimales utiles, séparées par dec.
func decimal(n, scale int64, dec string) string {
	ent, reste := n/scale, n%scale
	if reste == 0 {
		return strconv.FormatInt(ent, 10)
	}
	frac := strconv.FormatInt(reste, 10)
	if w := len(strconv.FormatInt(scale, 10)) - 1; len(frac) < w {
		frac = strings.Repeat("0", w-len(frac)) + frac
	}
	return strconv.FormatInt(ent, 10) + dec + strings.TrimRight(frac, "0")
}
