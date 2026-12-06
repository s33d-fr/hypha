package main

import (
	"fmt"
	"io"
	"os"
	"strings"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
)

// Les textes que la ligne de commande montre passent par i18n.F (ou Errorf, FromErr) et se rendent dans la
// langue de i18n.Lang() : celle de la conf (clé language) ou de HYPHA_LANG, français par défaut. Restent
// tels quels, lus par des scripts : la sortie de « version », les codes de sortie, les noms de commandes,
// d'options et de clés de conf, tout JSON.

// txt rend un texte dans la langue courante.
func txt(m i18n.Msg) string { return m.In(i18n.Lang()) }

// say écrit un texte et un retour à la ligne.
func say(w io.Writer, m i18n.Msg) { fmt.Fprintln(w, txt(m)) }

// colonne : largeur des intitulés de « status » et de « check-config », avant « : ».
const colonne = 15

// largeur compte les colonnes du terminal : deux pour un caractère chinois, japonais ou coréen.
func largeur(s string) int {
	n := 0
	for _, r := range s {
		n++
		if r >= 0x1100 && (r <= 0x115F || (r >= 0x2E80 && r <= 0xA4CF && r != 0x303F) || (r >= 0xAC00 && r <= 0xD7A3) ||
			(r >= 0xF900 && r <= 0xFAFF) || (r >= 0xFE30 && r <= 0xFE4F) || (r >= 0xFF00 && r <= 0xFF60) ||
			(r >= 0xFFE0 && r <= 0xFFE6) || (r >= 0x20000 && r <= 0x3FFFD)) {
			n++
		}
	}
	return n
}

func intitule(label i18n.Msg) string {
	s := txt(label)
	switch n := largeur(s); {
	case n < colonne:
		return s + strings.Repeat(" ", colonne-n)
	case n > colonne:
		return s + " "
	}
	return s
}

// row écrit « intitulé : valeur », l'intitulé complété à la colonne.
func row(label, value i18n.Msg) { fmt.Fprintf(os.Stdout, "%s: %s\n", intitule(label), txt(value)) }

// head écrit « intitulé : » seul, au-dessus d'une liste.
func head(label i18n.Msg) { fmt.Fprintf(os.Stdout, "%s:\n", intitule(label)) }

// langueDeLaConf pose la langue de la conf (HYPHA_LANG l'a déjà remplacée dans cfg.Language).
func langueDeLaConf(language string) { i18n.SetLang(language) }

// langueSansEchec pose la langue de la conf quand elle se lit (HYPHA_LANG reste prioritaire : elle est déjà
// dans cfg.Language) ; une conf illisible ou invalide laisse la langue de HYPHA_LANG, ou le français.
func langueSansEchec(path string) {
	defer func() { _ = recover() }()
	if cfg, err := config.Load(path); err == nil {
		langueDeLaConf(cfg.Language)
	}
}
