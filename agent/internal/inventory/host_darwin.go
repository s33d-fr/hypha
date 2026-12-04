//go:build darwin

package inventory

import (
	"os"
	"path/filepath"
	"strings"

	"golang.org/x/sys/unix"
)

// vendorInfo : Apple et l'identifiant du modèle (hw.model, « Mac16,8 »).
func vendorInfo() (vendor, product string) {
	m, err := unix.Sysctl("hw.model")
	if err != nil {
		return "Apple", ""
	}
	return "Apple", strings.TrimSpace(m)
}

// timezone rend le nom du fuseau : variable TZ, ou cible du lien /etc/localtime
// (/var/db/timezone/zoneinfo/Europe/Paris).
func timezone() string {
	if tz := os.Getenv("TZ"); tz != "" {
		return strings.TrimPrefix(tz, ":")
	}
	if target, err := os.Readlink("/etc/localtime"); err == nil {
		if i := strings.Index(target, "zoneinfo/"); i >= 0 {
			return filepath.ToSlash(target[i+len("zoneinfo/"):])
		}
	}
	return ""
}

// platformVersion : celle de gopsutil (kern.osproductversion) suffit.
func platformVersion() string { return "" }

// osMeta ajoute le numéro de build de macOS (kern.osversion, « 26B131 »).
func osMeta(m map[string]string) {
	if b, err := unix.Sysctl("kern.osversion"); err == nil && strings.TrimSpace(b) != "" {
		m["os_build"] = strings.TrimSpace(b)
	}
}
