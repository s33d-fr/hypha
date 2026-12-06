package i18n

import (
	"bytes"
	"compress/gzip"
	_ "embed"
	"encoding/json"
	"io"
	"regexp"
	"sync"
)

// Tables des gabarits : gzip de {"fr": {clé: gabarit}, "en": {…}, …}, copie de
// server/hypha/agent_i18n/*.json faite par cmd/i18n-tables.
//
//go:embed tables.json.gz
var tablesGz []byte

var (
	tablesOnce sync.Once
	tablesMap  map[string]map[string]string
)

func tables() map[string]map[string]string {
	tablesOnce.Do(func() {
		tablesMap = map[string]map[string]string{}
		zr, err := gzip.NewReader(bytes.NewReader(tablesGz))
		if err != nil {
			return
		}
		raw, err := io.ReadAll(zr)
		if err != nil {
			return
		}
		if json.Unmarshal(raw, &tablesMap) != nil || tablesMap == nil {
			tablesMap = map[string]map[string]string{}
		}
	})
	return tablesMap
}

// Table rend la table d'une langue (nil si inconnue). À ne pas modifier.
func Table(lang string) map[string]string { return tables()[lang] }

var place = regexp.MustCompile(`\{(\d+)\}`)

// Lit traduit un texte littéral du journal (message, nom d'attribut) : le gabarit est le texte lui-même,
// `%` traité comme le fait Template ; sans traduction, le texte reste tel quel.
func Lit(text, lang string) string {
	if lang == "" || lang == "fr" {
		return text
	}
	if t, ok := Table(lang)[LitKey(text)]; ok {
		return t
	}
	return text
}

// LitKey est la clé du gabarit d'un message de journal ou d'un nom d'attribut.
func LitKey(text string) string {
	tpl, ok := Template(text)
	if !ok {
		tpl = text
	}
	return Key(tpl)
}
