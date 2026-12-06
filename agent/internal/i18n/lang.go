package i18n

import (
	"strings"
	"sync/atomic"
)

// Langs : les langues des tables (server/hypha/agent_i18n/<xx>.json), le français d'abord.
var Langs = []string{"fr", "en", "de", "es", "it", "pt", "pl", "el", "ar", "zh", "nl", "sv", "nb", "cs",
	"hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko"}

// Normalize rend le code de langue en minuscules, sans espaces ; ok faux s'il n'est pas dans Langs.
func Normalize(lang string) (string, bool) {
	lang = strings.ToLower(strings.TrimSpace(lang))
	for _, l := range Langs {
		if l == lang {
			return lang, true
		}
	}
	return "", false
}

var courante atomic.Value // string

// SetLang fixe la langue des textes locaux (journal, ligne de commande) ; un code inconnu est ignoré.
// Jamais la locale du système : les journaux des serveurs existants restent en français.
func SetLang(lang string) {
	if l, ok := Normalize(lang); ok {
		courante.Store(l)
	}
}

// Lang rend la langue des textes locaux (fr tant que SetLang n'a rien posé).
func Lang() string {
	if l, ok := courante.Load().(string); ok {
		return l
	}
	return "fr"
}
