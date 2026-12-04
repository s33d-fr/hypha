//go:build darwin

package cmdb

import (
	"context"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"

	"github.com/shirou/gopsutil/v4/host"
	"golang.org/x/sys/unix"

	"s33d.fr/hypha/agent/internal/inventory"
	"s33d.fr/hypha/agent/internal/model"
)

// Chemins complets : sous launchd, PATH se réduit à /usr/bin:/bin:/usr/sbin:/sbin.
const (
	systemProfiler = "/usr/sbin/system_profiler"
	plutil         = "/usr/bin/plutil"
)

func run(ctx context.Context, name string, args ...string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(ctx, time.Minute)
	defer cancel()
	cmd := exec.CommandContext(ctx, name, args...)
	cmd.Env = append(os.Environ(), "LC_ALL=C")
	return cmd.Output()
}

// Collect : system_profiler (modèle, numéro de série, micrologiciel, puce, mémoire, disques NVMe
// et SATA), sysctl (cœurs, fils, boîtiers, machine virtuelle), heure de démarrage, version de
// macOS ; logiciels : formules et casks de Homebrew (dossiers, sans lancer brew) et applications
// de /Applications. Une source illisible laisse sa partie vide.
func Collect(ctx context.Context, packages bool) (model.Inventory, []error) {
	var errs []error
	inv := model.Inventory{
		Hardware: model.Hardware{
			Vendor: "Apple", BIOSVendor: "Apple", Virtual: "none",
			MemoryModules: []model.MemoryModule{}, Disks: []model.Disk{},
		},
		Packages: []model.Package{},
	}
	if out, err := run(ctx, systemProfiler, "-json", "SPHardwareDataType", "SPMemoryDataType", "SPNVMeDataType", "SPSerialATADataType"); err != nil {
		errs = append(errs, fmt.Errorf("system_profiler : %w", err))
	} else if p, err := parseSystemProfiler(out); err != nil {
		errs = append(errs, err)
	} else {
		inv.Hardware.Product, inv.Hardware.Serial, inv.Hardware.BIOSVersion = p.Product, p.Serial, p.Firmware
		inv.Hardware.CPU.Model = p.Chip
		inv.Hardware.MemoryModules, inv.Hardware.Disks = p.Memory, p.Disks
	}
	if inv.Hardware.CPU.Model == "" { // Mac Intel : chip_type absent
		if b, err := unix.Sysctl("machdep.cpu.brand_string"); err == nil {
			inv.Hardware.CPU.Model = strings.TrimSpace(b)
		}
	}
	if n, err := unix.SysctlUint32("hw.physicalcpu"); err == nil {
		inv.Hardware.CPU.Cores = int(n)
	}
	if n, err := unix.SysctlUint32("hw.logicalcpu"); err == nil {
		inv.Hardware.CPU.Threads = int(n)
	}
	inv.Hardware.CPU.Sockets = 1
	if n, err := unix.SysctlUint32("hw.packages"); err == nil && n > 0 {
		inv.Hardware.CPU.Sockets = int(n)
	}
	if n, err := unix.SysctlUint32("kern.hv_vmm_present"); err == nil && n == 1 {
		inv.Hardware.Virtual = "vm" // macOS invité : l'hyperviseur ne se nomme pas
	}

	inv.OS.Name = "macOS"
	if v, err := unix.Sysctl("kern.osproductversion"); err == nil {
		inv.OS.Version = strings.TrimSpace(v)
	}
	if info, err := host.InfoWithContext(ctx); err != nil {
		errs = append(errs, err)
	} else {
		inv.OS.Kernel = info.KernelVersion
		inv.OS.LastBoot = int64(info.BootTime) * 1000
	}
	inv.OS.Timezone = inventory.Timezone()
	// Fin de l'assistant de réglage du premier démarrage : date de pose du système.
	if fi, err := os.Stat("/var/db/.AppleSetupDone"); err == nil {
		inv.OS.InstalledAt = fi.ModTime().UnixMilli()
	}
	if packages {
		inv.Packages = listPackages(ctx)
	}
	return inv, errs
}

// listPackages : Homebrew des deux préfixes (Apple : /opt/homebrew ; Intel : /usr/local), puis
// les applications, version lue dans leur Info.plist.
func listPackages(ctx context.Context) []model.Package {
	out := []model.Package{}
	out = append(out, brewPackages("/opt/homebrew", "arm64")...)
	out = append(out, brewPackages("/usr/local", "x86_64")...)
	for _, app := range appBundles("/Applications") {
		if ctx.Err() != nil {
			break
		}
		name := strings.TrimSuffix(filepath.Base(app), ".app")
		// Arch vide : une application porte souvent plusieurs architectures.
		out = append(out, model.Package{Name: name, Version: appVersion(ctx, app), Source: "application"})
	}
	return out
}

// appVersion : CFBundleShortVersionString, sinon CFBundleVersion ; plutil lit le format XML
// comme le format binaire.
func appVersion(ctx context.Context, app string) string {
	plist := filepath.Join(app, "Contents", "Info.plist")
	for _, key := range []string{"CFBundleShortVersionString", "CFBundleVersion"} {
		out, err := run(ctx, plutil, "-extract", key, "raw", "-o", "-", plist)
		if v := strings.TrimSpace(string(out)); err == nil && v != "" {
			return v
		}
	}
	return ""
}
