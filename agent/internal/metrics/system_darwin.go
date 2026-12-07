//go:build darwin

package metrics

import (
	"context"
	"fmt"
	"os/exec"
	"time"

	"github.com/shirou/gopsutil/v4/cpu"
	"github.com/shirou/gopsutil/v4/disk"
	"github.com/shirou/gopsutil/v4/load"
	"github.com/shirou/gopsutil/v4/mem"
	"golang.org/x/sys/unix"

	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// Ce que macOS sait mesurer (contrat § 4) : ni attente disque ni temps volé dans les temps
// processeur ; IOKit donne le temps cumulé des lectures et écritures, d'où await. APFS alloue
// ses inodes à la demande : leur taux d'occupation ne dit rien.
const (
	hasIowait    = false
	hasInterrupt = false
	hasAwait     = true
	hasInodes    = false
	// Pas de relevé des segments TCP sous macOS.
	hasTCPDataRetrans = false
)

type osState struct{}

// Volumes APFS que macOS monte pour lui-même : ils partagent l'espace du conteneur avec le
// volume de données et ne se remplissent pas d'eux-mêmes. « / » est l'instantané scellé du
// système (lecture seule) : l'occupation réelle se lit sur /System/Volumes/Data.
func init() {
	for _, m := range []string{
		"/", "/System/Volumes/VM", "/System/Volumes/Preboot", "/System/Volumes/Update",
		"/System/Volumes/xarts", "/System/Volumes/iSCPreboot", "/System/Volumes/Hardware",
		"/Volumes/Recovery",
	} {
		excludedMountsExact[m] = true
	}
	excludeReadOnly = true
}

// readCPU : temps cumulés de tous les cœurs (host_processor_info). "user" compte aussi nice.
func readCPU() (cpuTimes, error) {
	t, err := cpu.Times(false)
	if err != nil {
		return cpuTimes{}, err
	}
	if len(t) == 0 {
		return cpuTimes{}, i18n.Errorf("aucun compteur processeur")
	}
	c := t[0]
	user := c.User + c.Nice
	return cpuTimes{
		user:   user,
		system: c.System,
		idle:   c.Idle,
		total:  user + c.System + c.Idle,
	}, nil
}

// collectOS : charge, mémoire, échange, processus, descripteurs.
func (s *System) collectOS(b *model.SeriesBuilder, _ float64, cores int) []error {
	var errs []error

	if l, err := load.Avg(); err != nil {
		errs = append(errs, fmt.Errorf("load : %w", err))
	} else {
		b.Gauge("system.load.1", "count", l.Load1)
		b.Gauge("system.load.5", "count", l.Load5)
		b.Gauge("system.load.15", "count", l.Load15)
		if cores > 0 {
			b.Gauge("system.load.norm.1", "count", l.Load1/float64(cores))
		}
	}

	// « used » = total − disponible (pages libres + inactives) : comme sous Linux, le cache
	// récupérable n'est pas compté comme occupé.
	if v, err := mem.VirtualMemory(); err != nil {
		errs = append(errs, fmt.Errorf("mem : %w", err))
	} else {
		used := v.Total - min(v.Available, v.Total)
		b.Gauge("system.mem.total", "byte", float64(v.Total))
		b.Gauge("system.mem.used", "byte", float64(used))
		b.Gauge("system.mem.free", "byte", float64(v.Free))
		b.Gauge("system.mem.usable", "byte", float64(v.Available))
		if v.Total > 0 {
			b.Gauge("system.mem.pct_used", "percent", float64(used)/float64(v.Total)*100)
		}
	}

	if sw, err := mem.SwapMemory(); err != nil {
		errs = append(errs, fmt.Errorf("swap : %w", err))
	} else {
		b.Gauge("system.swap.total", "byte", float64(sw.Total))
		b.Gauge("system.swap.used", "byte", float64(sw.Used))
		b.Gauge("system.swap.free", "byte", float64(sw.Free))
		pct := 0.0
		if sw.Total > 0 {
			pct = float64(sw.Used) / float64(sw.Total) * 100
		}
		b.Gauge("system.swap.pct_used", "percent", pct)
	}

	// Pas de « running » : macOS tient l'état par fil d'exécution, celui du processus (p_stat)
	// vaut SRUN pour presque tous.
	if procs, err := unix.SysctlKinfoProcSlice("kern.proc.all"); err != nil {
		errs = append(errs, i18n.Errorf("processus : %w", err))
	} else {
		zombie := 0
		for i := range procs {
			if procs[i].Proc.P_stat == 5 { // SZOMB (sys/proc.h)
				zombie++
			}
		}
		b.Gauge("system.processes.count", "count", float64(len(procs)))
		b.Gauge("system.processes.zombie", "count", float64(zombie))
	}

	if n, err := unix.SysctlUint32("kern.num_files"); err != nil {
		errs = append(errs, fmt.Errorf("kern.num_files : %w", err))
	} else {
		b.Gauge("system.file_handles.in_use", "count", float64(n))
	}
	return errs
}

// readDiskIO lit les statistiques des pilotes de stockage (IOKit). Pas de temps
// d'occupation propre : celui des lectures plus celui des écritures en tient lieu
// (borné à 100 % par l'appelant).
func readDiskIO() (map[string]ioCounters, error) {
	st, err := disk.IOCounters()
	if err != nil {
		return nil, err
	}
	out := make(map[string]ioCounters, len(st))
	for name, c := range st {
		if c.ReadCount == 0 && c.WriteCount == 0 {
			continue
		}
		out[name] = ioCounters{
			reads:      c.ReadCount,
			writes:     c.WriteCount,
			readBytes:  c.ReadBytes,
			writeBytes: c.WriteBytes,
			readMs:     c.ReadTime,
			writeMs:    c.WriteTime,
			busyMs:     float64(c.ReadTime + c.WriteTime),
		}
	}
	return out, nil
}

// readTCPCounters : pas de relevé des segments TCP sous macOS (contrat § 4, Linux et Windows).
func readTCPCounters() (tcpCounters, bool, error) { return tcpCounters{}, false, nil }

// readTCPStates compte les sockets TCP par état d'après netstat (IPv4 et IPv6).
func readTCPStates() (map[string]int, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	out, err := exec.CommandContext(ctx, "/usr/sbin/netstat", "-an", "-p", "tcp").Output()
	if err != nil {
		return nil, fmt.Errorf("netstat : %w", err)
	}
	return parseNetstatTCP(out), nil
}
