// hypha-agent : agent de collecte HYPHA (docs/CONTRAT.md § 3 à 5).
//
//	hypha-agent run [--config FICHIER] [--dry-run] [--once] [--debug]
//	hypha-agent status [--config FICHIER]
//	hypha-agent check-config [--config FICHIER]
//	hypha-agent version
//	hypha-agent install|uninstall|start|stop     (Windows : service « Hypha Agent »)
//
// Langue des textes : clé language de la conf, ou HYPHA_LANG ; français par défaut (texte.go).
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"os/signal"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
	"syscall"
	"time"

	"s33d.fr/hypha/agent/internal/agent"
	"s33d.fr/hypha/agent/internal/agentlog"
	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/integrations"
	"s33d.fr/hypha/agent/internal/update"
	"s33d.fr/hypha/agent/internal/winsvc"
)

// version est fixée à la compilation : -ldflags "-X main.version=0.1.0".
var version = "0.0.0-dev"

// restartHelper : sous-commande cachée de relance du service Windows (update.Relaunch).
const restartHelper = "__restart-service"

func main() {
	if winsvc.IsService() {
		// Lancé par le gestionnaire de services Windows : pas de console, journal dans un fichier.
		if err := winsvc.RunService(runService); err != nil {
			os.Exit(1)
		}
		return
	}
	// HYPHA_LANG est lue avant tout, même quand la conf est illisible ; la conf la précise ensuite.
	i18n.SetLang(os.Getenv("HYPHA_LANG"))
	initConsole()
	if len(os.Args) < 2 {
		usage(os.Stderr)
		os.Exit(2)
	}
	cmd, args := os.Args[1], os.Args[2:]
	var code int
	switch cmd {
	case "run":
		code = cmdRun(args)
	case "status":
		code = cmdStatus(args)
	case "check-config":
		code = cmdCheckConfig(args)
	case "version", "--version", "-v":
		fmt.Printf("hypha-agent %s (%s/%s, %s)\n", version, runtime.GOOS, runtime.GOARCH, runtime.Version())
	case "install":
		code = cmdInstall(args)
	case "uninstall":
		code = report(i18n.F("désinstallation du service"), winsvc.Uninstall())
	case "start":
		code = report(i18n.F("démarrage du service"), winsvc.Start())
	case "stop":
		code = report(i18n.F("arrêt du service"), winsvc.Stop())
	case "apply-update":
		// Lancée par l'unité systemd avant l'agent (ExecStartPre=-+…) : pose un binaire
		// préparé et vérifié par l'agent, après nouvelle vérification de sa signature.
		// La langue vient de HYPHA_LANG, puis de la clé language de la conf si elle se lit ; jamais d'échec
		// à cause d'elle.
		langueSansEchec(config.DefaultPath())
		if err := update.ApplyStaged(config.StateDir()); err != nil {
			say(os.Stderr, i18n.F("mise à jour non posée : %v", err))
		}
	case restartHelper:
		// Processus détaché lancé par le service Windows qui vient de poser une nouvelle version.
		if err := winsvc.RestartWhenStopped(60 * time.Second); err != nil {
			say(os.Stderr, i18n.FromErr(err))
			code = 1
		}
	case integrations.DialChildCommand:
		// Sous-processus lancé par l'intégration PostgreSQL sous l'identité de l'utilisateur
		// de la base (authentification peer) ; jamais appelé à la main.
		if len(args) != 1 {
			code = 2
		} else if err := integrations.RunDialChild(args[0]); err != nil {
			say(os.Stderr, i18n.FromErr(err))
			code = 1
		}
	case "exposition":
		code = cmdExposition(args)
	case "freebox-autoriser":
		code = cmdFreeboxAuthorize(args)
	case "help", "-h", "--help":
		usage(os.Stdout)
	default:
		say(os.Stderr, i18n.F("commande inconnue : %s", cmd))
		fmt.Fprintln(os.Stderr)
		usage(os.Stderr)
		code = 2
	}
	os.Exit(code)
}

func usage(w io.Writer) {
	say(w, i18n.F("hypha-agent %s : agent de collecte HYPHA", version))
	fmt.Fprintln(w)
	say(w, i18n.F("Commandes :"))
	say(w, i18n.F(`  run [--config F] [--dry-run] [--once] [--debug] [--log-file F]
                     collecte au premier plan ; --dry-run affiche les corps JSON au lieu
                     de les envoyer (et n'écrit rien sur disque) ; --once fait un seul cycle ;
                     --log-file écrit le journal dans F (tourné à 10 Mo) au lieu de stderr
  status [--config F]        état de l'agent installé
  check-config [--config F]  vérifie la configuration
  version                    version de l'agent
  install | uninstall | start | stop
                     service Windows « Hypha Agent » (sous Linux : systemctl ;
                     sous macOS : launchctl, démon fr.s33d.hypha-agent)
  apply-update               pose une mise à jour préparée et vérifiée (lancée par l'unité systemd)
  exposition [liste]         ports de l'hôte et ouvertures des box, hors référence marqués « + »
  exposition accepter [portée…]
                     accepte le dernier relevé comme référence (toutes les portées par défaut)
  freebox-autoriser [--url U] [--sortie F]
                     demande un jeton de lecture à la Freebox (validation sur la box)`))
	fmt.Fprintln(w)
	say(w, i18n.F(`Configuration par défaut : %s, puis conf.d/*.yaml du même dossier
(ordre alphabétique, fusion par clé).
Variables d'environnement : HYPHA_API_KEY et HYPHA_URL l'emportent sur les fichiers.`, config.DefaultPath()))
	say(w, i18n.F("Langue des textes : clé language de la conf, ou variable HYPHA_LANG (%s) ; français par défaut.",
		strings.Join(i18n.Langs, ", ")))
}

func report(what i18n.Msg, err error) int {
	if err != nil {
		say(os.Stderr, i18n.F("%s : %v", what, err))
		return 1
	}
	say(os.Stdout, i18n.F("%s : fait", what))
	return 0
}

// loadConfig lit et valide la conf ; les erreurs sont écrites sur stderr.
func loadConfig(path string, requireKey bool) (*config.Config, bool) {
	cfg, err := config.Load(path)
	if err != nil {
		say(os.Stderr, i18n.F("configuration : %v", err))
		return nil, false
	}
	langueDeLaConf(cfg.Language)
	errs := cfg.Validate(requireKey)
	for _, w := range cfg.Warnings {
		say(os.Stderr, i18n.F("avertissement : %s", w))
	}
	for _, e := range errs {
		say(os.Stderr, i18n.F("erreur : %s", e))
	}
	return cfg, len(errs) == 0
}

func cmdRun(args []string) int {
	fs := flag.NewFlagSet("run", flag.ContinueOnError)
	cfgPath := fs.String("config", config.DefaultPath(), txt(i18n.F("fichier de configuration")))
	dry := fs.Bool("dry-run", false, txt(i18n.F("afficher les corps JSON au lieu de les envoyer")))
	once := fs.Bool("once", false, txt(i18n.F("un seul cycle de collecte, puis sortie")))
	debug := fs.Bool("debug", false, txt(i18n.F("journal détaillé")))
	logFile := fs.String("log-file", "", txt(i18n.F("journal dans ce fichier, tourné à 10 Mo (service launchd de macOS)")))
	if err := fs.Parse(args); err != nil {
		return 2
	}
	cfg, ok := loadConfig(*cfgPath, !*dry)
	if !ok {
		return 1
	}
	var logOut io.Writer = os.Stderr
	if *logFile != "" {
		// launchd n'ouvre qu'une fois le fichier de sortie d'un démon et newsyslog ne sait pas le
		// tronquer en place : l'agent tourne lui-même son journal.
		rf, err := agentlog.OpenRotating(*logFile, 10<<20)
		if err != nil {
			say(os.Stderr, i18n.F("journal %s : %v", *logFile, err))
			return 1
		}
		defer rf.Close()
		logOut = rf
	}
	logger := agentlog.New(logOut, *debug)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	a, err := agent.New(cfg, agent.Options{Version: version, DryRun: *dry, Once: *once, Logger: logger, Out: os.Stdout})
	if err != nil {
		logger.Error("démarrage impossible", "err", err)
		return 1
	}
	if err := a.Run(ctx); errors.Is(err, agent.ErrRestart) {
		stop()
		return update.Relaunch()
	} else if err != nil && !errors.Is(err, context.Canceled) {
		logger.Error("arrêt sur erreur", "err", err)
		return 1
	}
	return 0
}

// runService est le corps du service Windows.
func runService(ctx context.Context) error {
	cfgPath := config.DefaultPath()
	for i, a := range os.Args {
		if (a == "--config" || a == "-config") && i+1 < len(os.Args) {
			cfgPath = os.Args[i+1]
		} else if v, ok := strings.CutPrefix(a, "--config="); ok {
			cfgPath = v
		}
	}
	dir := config.StateDir()
	_ = os.MkdirAll(dir, 0o700)
	var w io.Writer = os.Stderr
	if rf, err := agentlog.OpenRotating(filepath.Join(dir, "agent.log"), 10<<20); err == nil {
		defer rf.Close()
		w = rf
	}
	logger := agentlog.New(w, false)
	cfg, err := config.Load(cfgPath)
	if err != nil {
		logger.Error("configuration illisible", "fichier", cfgPath, "err", err)
		return err
	}
	langueDeLaConf(cfg.Language)
	if errs := cfg.Validate(true); len(errs) > 0 {
		for _, e := range errs {
			logger.Error("configuration invalide", "fichier", cfgPath, "err", e)
		}
		return i18n.Errorf("configuration invalide")
	}
	for _, wmsg := range cfg.Warnings {
		logger.Warn("configuration", "avertissement", wmsg)
	}
	a, err := agent.New(cfg, agent.Options{Version: version, Logger: logger, Out: io.Discard})
	if err != nil {
		logger.Error("démarrage impossible", "err", err)
		return err
	}
	err = a.Run(ctx)
	if errors.Is(err, agent.ErrRestart) {
		// Nouvelle version posée : une aide détachée relance le service une fois arrêté ; à
		// défaut, sortie en erreur pour que la relance sur échec du service prenne le relais.
		if update.Relaunch() != 0 {
			logger.Error("aide de relance non lancée : relance par le gestionnaire de services")
			return err
		}
		return nil
	}
	return err
}

func cmdInstall(args []string) int {
	fs := flag.NewFlagSet("install", flag.ContinueOnError)
	cfgPath := fs.String("config", config.DefaultPath(), txt(i18n.F("fichier de configuration du service")))
	if err := fs.Parse(args); err != nil {
		return 2
	}
	exe, err := os.Executable()
	if err != nil {
		return report(i18n.F("installation du service"), err)
	}
	if exe, err = filepath.Abs(exe); err != nil {
		return report(i18n.F("installation du service"), err)
	}
	return report(i18n.F("installation du service %s", winsvc.Name), winsvc.Install(exe, "run", "--config", *cfgPath))
}

func cmdCheckConfig(args []string) int {
	fs := flag.NewFlagSet("check-config", flag.ContinueOnError)
	cfgPath := fs.String("config", config.DefaultPath(), txt(i18n.F("fichier de configuration")))
	if err := fs.Parse(args); err != nil {
		return 2
	}
	cfg, ok := loadConfig(*cfgPath, true)
	if cfg == nil {
		return 1
	}
	row(i18n.F("Fichier"), i18n.Raw(cfg.Path))
	if len(cfg.Files) > 1 {
		row(i18n.F("Fusionnés"), i18n.Raw(strings.Join(cfg.Files[1:], ", ")))
	}
	row(i18n.F("Serveur"), i18n.Raw(cfg.URL))
	row(i18n.F("Clé"), i18n.Raw(cfg.MaskedKey()))
	row(i18n.F("Langue"), i18n.Raw(cfg.Language))
	if len(cfg.FromEnv) > 0 {
		row(i18n.F("Environnement"), i18n.Raw(strings.Join(cfg.FromEnv, ", ")))
	}
	host := cfg.Hostname
	if host == "" {
		h, _ := os.Hostname()
		row(i18n.F("Hôte"), i18n.F("%s (nom système)", strings.ToLower(h)))
	} else {
		row(i18n.F("Hôte"), i18n.Raw(host))
	}
	keys := make([]string, 0, len(cfg.Tags))
	for k := range cfg.Tags {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	var tags []string
	for _, k := range keys {
		tags = append(tags, k+":"+cfg.Tags[k])
	}
	row(i18n.F("Étiquettes"), i18n.Raw(strings.Join(tags, ", ")))
	row(i18n.F("Intervalle"), i18n.Dur(cfg.Interval.D()))
	row(i18n.F("Tampon disque"), i18n.F("%s (%d Mo au plus)", cfg.Buffer.Dir, cfg.Buffer.MaxMB))
	row(i18n.F("Journaux"), i18n.F("actifs=%v journald=%v eventlog=%v fichiers=%d exclusions=%d",
		cfg.Logs.Enabled, cfg.Logs.Journald, config.EventlogNames(cfg.Logs.WindowsEventlog), len(cfg.Logs.Files), len(cfg.Logs.ExcludePatterns)))
	row(i18n.F("Contrôles"), i18n.F("systemd=%d services Windows=%d launchd=%d http=%d tcp=%d",
		len(cfg.Checks.SystemdUnits), len(cfg.Checks.WindowsServices), len(cfg.Checks.LaunchdJobs), len(cfg.Checks.HTTP), len(cfg.Checks.TCP)))
	row(i18n.F("StatsD"), i18n.F("%v %s ; OTLP : %v %s", cfg.StatsD.Enabled, cfg.StatsD.Listen, cfg.OTLP.Enabled, cfg.OTLP.Listen))
	row(i18n.F("Conteneurs"), i18n.F("%s ; processus : %v ; réseau : %v", cfg.Containers.Enabled, cfg.Processes.Enabled, cfg.Network.Enabled))
	var om, ng []string
	for _, o := range cfg.Integrations.OpenMetrics {
		om = append(om, o.Name+" "+o.URL)
	}
	for _, n := range cfg.Integrations.Plugins {
		ng = append(ng, n.Name)
	}
	row(i18n.F("OpenMetrics"), i18n.F("%d cible(s) %v ; greffons : %d %v", len(om), om, len(ng), ng))
	if cfg.Syslog.Enabled {
		row(i18n.F("Syslog"), i18n.F("actif, udp=%q tcp=%q, %d lignes/s au plus", cfg.Syslog.UDP, cfg.Syslog.TCP, cfg.Syslog.RateLimit))
	} else {
		row(i18n.F("Syslog"), i18n.F("coupé"))
	}
	row(i18n.F("Contrôle"), i18n.F("canal=%v (%s) ; mise à jour automatique=%v", cfg.Control.Enabled, cfg.Control.Interval.D(), cfg.AutoUpdate))
	if cfg.Actions.Enabled {
		row(i18n.F("Actions"), i18n.F("actives, gestes %s, services %v, interdits %v, scripts %v, délai %s",
			strings.Join(cfg.Actions.Allow, ", "), cfg.Actions.Services, cfg.Actions.DenyServices,
			config.SortedScriptNames(cfg.Actions.Scripts), cfg.Actions.Timeout.D()))
	} else {
		row(i18n.F("Actions"), i18n.F("coupées"))
	}
	row(i18n.F("Synthétiques"), i18n.F("%v ; inventaire : %v (%s) ; SNMP : %v, %d équipement(s), traps %v",
		cfg.Synthetics.Enabled, cfg.Inventory.Enabled, cfg.Inventory.Interval.D(), cfg.SNMP.Enabled, len(cfg.SNMP.Devices), cfg.SNMP.Traps.Enabled))
	row(i18n.F("Contrôles 0.4"), i18n.F("processus=%d", len(cfg.Checks.Processes)))
	if y, err := cfg.RedactedYAML(); err == nil {
		fmt.Println()
		say(os.Stdout, i18n.F("Conf fusionnée (secrets masqués) :"))
		fmt.Print(y)
	}
	if !ok {
		fmt.Println()
		say(os.Stdout, i18n.F("Configuration INVALIDE (détail ci-dessus, sur la sortie d'erreur)."))
		return 1
	}
	fmt.Println()
	say(os.Stdout, i18n.F("Configuration valide."))
	return 0
}

// etatService traduit l'état du service rendu par winsvc.State (en français, comparé tel quel plus bas).
func etatService(s string) i18n.Msg {
	switch s {
	case "actif":
		return i18n.F("actif")
	case "arrêté":
		return i18n.F("arrêté")
	case "en démarrage":
		return i18n.F("en démarrage")
	case "en arrêt":
		return i18n.F("en arrêt")
	case "non installé":
		return i18n.F("non installé")
	case "inconnu":
		return i18n.F("inconnu")
	}
	return i18n.Raw(s)
}

// etatCollecteur rend l'état d'un collecteur : les trois codes du fichier d'état sont traduits, une phrase
// l'a déjà été par l'agent dans sa langue.
func etatCollecteur(v any) string {
	switch fmt.Sprint(v) {
	case "ok":
		return txt(i18n.F("ok"))
	case "disabled":
		return txt(i18n.F("disabled"))
	case "absent":
		return txt(i18n.F("absent"))
	}
	return fmt.Sprint(v)
}

// ilYA : « 02/01/2006 15:04:05 (il y a 3 min) ».
func ilYA(t time.Time) i18n.Msg {
	return i18n.F("%s (il y a %s)", t.Local().Format("02/01/2006 15:04:05"), time.Since(t).Round(time.Second))
}

func cmdStatus(args []string) int {
	fs := flag.NewFlagSet("status", flag.ContinueOnError)
	cfgPath := fs.String("config", config.DefaultPath(), txt(i18n.F("fichier de configuration")))
	if err := fs.Parse(args); err != nil {
		return 2
	}
	fmt.Printf("hypha-agent %s\n", version)
	svcState := winsvc.State()
	row(i18n.F("Service"), etatService(svcState))
	if cfg, err := config.Load(*cfgPath); err == nil {
		langueDeLaConf(cfg.Language)
		row(i18n.F("Configuration"), i18n.F("%s (serveur %s, clé %s)", cfg.Path, cfg.URL, cfg.MaskedKey()))
		if n, b := bufferUsage(cfg.Buffer.Dir); n > 0 {
			row(i18n.F("Tampon disque"), i18n.F("%d envoi(s) en attente, %.1f Mo", n, float64(b)/(1<<20)))
		} else {
			row(i18n.F("Tampon disque"), i18n.F("vide"))
		}
	} else {
		row(i18n.F("Configuration"), i18n.FromErr(err))
	}
	st, err := agent.ReadStatusFile(config.StateDir())
	if err != nil {
		row(i18n.F("État"), i18n.FromErr(err))
		return 1
	}
	if v, ok := st["agent_id"].(string); ok {
		row(i18n.F("Identifiant"), i18n.Raw(v))
	}
	fresh := false
	if v, ok := st["updated"].(string); ok {
		if t, err := time.Parse(time.RFC3339Nano, v); err == nil {
			fresh = time.Since(t) < 3*time.Minute
			row(i18n.F("État écrit le"), ilYA(t))
		}
	}
	if v, ok := st["last_send_ok"].(string); ok {
		if t, err := time.Parse(time.RFC3339Nano, v); err == nil {
			row(i18n.F("Dernier envoi"), ilYA(t))
		}
	} else {
		row(i18n.F("Dernier envoi"), i18n.F("aucun envoi réussi"))
	}
	if v, ok := st["last_error"].(string); ok && v != "" {
		row(i18n.F("Dernière erreur"), i18n.Raw(v))
	}
	if c, ok := st["collectors"].(map[string]any); ok {
		head(i18n.F("Collecteurs"))
		keys := make([]string, 0, len(c))
		for k := range c {
			keys = append(keys, k)
		}
		sort.Strings(keys)
		for _, k := range keys {
			fmt.Printf("  %-10s %s\n", k, etatCollecteur(c[k]))
		}
	}
	if u, ok := st["update"].(map[string]any); ok {
		line := fmt.Sprint(u["state"])
		if to, _ := u["to"].(string); to != "" {
			line += fmt.Sprintf(" (%v → %s)", u["from"], to)
		}
		if e, _ := u["error"].(string); e != "" {
			line += " : " + e
		}
		row(i18n.F("Mise à jour"), i18n.Raw(line))
	}
	if f, ok := st["config_files"].([]any); ok && len(f) > 1 {
		row(i18n.F("Conf lue"), i18n.Raw(fmt.Sprint(f)))
	}
	if e, ok := st["errors"].([]any); ok && len(e) > 0 {
		say(os.Stdout, i18n.F("Erreurs récentes :"))
		for _, x := range e {
			fmt.Printf("  %v\n", x)
		}
	}
	if !fresh || svcState != "actif" {
		return 1
	}
	return 0
}

// bufferUsage compte les envois en attente dans le tampon disque.
func bufferUsage(dir string) (int, int64) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return 0, 0
	}
	var n int
	var size int64
	for _, e := range entries {
		if strings.HasSuffix(e.Name(), ".gz") {
			if info, err := e.Info(); err == nil {
				n++
				size += info.Size()
			}
		}
	}
	return n, size
}
