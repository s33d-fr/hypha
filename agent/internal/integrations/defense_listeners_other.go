//go:build !linux

package integrations

import (
	"context"
	"net"
	"syscall"
	"time"

	gnet "github.com/shirou/gopsutil/v4/net"
	"github.com/shirou/gopsutil/v4/process"
)

// Hors Linux (Windows) : table des sockets du système ; plage éphémère lue dans les réglages du
// système (dynamicLow), où vivent les ports RPC dynamiques des services. Tant qu'elle n'a jamais été
// lue, le contrôle est inconnu (dynamicRange).

type otherListen struct {
	names map[int32]string
	low   *dynamicRange
}

func newListenPlatform() listenPlatform {
	return &otherListen{names: map[int32]string{}, low: &dynamicRange{read: dynamicLow}}
}

// rules : plage du système, ports réservés de System (client NFS de Windows), clients DHCP ignorés.
func (p *otherListen) rules() keyRules {
	now := time.Now()
	if known, since := p.low.load(now); !known {
		if now.Sub(since) < rangeGrace {
			return keyRules{wait: "plage de ports dynamiques du système pas encore lue"}
		}
		return keyRules{unknown: "plage de ports dynamiques du système illisible (réglages TCP et UDP)"}
	}
	return keyRules{low: p.low.get, reserved: windowsReserved, dhcpClients: true}
}

// legacyRules : version 1 (0.17.0 à 0.17.2), plage par défaut de Windows.
func (p *otherListen) legacyRules() keyRules {
	return keyRules{low: func(string) uint32 { return 49152 }}
}

func (p *otherListen) sockets(ctx context.Context) ([]listenSock, error) {
	conns, err := gnet.ConnectionsWithContext(ctx, "inet")
	if err != nil {
		return nil, err
	}
	seen := map[int32]bool{}
	var out []listenSock
	for _, c := range conns {
		var proto string
		switch {
		case c.Type == syscall.SOCK_STREAM && c.Status == "LISTEN":
			proto = "tcp"
		case c.Type == syscall.SOCK_DGRAM && c.Raddr.Port == 0:
			proto = "udp"
		default:
			continue
		}
		ip := listenIP(c.Laddr.IP, c.Family)
		if ip == nil {
			continue
		}
		seen[c.Pid] = true
		out = append(out, listenSock{Proto: proto, Addr: ip, Port: c.Laddr.Port, Process: p.name(ctx, c.Pid)})
	}
	for pid := range p.names {
		if !seen[pid] {
			delete(p.names, pid)
		}
	}
	return out, nil
}

func (p *otherListen) name(ctx context.Context, pid int32) string {
	if pid <= 0 {
		return ""
	}
	if n, ok := p.names[pid]; ok {
		return n
	}
	n := ""
	if pr, err := process.NewProcessWithContext(ctx, pid); err == nil {
		n, _ = pr.NameWithContext(ctx)
	}
	p.names[pid] = n
	return n
}

// listenIP : sous macOS, gopsutil lit lsof, qui écrit « * » pour toutes les adresses (*:22) ;
// sans cette conversion, les ports ouverts sur toutes les adresses, les plus exposés, échappaient
// au relevé (0.17.6).
func listenIP(addr string, family uint32) net.IP {
	if addr == "*" {
		if family == syscall.AF_INET6 {
			return net.IPv6unspecified
		}
		return net.IPv4zero
	}
	return net.ParseIP(addr)
}
