// Command i18n-gabarits relève les gabarits des textes traduisibles de l'agent (appels i18n.F et
// i18n.Errorf) et les écrit en JSON, {clé: gabarit français}, pour les tables du serveur
// (server/hypha/agent_i18n/fr.json, que deploy/i18n-agent.py fusionne sans jamais retirer une clé).
//
//	go run ./cmd/i18n-gabarits [racine du module] [places.json] > gabarits.json
//
// places.json, si donné, reçoit {clé: [expression Go de chaque place]} : indices pour la traduction
// (deploy/i18n-agent.py traduire … places.json).
//
// Code 1 si un format n'est pas une chaîne littérale (ou une somme de littéraux), s'il contient déjà
// une place {n}, ou si son gabarit n'est pas analysable.
package main

import (
	"encoding/json"
	"fmt"
	"os"

	"s33d.fr/hypha/agent/internal/i18n/gabarits"
)

func main() {
	root := "."
	if len(os.Args) > 1 {
		root = os.Args[1]
	}
	tpls, errs := gabarits.Extract(root)
	for _, e := range errs {
		fmt.Fprintln(os.Stderr, e)
	}
	flat, places := map[string]string{}, map[string][]string{}
	for k, g := range tpls {
		flat[k] = g.Tpl
		places[k] = g.Args
	}
	if len(os.Args) > 2 {
		b, _ := json.MarshalIndent(places, "", " ")
		if err := os.WriteFile(os.Args[2], append(b, '\n'), 0o644); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
	}
	out, _ := json.MarshalIndent(flat, "", " ")
	os.Stdout.Write(append(out, '\n'))
	if len(errs) > 0 {
		os.Exit(1)
	}
}
