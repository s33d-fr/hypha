package integrations

import (
	"context"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/model"
)

// Sorties relevées sur VirtualBox 7.2.4 (hôte Windows, VM d'essai, 30/11/2026).
const vbListLong = `Name:                        s33d-vm-42
Encryption:                  disabled
Groups:                      /
Guest OS:                    Debian (64-bit)
UUID:                        0b5b4a1c-1111-2222-3333-444455556666
Config file:                 /srv/s33d-hosting/nvme/s33d-vm-42/s33d-vm-42.vbox
Memory size:                 2048MB
Number of CPUs:              2
State:                       running (since 2026-11-29T23:11:56.700000000)
Autostart Enabled:           enabled
NIC 1:                       MAC: 080027CBF6DE, Attachment: Bridged Interface 'eno1', Cable connected: on
Snapshots:

   Name: avant-maj (UUID: 99999999-1111-2222-3333-444455556666)

Name:                        s33d-vm-43
Guest OS:                    Ubuntu (64-bit)
UUID:                        aaaaaaaa-1111-2222-3333-444455556666
Memory size:                 4096MB
Number of CPUs:              4
State:                       paused (since 2026-11-30T01:00:00.000000000)
`

func vbStats(rd, wr, rdOps, wrOps, rx, tx int64) string {
	return fmt.Sprintf(`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<Statistics>
<Counter c="%d" unit="bytes" name="/Public/NetAdapter/0/BytesReceived"/>
<Counter c="%d" unit="bytes" name="/Public/NetAdapter/0/BytesTransmitted"/>
<U32 val="0" unit="" name="/Public/NetAdapter/0/virtio-net"/>
<Counter c="%d" unit="bytes" vis="used" name="/Public/Storage/AHCI0/Port0/BytesRead"/>
<Counter c="%d" unit="bytes" vis="used" name="/Public/Storage/AHCI0/Port0/BytesWritten"/>
<Counter c="0" unit="count" name="/Public/Storage/AHCI0/Port0/QueryBufAttempts"/>
<Counter c="%d" unit="count" vis="used" name="/Public/Storage/AHCI0/Port0/ReqsRead"/>
<Counter c="3847" unit="count" vis="used" name="/Public/Storage/AHCI0/Port0/ReqsSubmitted"/>
<Counter c="%d" unit="count" vis="used" name="/Public/Storage/AHCI0/Port0/ReqsWrite"/>
<Counter c="0" unit="count" name="/Public/Storage/AHCI0/Port1/QueryBufAttempts"/>
</Statistics>
`, rx, tx, rd, wr, rdOps, wrOps)
}

func TestVBoxParsers(t *testing.T) {
	l := parseRunningLong([]byte(vbListLong))
	a, ok := l["0b5b4a1c-1111-2222-3333-444455556666"]
	if !ok || a.name != "s33d-vm-42" || a.state != "running" || a.cpus != 2 || a.memMB != 2048 || a.osType != "Debian (64-bit)" ||
		!a.since.Equal(time.Date(2026, 11, 29, 23, 11, 56, 700000000, time.UTC)) {
		t.Fatalf("fiche 1 : %+v", a)
	}
	if b := l["aaaaaaaa-1111-2222-3333-444455556666"]; b.state != "paused" || b.cpus != 4 || len(l) != 2 {
		t.Fatalf("fiche 2 (l'instantané « Name: » ne doit pas ouvrir de fiche) : %+v %d", b, len(l))
	}
	c, ok := parseVBoxStats([]byte(vbStats(63005184, 2048, 3845, 2, 59436, 46832)))
	if !ok || !c.io || c.rd != 63005184 || c.wr != 2048 || c.rdOps != 3845 || c.wrOps != 2 || c.rx != 59436 || c.tx != 46832 {
		t.Fatalf("compteurs : %+v", c)
	}
	out := "@@hypha-list\n" + vbListLong + "@@hypha-vm 0B5B4A1C-1111-2222-3333-444455556666\n" + vbStats(1, 2, 3, 4, 5, 6) +
		"@@hypha-vm s33d-vm-43\n@@hypha-err\n"
	list, st := splitVBoxOutput([]byte(out))
	if len(parseRunningLong(list)) != 2 || len(st) != 1 {
		t.Fatalf("découpage : %d fiches, %d compteurs", len(parseRunningLong(list)), len(st))
	}
	if c, _ := parseVBoxStats(st["0b5b4a1c-1111-2222-3333-444455556666"]); c.tx != 6 {
		t.Fatalf("compteurs découpés : %+v", c)
	}
	for _, x := range []struct {
		vm      vbVM
		live    *vbLive
		running bool
		state   string
		st      int
	}{
		{vbVM{}, &vbLive{state: "running"}, true, "running", model.CheckOK},
		{vbVM{}, &vbLive{state: "paused"}, true, "paused", model.CheckCrit},
		{vbVM{}, &vbLive{state: "stuck"}, true, "stuck", model.CheckCrit},
		{vbVM{aborted: true, autostart: true}, nil, false, "aborted", model.CheckCrit},
		{vbVM{saved: true}, nil, false, "saved", model.CheckWarn},
		{vbVM{autostart: true}, nil, false, "poweroff", model.CheckWarn},
		{vbVM{}, nil, false, "poweroff", model.CheckOK},
		{vbVM{}, nil, true, "running", model.CheckOK},
	} {
		if s, st, _ := vmState(x.vm, x.live, x.running); s != x.state || st != x.st {
			t.Fatalf("%+v %+v : %s %d", x.vm, x.live, s, st)
		}
	}
}

// Deux passages à 60 s : la VM 42 (ressource) a pris 30 s de CPU sur 2 vCPU = 25 %, lu 60 Mo et
// reçu 6 Mo ; la VM 43 (en pause) est en CRIT ; la VM 44, arrêtée à la demande, publie son état ;
// « parc-01 », hors motif, reste une mesure de l'hôte, étiquetée `vm`.
func TestVBoxPerVM(t *testing.T) {
	if runtime.GOOS != "linux" {
		t.Skip("mesures par VM : Linux seulement")
	}
	dir := t.TempDir()
	write := func(name, body string) string {
		p := filepath.Join(dir, name+".vbox")
		if err := os.WriteFile(p, []byte(body), 0o600); err != nil {
			t.Fatal(err)
		}
		return p
	}
	vms := []vbVM{
		{name: "s33d-vm-42", uuid: "0b5b4a1c-1111-2222-3333-444455556666", user: "root", home: "/root", autostart: true, cpus: 2,
			src: write("42", `<VirtualBox><Machine name="s33d-vm-42"><Hardware><CPU count="2"/><Memory RAMSize="2048"/></Hardware><Autostart enabled="true"/></Machine></VirtualBox>`)},
		{name: "s33d-vm-43", uuid: "aaaaaaaa-1111-2222-3333-444455556666", user: "root", home: "/root", autostart: true, cpus: 4,
			src: write("43", `<VirtualBox><Machine name="s33d-vm-43"><Hardware><CPU count="4"/></Hardware><Autostart enabled="true"/></Machine></VirtualBox>`)},
		{name: "s33d-vm-44", uuid: "bbbbbbbb-1111-2222-3333-444455556666", user: "root", home: "/root",
			src: write("44", `<VirtualBox><Machine name="s33d-vm-44"><Hardware><CPU count="1"/><Memory RAMSize="1024"/></Hardware></Machine></VirtualBox>`)},
		{name: "parc-01", uuid: "cccccccc-1111-2222-3333-444455556666", user: "root", home: "/root", autostart: true,
			src: write("p", `<VirtualBox><Machine name="parc-01"><Hardware><CPU count="1"/></Hardware><Autostart enabled="true"/></Machine></VirtualBox>`)},
	}
	var posts []struct {
		route  string
		fields map[string]any
	}
	d := Deps{AgentID: "6c4b6a6e-0000-4000-8000-000000000001", AgentVersion: "essai", Tags: map[string]string{"env": "prod", "role": "hyperviseur"},
		Post: func(route string, f map[string]any) {
			posts = append(posts, struct {
				route  string
				fields map[string]any
			}{route, f})
		}}
	v := newVirtualBox(config.VirtualBoxConfig{Enabled: "auto", VMMetrics: true, Resources: []string{"s33d-vm-*"}}, d)
	v.host = "hyperviseur-essai"
	pass := 0
	v.proc = func(context.Context) map[string]float64 {
		return map[string]float64{"0b5b4a1c-1111-2222-3333-444455556666": 100 + float64(pass)*30,
			"aaaaaaaa-1111-2222-3333-444455556666": 50, "parc-01": 10 + float64(pass)*6}
	}
	var keys []string
	v.run = func(_ context.Context, user, home string, k []string) ([]byte, error) {
		keys = k
		if user != "root" || home != "/root" {
			t.Fatalf("compte %q %q", user, home)
		}
		return []byte("@@hypha-list\n" + vbListLong + "\nName: parc-01\nUUID: cccccccc-1111-2222-3333-444455556666\nNumber of CPUs: 1\nState: running (since 2026-11-29T20:00:00.000000000)\n" +
			"@@hypha-vm 0b5b4a1c-1111-2222-3333-444455556666\n" + vbStats(int64(pass)*60e6, 0, int64(pass)*600, 0, int64(pass)*6e6, 1000) +
			"@@hypha-vm aaaaaaaa-1111-2222-3333-444455556666\n" + vbStats(0, 0, 0, 0, 0, 0) +
			"@@hypha-vm parc-01\n" + vbStats(0, int64(pass)*1200, 0, int64(pass)*60, 0, 0)), nil
	}
	t0 := time.Date(2026, 11, 30, 2, 0, 0, 0, time.UTC)
	var checks []model.Check
	var b *model.SeriesBuilder
	for i := 0; i < 2; i++ {
		pass = i
		now := t0.Add(time.Duration(i) * time.Minute)
		v.reg = cache[[]vbVM]{at: now, value: append([]vbVM(nil), vms...)}
		posts = nil
		b = model.NewSeriesBuilder(model.Ms(now), testTags)
		checks, _ = v.collect(context.Background(), now, b, testTags)
	}
	if strings.Join(keys, ",") != "0b5b4a1c-1111-2222-3333-444455556666,aaaaaaaa-1111-2222-3333-444455556666,parc-01" {
		t.Fatalf("VM lues : %v", keys)
	}
	// Ressources : un hôte toutes les 5 min (passage 0 seulement), mesures et contrôles à chaque passage.
	gauges := map[string]float64{}
	states := map[string]string{}
	for _, p := range posts {
		agent := p.fields["agent"].(model.AgentInfo)
		switch p.route {
		case routeHost:
			t.Fatalf("fiche republiée avant 5 min : %s", agent.Hostname)
		case routeMetrics:
			for _, s := range p.fields["series"].([]model.Series) {
				if s.Tags["env"] != "prod" || s.Tags["role"] != "" || s.Tags["virtualbox_host"] != "hyperviseur-essai" {
					t.Fatalf("étiquettes de ressource : %v", s.Tags)
				}
				gauges[agent.Hostname+" "+s.Metric] = s.Points[0].Value
			}
		case routeChecks:
			for _, c := range p.fields["checks"].([]model.Check) {
				states[agent.Hostname] = fmt.Sprintf("%s %d", c.Name, c.Status)
			}
		}
	}
	for k, want := range map[string]float64{"s33d-vm-42 vm.cpu.usage": 25, "s33d-vm-42 vm.disk.read": 1e6,
		"s33d-vm-42 vm.disk.read_ops": 10, "s33d-vm-42 vm.net.rx": 1e5, "s33d-vm-42 vm.net.tx": 0, "s33d-vm-42 vm.vcpus": 2,
		"s33d-vm-42 vm.memory": 2048 * 1024 * 1024, "s33d-vm-43 vm.cpu.usage": 0, "s33d-vm-44 vm.memory": 1024 * 1024 * 1024} {
		if got, ok := gauges[k]; !ok || got != want {
			t.Fatalf("%s = %v (%v), attendu %v ; %v", k, got, ok, want, gauges)
		}
	}
	if _, ok := gauges["s33d-vm-44 vm.cpu.usage"]; ok {
		t.Fatal("VM arrêtée : pas de mesure de processeur")
	}
	if states["s33d-vm-42"] != fmt.Sprintf("vm.state %d", model.CheckOK) || states["s33d-vm-43"] != fmt.Sprintf("vm.state %d", model.CheckCrit) ||
		states["s33d-vm-44"] != fmt.Sprintf("vm.state %d", model.CheckOK) {
		t.Fatalf("états : %v", states)
	}
	// Hors motif : mesure de l'hôte étiquetée `vm`, pas de ressource.
	var parc float64 = -1
	for _, s := range b.Series() {
		if s.Metric == "virtualbox.vm.disk.write_ops" && s.Tags["vm"] == "parc-01" {
			parc = s.Points[0].Value
		}
		if strings.HasPrefix(s.Metric, "virtualbox.vm.") && strings.HasPrefix(s.Tags["vm"], "s33d-vm-") {
			t.Fatalf("une ressource ne double pas ses mesures sur l'hôte : %s %v", s.Metric, s.Tags)
		}
	}
	if parc != 1 {
		t.Fatalf("parc-01 : %v", parc)
	}
	for _, c := range checks {
		if c.Name == "virtualbox.vm.running" && strings.HasPrefix(c.Tags["vm"], "s33d-vm-") {
			t.Fatalf("contrôle d'hôte pour une ressource : %+v", c)
		}
	}
}

func TestVBoxResourcePatternValidation(t *testing.T) {
	v := newVirtualBox(config.VirtualBoxConfig{Resources: []string{"s33d-vm-*", "client-?"}}, Deps{})
	if !v.isResource("s33d-vm-12") || !v.isResource("client-a") || v.isResource("parc-01") {
		t.Fatal("motifs")
	}
}
