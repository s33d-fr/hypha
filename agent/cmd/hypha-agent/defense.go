package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/exposure"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/integrations"
)

// cmdExposition : « hypha-agent exposition [liste] » montre, pour chaque portée suivie (ports de
// l'hôte, chaque box), ce qui est ouvert et ce qui ne l'est pas encore dans la référence acceptée ;
// « hypha-agent exposition accepter [portée…] » pose le dernier relevé comme référence (toutes les
// portées si aucune n'est nommée). L'agent en marche relit la référence au relevé suivant.
func cmdExposition(args []string) int {
	dir := config.StateDir()
	sub := "liste"
	if len(args) > 0 {
		sub, args = args[0], args[1:]
	}
	files, err := exposure.List(dir)
	if err != nil {
		say(os.Stderr, i18n.F("lecture de %s : %v", dir, err))
		return 1
	}
	switch sub {
	case "liste", "list":
		if len(files) == 0 {
			say(os.Stdout, i18n.F("aucune portée suivie dans %s (l'agent n'a encore fait aucun relevé)", dir))
			return 0
		}
		for _, f := range files {
			pending := f.Pending()
			say(os.Stdout, i18n.F("%s : %d élément(s) ouvert(s), %d hors de la référence (relevé du %s, référence du %s)", f.Scope,
				len(f.Observed), len(pending), time.Unix(f.ObservedAt, 0).Format("02/01/2006 15:04"),
				time.Unix(f.AcceptedAt, 0).Format("02/01/2006 15:04")))
			for _, k := range sortedKeys(f.Observed) {
				mark := "  "
				if _, ok := f.Accepted[k]; !ok {
					mark = "+ "
				}
				fmt.Printf("  %s%s\n", mark, f.Observed[k].Label)
			}
		}
		say(os.Stdout, i18n.F("« + » : hors de la référence acceptée ; « hypha-agent exposition accepter <portée> » l'accepte."))
		return 0
	case "accepter", "accept":
		scopes := args
		if len(scopes) == 0 {
			for _, f := range files {
				scopes = append(scopes, f.Scope)
			}
		}
		if len(scopes) == 0 {
			say(os.Stderr, i18n.F("aucune portée à accepter"))
			return 1
		}
		code := 0
		for _, s := range scopes {
			acc, err := exposure.Accept(dir, s, time.Now())
			if err != nil {
				say(os.Stderr, i18n.F("%s : %v", s, err))
				code = 1
				continue
			}
			if len(acc) == 0 {
				say(os.Stdout, i18n.F("%s : rien de nouveau, référence reposée sur le dernier relevé", s))
				continue
			}
			say(os.Stdout, i18n.F("%s : accepté(s) :", s))
			for _, it := range acc {
				fmt.Printf("  %s\n", it.Label)
			}
		}
		return code
	default:
		say(os.Stderr, i18n.F("exposition : sous-commande inconnue %q (liste, accepter)", sub))
		return 2
	}
}

func sortedKeys(m map[string]exposure.Item) []string {
	out := make([]string, 0, len(m))
	for k := range m {
		out = append(out, k)
	}
	for i := 1; i < len(out); i++ {
		for j := i; j > 0 && out[j] < out[j-1]; j-- {
			out[j], out[j-1] = out[j-1], out[j]
		}
	}
	return out
}

// cmdFreeboxAuthorize : « hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie F »
// demande un jeton d'application à la Freebox (validation sur la box) et l'écrit dans F (600).
func cmdFreeboxAuthorize(args []string) int {
	fs := flag.NewFlagSet("freebox-autoriser", flag.ContinueOnError)
	rawURL := fs.String("url", "https://mafreebox.freebox.fr", txt(i18n.F("adresse de la Freebox sur le réseau local")))
	appID := fs.String("app-id", "fr.s33d.hypha", txt(i18n.F("identifiant de l'application demandée")))
	out := fs.String("sortie", filepath.Join(filepath.Dir(config.DefaultPath()), "freebox.token"), txt(i18n.F("fichier du jeton (600)")))
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if _, err := os.Stat(*out); err == nil {
		say(os.Stderr, i18n.F("%s existe déjà : supprimez-le d'abord (un jeton en place sert peut-être à l'agent)", *out))
		return 1
	}
	host, _ := os.Hostname()
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt)
	defer stop()
	data, pin, err := integrations.FreeboxAuthorize(ctx, strings.TrimSpace(*rawURL), *appID, "HYPHA sur "+host, version, os.Stdout)
	if err != nil {
		say(os.Stderr, i18n.F("autorisation : %v", err))
		return 1
	}
	if err := writeSecretFile(*out, data); err != nil {
		say(os.Stderr, i18n.F("écriture de %s : %v", *out, err))
		return 1
	}
	say(os.Stdout, i18n.F("Jeton écrit dans %s. À déclarer dans la conf :", *out))
	fmt.Printf("\nintegrations:\n  boxes:\n    - name: freebox\n      type: freebox\n      url: %s\n      app_token_file: %s\n",
		strings.TrimRight(*rawURL, "/"), *out)
	if pin != "" {
		fmt.Printf("      tls_pin: %s   # %s\n", pin, txt(i18n.F("facultatif : sinon retenu au premier relevé")))
	}
	fmt.Println()
	say(os.Stdout, i18n.F("Dans Freebox OS (Paramètres › Gestion des accès › Applications), l'application doit garder le droit « Modification des réglages de la Freebox » coupé : la lecture suffit."))
	return 0
}

func writeSecretFile(path string, data []byte) error {
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
	if err != nil {
		return err
	}
	if _, err := f.Write(data); err != nil {
		f.Close()
		_ = os.Remove(path)
		return err
	}
	if err := f.Close(); err != nil {
		return errors.Join(err, os.Remove(path))
	}
	return nil
}
