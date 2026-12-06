//go:build windows

package actions

import (
	"context"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"

	"golang.org/x/sys/windows"
	"golang.org/x/sys/windows/svc"
	"golang.org/x/sys/windows/svc/mgr"

	"s33d.fr/hypha/agent/internal/i18n"
)

func prepareCmd(*exec.Cmd) {}

// serviceAction pilote le service par le gestionnaire de services : arrêt puis démarrage
// pour restart, en attendant chaque fois l'état visé.
func serviceAction(ctx context.Context, verb, name string) (int, string) {
	m, err := mgr.Connect()
	if err != nil {
		return -1, "gestionnaire de services : " + err.Error()
	}
	defer m.Disconnect()
	s, real, err := openService(m, name)
	if err != nil {
		return -1, err.Error()
	}
	defer s.Close()
	var steps []string
	stop := func() error {
		st, err := s.Query()
		if err != nil {
			return err
		}
		if st.State == svc.Stopped {
			steps = append(steps, "déjà arrêté")
			return nil
		}
		if _, err := s.Control(svc.Stop); err != nil && !errors.Is(err, windows.ERROR_SERVICE_NOT_ACTIVE) {
			return i18n.Errorf("arrêt : %w", err)
		}
		if err := wait(ctx, s, svc.Stopped); err != nil {
			return err
		}
		steps = append(steps, "arrêté")
		return nil
	}
	start := func() error {
		if err := s.Start(); err != nil && !errors.Is(err, windows.ERROR_SERVICE_ALREADY_RUNNING) {
			return i18n.Errorf("démarrage : %w", err)
		}
		if err := wait(ctx, s, svc.Running); err != nil {
			return err
		}
		steps = append(steps, "démarré")
		return nil
	}
	switch verb {
	case "stop":
		err = stop()
	case "start":
		err = start()
	case "restart":
		if err = stop(); err == nil {
			err = start()
		}
	default:
		err = i18n.Errorf("geste %s inconnu", verb)
	}
	out := fmt.Sprintf("service %s : %s", real, strings.Join(steps, ", "))
	if err != nil {
		return 1, out + "\n" + err.Error()
	}
	return 0, out
}

// platformResolveService rend le nom réel (clé du gestionnaire de services) d'un service demandé
// par son nom ou par son nom affiché : allow et deny s'appliquent à ce nom réel (revue A7), et le
// geste ouvre ce nom exact, jamais une recherche par nom affiché.
func platformResolveService(name string) (string, error) {
	m, err := mgr.Connect()
	if err != nil {
		return "", i18n.Errorf("gestionnaire de services : %w", err)
	}
	defer m.Disconnect()
	if s, err := m.OpenService(name); err == nil {
		s.Close()
		return name, nil
	}
	names, err := m.ListServices()
	if err != nil {
		return "", err
	}
	for _, n := range names {
		s, err := m.OpenService(n)
		if err != nil {
			continue
		}
		c, err := s.Config()
		s.Close()
		if err == nil && strings.EqualFold(c.DisplayName, name) {
			return n, nil
		}
	}
	return "", i18n.Errorf("service %s introuvable", name)
}

// openService ouvre un service par son nom réel, résolu par decide.
func openService(m *mgr.Mgr, name string) (*mgr.Service, string, error) {
	s, err := m.OpenService(name)
	if err != nil {
		return nil, "", i18n.Errorf("service %s introuvable : %w", name, err)
	}
	return s, name, nil
}

func wait(ctx context.Context, s *mgr.Service, want svc.State) error {
	for {
		st, err := s.Query()
		if err != nil {
			return err
		}
		if st.State == want {
			return nil
		}
		select {
		case <-ctx.Done():
			return i18n.Errorf("délai dépassé en attendant l'état %d (état %d)", want, st.State)
		case <-time.After(300 * time.Millisecond):
		}
	}
}

// scriptUnsafe : le script doit exister, être un fichier ordinaire d'une extension admise, et n'être
// modifiable que par des comptes de confiance.
func scriptUnsafe(p string) string {
	fi, err := os.Stat(p)
	if err != nil {
		return fmt.Sprintf("script %s introuvable", p)
	}
	if !fi.Mode().IsRegular() {
		return fmt.Sprintf("script %s : fichier ordinaire attendu", p)
	}
	switch strings.ToLower(filepath.Ext(p)) {
	case ".ps1", ".cmd", ".bat", ".exe":
	default:
		return fmt.Sprintf("script %s : extension .ps1, .cmd, .bat ou .exe attendue", p)
	}
	// Lancé en SYSTEM : le script et ses dossiers ne doivent être modifiables que par SYSTEM,
	// Administrateurs ou TrustedInstaller (revue A7).
	return aclUnsafe(p)
}

// runScript lance le script, sans argument, par son interpréteur.
func runScript(ctx context.Context, p string) (int, string) {
	switch strings.ToLower(filepath.Ext(p)) {
	case ".ps1":
		return runCommand(ctx, "powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", p)
	case ".cmd", ".bat":
		return runCommand(ctx, "cmd.exe", "/d", "/c", p)
	}
	return runCommand(ctx, p)
}
