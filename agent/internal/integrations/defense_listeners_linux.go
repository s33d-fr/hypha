//go:build linux

package integrations

import (
	"context"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"

	"s33d.fr/hypha/agent/internal/hostfs"
)

// Linux : /proc/net/tcp, tcp6, udp, udp6 lus directement (aucune liste des connexions établies :
// un serveur chargé en a des milliers). Le processus d'un socket se trouve par son inode dans
// /proc/<pid>/fd ; ce parcours n'a lieu que lorsqu'un inode encore inconnu apparaît.

type linuxListen struct {
	mu    sync.Mutex
	names map[string]string // inode → processus
}

func newListenPlatform() listenPlatform { return &linuxListen{names: map[string]string{}} }

// rules : plage éphémère du noyau ; aucun port réservé tiré au démarrage n'a été vu sous Linux
// (rpc.statd tient un port TCP de la plage, déjà suivi par processus).
func (p *linuxListen) rules() keyRules {
	return keyRules{low: p.ephemeralLow, dhcpClients: true}
}

// legacyRules : version 1, même plage, clients DHCP comptés.
func (p *linuxListen) legacyRules() keyRules { return keyRules{low: p.ephemeralLow} }

func (p *linuxListen) ephemeralLow(string) uint32 {
	data, err := os.ReadFile(hostfs.Proc("sys", "net", "ipv4", "ip_local_port_range"))
	if err != nil {
		return 32768
	}
	f := strings.Fields(string(data))
	if len(f) == 0 {
		return 32768
	}
	n, err := strconv.ParseUint(f[0], 10, 32)
	if err != nil || n == 0 {
		return 32768
	}
	return uint32(n)
}

func (p *linuxListen) sockets(context.Context) ([]listenSock, error) {
	var out []listenSock
	inodes := map[string]int{}
	read := 0
	for _, f := range []struct{ file, proto, state string }{
		{"tcp", "tcp", "0A"}, {"tcp6", "tcp", "0A"}, // LISTEN
		{"udp", "udp", "07"}, {"udp6", "udp", "07"}, // sans pair
	} {
		data, err := os.ReadFile(hostfs.Proc("net", f.file))
		if err != nil {
			continue
		}
		read++
		for _, line := range strings.Split(string(data), "\n")[1:] {
			fields := strings.Fields(line)
			if len(fields) < 10 || fields[3] != f.state {
				continue
			}
			if f.proto == "udp" && !strings.HasSuffix(fields[2], ":0000") {
				continue
			}
			ipHex, portHex, ok := strings.Cut(fields[1], ":")
			if !ok {
				continue
			}
			port, err := strconv.ParseUint(portHex, 16, 16)
			if err != nil {
				continue
			}
			ip := decodeProcIP(ipHex)
			if ip == nil {
				continue
			}
			inodes[fields[9]] = len(out)
			out = append(out, listenSock{Proto: f.proto, Addr: ip, Port: uint32(port), Process: fields[9]})
		}
	}
	if read == 0 {
		return nil, os.ErrNotExist
	}
	names := p.resolve(inodes)
	for i := range out {
		out[i].Process = names[out[i].Process]
	}
	return out, nil
}

// resolve rend le nom du processus de chaque inode ; /proc n'est parcouru que si l'un d'eux est
// inconnu. Les inodes disparus sont oubliés.
func (p *linuxListen) resolve(inodes map[string]int) map[string]string {
	p.mu.Lock()
	defer p.mu.Unlock()
	missing := false
	for ino := range inodes {
		if _, ok := p.names[ino]; !ok {
			missing = true
			break
		}
	}
	if missing {
		want := map[string]bool{}
		for ino := range inodes {
			want["socket:["+ino+"]"] = true
		}
		found := map[string]string{}
		pids, _ := os.ReadDir(hostfs.Proc())
		for _, d := range pids {
			if !d.IsDir() || d.Name()[0] < '0' || d.Name()[0] > '9' {
				continue
			}
			fds, err := os.ReadDir(hostfs.Proc(d.Name(), "fd"))
			if err != nil {
				continue
			}
			for _, fd := range fds {
				link, err := os.Readlink(filepath.Join(hostfs.Proc(d.Name(), "fd"), fd.Name()))
				if err != nil || !want[link] {
					continue
				}
				comm, _ := os.ReadFile(hostfs.Proc(d.Name(), "comm"))
				found[strings.TrimSuffix(strings.TrimPrefix(link, "socket:["), "]")] = strings.TrimSpace(string(comm))
			}
		}
		for ino := range inodes {
			p.names[ino] = found[ino] // « » si introuvable (autre espace de processus) : retenu quand même
		}
	}
	for ino := range p.names {
		if _, ok := inodes[ino]; !ok {
			delete(p.names, ino)
		}
	}
	out := make(map[string]string, len(inodes))
	for ino := range inodes {
		out[ino] = p.names[ino]
	}
	return out
}
