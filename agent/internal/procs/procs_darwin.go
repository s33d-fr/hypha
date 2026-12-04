//go:build darwin

package procs

import (
	"context"
	"os/exec"
	"os/user"
	"strconv"
	"strings"
	"time"

	"github.com/shirou/gopsutil/v4/process"
	"golang.org/x/sys/unix"
)

// sysReader : la table kern.proc.all donne d'un coup pid, parent, nom court, état, date de
// démarrage et propriétaire ; les temps, la mémoire, les fils et les E/S viennent ensuite
// de proc_pidinfo et proc_pid_rusage, processus par processus.
type sysReader struct {
	users map[uint32]string // uid → nom, résolu une fois
}

func newSysReader() *sysReader { return &sysReader{users: map[uint32]string{}} }

func (r *sysReader) scan(needCmdline bool) ([]sample, error) {
	kprocs, err := unix.SysctlKinfoProcSlice("kern.proc.all")
	if err != nil {
		return nil, err
	}
	ctx := context.Background()
	out := make([]sample, 0, len(kprocs))
	for i := range kprocs {
		k := &kprocs[i]
		pid := k.Proc.P_pid
		if pid <= 0 {
			continue // kernel_task (0) : ni temps ni mémoire lisibles par processus
		}
		s := sample{
			pid:     pid,
			ppid:    k.Eproc.Ppid,
			name:    unix.ByteSliceToString(k.Proc.P_comm[:]),
			state:   darwinState(k.Proc.P_stat),
			startMs: k.Proc.P_starttime.Sec*1000 + int64(k.Proc.P_starttime.Usec)/1000,
		}
		p := &process.Process{Pid: pid}
		if len(s.name) >= 15 {
			// p_comm est tronqué à 16 octets : nom complet tiré du chemin de l'exécutable.
			if n, err := p.NameWithContext(ctx); err == nil && n != "" {
				s.name = n
			}
		}
		if t, err := p.TimesWithContext(ctx); err == nil {
			s.cpuSeconds = t.User + t.System
		}
		if m, err := p.MemoryInfoWithContext(ctx); err == nil {
			s.rss = m.RSS
		}
		if n, err := p.NumThreadsWithContext(ctx); err == nil {
			s.threads = n
		}
		if io, err := p.IOCountersWithContext(ctx); err == nil {
			s.ioRead, s.ioWrite = io.DiskReadBytes, io.DiskWriteBytes
		}
		s.user = r.userName(k.Eproc.Ucred.Uid)
		if needCmdline {
			s.cmdline = r.cmdline(&s)
		}
		out = append(out, s)
	}
	return out, nil
}

// darwinState : seuls les états qui disent quelque chose (sys/proc.h) ; les autres
// processus valent SRUN quel que soit l'état de leurs fils.
func darwinState(st int8) string {
	switch st {
	case 4:
		return "T" // SSTOP
	case 5:
		return "Z" // SZOMB
	}
	return ""
}

func (r *sysReader) cmdline(s *sample) string {
	c, err := (&process.Process{Pid: s.pid}).Cmdline()
	if err != nil || strings.TrimSpace(c) == "" {
		return "[" + s.name + "]"
	}
	return strings.TrimSpace(c)
}

// userName : /etc/passwd (lecture sans cgo) pour les comptes système, puis id(1) pour les
// comptes de l'annuaire local (uid 501…), absents de /etc/passwd.
func (r *sysReader) userName(uid uint32) string {
	if n, ok := r.users[uid]; ok {
		return n
	}
	id := strconv.FormatUint(uint64(uid), 10)
	name := id
	if u, err := user.LookupId(id); err == nil && u.Username != "" {
		name = u.Username
	} else {
		ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		out, err := exec.CommandContext(ctx, "/usr/bin/id", "-nu", id).Output()
		cancel()
		if n := strings.TrimSpace(string(out)); err == nil && n != "" {
			name = n
		}
	}
	r.users[uid] = name
	return name
}

// enrich : l'utilisateur est déjà lu par scan ; reste la ligne de commande.
func (r *sysReader) enrich(s *sample) {
	if s.enriched {
		return
	}
	s.enriched = true
	if s.cmdline == "" {
		s.cmdline = r.cmdline(s)
	}
}

// NewNameResolver rend une fonction pid → nom du processus, pour l'instantané des connexions.
func NewNameResolver() func(pid int32) string {
	cache := map[int32]string{}
	return func(pid int32) string {
		if pid <= 0 {
			return ""
		}
		if n, ok := cache[pid]; ok {
			return n
		}
		n, _ := (&process.Process{Pid: pid}).Name()
		cache[pid] = n
		return n
	}
}
