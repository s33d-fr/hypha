// Command i18n-tables rassemble les tables du serveur (server/hypha/agent_i18n/<xx>.json) dans
// internal/i18n/tables.json.gz : gzip de {"fr": {clé: gabarit}, "en": {…}, …}, clés triées, sortie
// identique d'un lancement à l'autre. L'agent les embarque pour traduire son journal et sa ligne de
// commande ; relancer après chaque changement des tables.
//
//	go run ./cmd/i18n-tables [dossier des tables] [fichier de sortie]
//
// Par défaut : ../server/hypha/agent_i18n et internal/i18n/tables.json.gz (depuis le dossier agent/).
package main

import (
	"bytes"
	"compress/gzip"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	dir := filepath.Join("..", "server", "hypha", "agent_i18n")
	out := filepath.Join("internal", "i18n", "tables.json.gz")
	if len(os.Args) > 1 {
		dir = os.Args[1]
	}
	if len(os.Args) > 2 {
		out = os.Args[2]
	}
	fichiers, err := filepath.Glob(filepath.Join(dir, "*.json"))
	if err != nil {
		return err
	}
	if len(fichiers) == 0 {
		return fmt.Errorf("aucune table dans %s", dir)
	}
	all := map[string]map[string]string{}
	for _, f := range fichiers {
		b, err := os.ReadFile(f)
		if err != nil {
			return err
		}
		var t map[string]string
		if err := json.Unmarshal(b, &t); err != nil {
			return fmt.Errorf("%s : %w", f, err)
		}
		all[strings.TrimSuffix(filepath.Base(f), ".json")] = t
	}
	js, err := json.Marshal(all) // clés d'objet triées par encoding/json
	if err != nil {
		return err
	}
	var buf bytes.Buffer
	zw, err := gzip.NewWriterLevel(&buf, gzip.BestCompression)
	if err != nil {
		return err
	}
	if _, err := zw.Write(js); err != nil {
		return err
	}
	if err := zw.Close(); err != nil {
		return err
	}
	if err := os.WriteFile(out, buf.Bytes(), 0o644); err != nil {
		return err
	}
	fmt.Printf("%s : %d langues, %d octets (%d avant compression)\n", out, len(all), buf.Len(), len(js))
	return nil
}
