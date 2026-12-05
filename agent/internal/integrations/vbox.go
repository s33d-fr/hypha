package integrations

import (
	"bufio"
	"bytes"
	"context"
	"encoding/xml"
	"io"
	"os"
	vpath "path"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/shirou/gopsutil/v4/process"

	"s33d.fr/hypha/agent/internal/config"
	"s33d.fr/hypha/agent/internal/hostfs"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// VirtualBox : VM déclarées (VirtualBox.xml de chaque compte, fichiers .vbox pour le
// démarrage automatique) et VM en marche (processus VBoxHeadless, VirtualBoxVM…).
//
// Mesures par VM (`vm_metrics`, `resources`, § 53) : le processeur se lit au processus de la VM
// (temps CPU rapporté aux vCPU, ce que voit l'hyperviseur) ; le réseau et le disque aux
// compteurs publics de VirtualBox (`debugvm statistics`, lecture seule) ; l'état par
// `list --long runningvms`. Les compteurs /TM/CPU ne servent pas : sur un hôte Windows,
// l'inactivité du système invité y tombe dans « Other » (92 % lus pour 1 % réel, 30/11).
//
// VBoxManage ne se lance pas dans l'unité de l'agent (PrivateTmp) : il n'y verrait pas la socket
// du VBoxSVC du propriétaire des VM et en démarrerait un second sur la même conf. Il tourne dans
// une unité passagère (systemd-run) sous le compte des VM, bornée, et seulement quand une de ses
// VM est en marche : son VBoxSVC tourne déjà, l'agent n'en démarre aucun.
type VirtualBox struct {
	cfg  config.VirtualBoxConfig
	det  detector
	reg  cache[[]vbVM]
	pub  *resourcePublisher
	host string
	run  func(ctx context.Context, user, home string, keys []string) ([]byte, error)
	proc func(ctx context.Context) map[string]float64
	prev map[string]vbCounters
}

func newVirtualBox(cfg config.VirtualBoxConfig, d Deps) *VirtualBox {
	host, _ := os.Hostname()
	v := &VirtualBox{cfg: cfg, det: detector{mode: cfg.Enabled}, pub: newResourcePublisher(d), host: host,
		proc: vmProcesses, prev: map[string]vbCounters{}}
	v.run = runVBoxManage
	return v
}

func (v *VirtualBox) name() string          { return "virtualbox" }
func (v *VirtualBox) close()                {}
func (v *VirtualBox) period() time.Duration { return 60 * time.Second }

type vbVM struct {
	name, uuid, user, home string
	src                    string // fichier .vbox
	autostart, aborted     bool
	saved                  bool
	cpus                   int
	memMB                  int
}

type vbMachine struct {
	Name      string `xml:"name,attr"`
	StateFile string `xml:"stateFile,attr"`
	Aborted   string `xml:"aborted,attr"`
	Autostart struct {
		Enabled string `xml:"enabled,attr"`
	} `xml:"Autostart"`
	Hardware struct {
		CPU struct {
			Count int `xml:"count,attr"`
		} `xml:"CPU"`
		Memory struct {
			RAMSize int `xml:"RAMSize,attr"`
		} `xml:"Memory"`
	} `xml:"Hardware"`
}

// parseVBoxRegistry lit VirtualBox.xml : uuid et chemin de chaque VM déclarée.
func parseVBoxRegistry(data []byte) ([][2]string, error) {
	var doc struct {
		Entries []struct {
			UUID string `xml:"uuid,attr"`
			Src  string `xml:"src,attr"`
		} `xml:"Global>MachineRegistry>MachineEntry"`
	}
	if err := xml.Unmarshal(data, &doc); err != nil {
		return nil, err
	}
	var out [][2]string
	for _, e := range doc.Entries {
		out = append(out, [2]string{normUUID(e.UUID), e.Src})
	}
	return out, nil
}

// parseVBoxMachine lit un fichier .vbox : nom, démarrage automatique, arrêt brutal (« aborted »),
// état sauvegardé, vCPU et mémoire.
func parseVBoxMachine(data []byte) (vbMachine, error) {
	var doc struct {
		Machine vbMachine `xml:"Machine"`
	}
	err := xml.Unmarshal(data, &doc)
	return doc.Machine, err
}

func normUUID(s string) string { return strings.ToLower(strings.Trim(s, "{} ")) }

type vbHome struct{ xml, home string }

// vboxHomes rend les VirtualBox.xml des comptes de l'hôte (ou du seul compte de la conf) et le
// dossier personnel réel de chacun (hors préfixe /host d'un agent en conteneur).
func vboxHomes(user string) map[string]vbHome {
	out := map[string]vbHome{}
	var homes [][3]string // compte, dossier lu, dossier réel
	if runtime.GOOS == "windows" {
		dirs, _ := filepath.Glob(filepath.Join(os.Getenv("SystemDrive")+`\`, "Users", "*"))
		for _, d := range dirs {
			homes = append(homes, [3]string{filepath.Base(d), d, d})
		}
	} else {
		data, _ := os.ReadFile(hostfs.Etc("passwd"))
		for _, l := range strings.Split(string(data), "\n") {
			f := strings.Split(l, ":")
			if len(f) >= 7 && f[5] != "" && f[5] != "/" && !strings.HasSuffix(f[6], "nologin") && !strings.HasSuffix(f[6], "false") {
				homes = append(homes, [3]string{f[0], hostfs.Root(f[5]), f[5]})
			}
		}
	}
	for _, h := range homes {
		if user != "" && !strings.EqualFold(h[0], user) {
			continue
		}
		for _, rel := range []string{".config/VirtualBox/VirtualBox.xml", ".VirtualBox/VirtualBox.xml"} {
			p := filepath.Join(h[1], filepath.FromSlash(rel))
			if _, err := os.Stat(p); err == nil {
				out[h[0]] = vbHome{xml: p, home: h[2]}
				break
			}
		}
	}
	return out
}

func (v *VirtualBox) registry() ([]vbVM, error) {
	homes := vboxHomes(v.cfg.User)
	if len(homes) == 0 {
		return nil, errNoData
	}
	var out []vbVM
	for user, hm := range homes {
		data, err := os.ReadFile(hm.xml)
		if err != nil {
			continue
		}
		entries, err := parseVBoxRegistry(data)
		if err != nil {
			continue
		}
		for _, e := range entries {
			vm := vbVM{uuid: e[0], user: user, home: hm.home}
			src := e[1]
			if !filepath.IsAbs(src) {
				src = filepath.Join(filepath.Dir(hm.xml), src)
			} else {
				src = hostfs.Root(src)
			}
			vm.src = src
			vm.fill(src)
			out = append(out, vm)
		}
	}
	if len(out) == 0 {
		return nil, errNoData
	}
	sort.Slice(out, func(i, j int) bool { return out[i].name < out[j].name })
	return out, nil
}

// fill lit le .vbox : il change à chaque arrêt et démarrage (aborted, état sauvegardé).
func (vm *vbVM) fill(src string) {
	if md, err := os.ReadFile(src); err == nil {
		if m, err := parseVBoxMachine(md); err == nil {
			vm.name, vm.autostart = m.Name, m.Autostart.Enabled == "true"
			vm.aborted, vm.saved = m.Aborted == "true", m.StateFile != ""
			vm.cpus, vm.memMB = m.Hardware.CPU.Count, m.Hardware.Memory.RAMSize
		}
	}
	if vm.name == "" {
		vm.name = strings.TrimSuffix(filepath.Base(src), filepath.Ext(src))
	}
	if vm.cpus <= 0 {
		vm.cpus = 1
	}
}

var vmProcessNames = map[string]bool{"vboxheadless": true, "virtualboxvm": true, "virtualbox": true, "vboxsdl": true}

// startvmArg rend la VM visée par « --startvm <uuid|nom> » (ou --startvm=…) d'une ligne de commande.
func startvmArg(args []string) string {
	for i, a := range args {
		switch {
		case a == "--startvm" || a == "-startvm" || a == "-s":
			if i+1 < len(args) {
				return args[i+1]
			}
		case strings.HasPrefix(a, "--startvm="):
			return strings.TrimPrefix(a, "--startvm=")
		}
	}
	return ""
}

// vmProcesses rend les VM en marche (uuid ou nom, en minuscules) et le temps CPU cumulé de leurs
// processus, en secondes (sous Windows, une VM en a trois : les enfants du durcissement).
func vmProcesses(ctx context.Context) map[string]float64 {
	out := map[string]float64{}
	ps, err := process.ProcessesWithContext(ctx)
	if err != nil {
		return out
	}
	for _, p := range ps {
		n, err := p.NameWithContext(ctx)
		if err != nil {
			continue
		}
		if !vmProcessNames[strings.TrimSuffix(strings.ToLower(n), ".exe")] {
			continue
		}
		args, err := p.CmdlineSliceWithContext(ctx)
		if err != nil {
			continue
		}
		vm := startvmArg(args)
		if vm == "" {
			continue
		}
		cpu := 0.0
		if t, err := p.TimesWithContext(ctx); err == nil {
			cpu = t.User + t.System
		}
		out[normUUID(vm)] += cpu
	}
	return out
}

// ── VBoxManage ─────────────────────────────────────────────────────────────────────────────

// vboxScript : un passage = l'état de toutes les VM en marche, puis les compteurs de chacune.
// Les VM arrivent en arguments (jamais dans le texte du script).
const vboxScript = `VBM="$1"; shift
echo "@@hypha-list"
"$VBM" list --long runningvms
for u do
  echo "@@hypha-vm $u"
  "$VBM" debugvm "$u" statistics --pattern '/Public/Storage/*|/Public/NetAdapter/*' 2>/dev/null || echo "@@hypha-err"
done`

var errNoVBoxManage = i18n.Errorf("VBoxManage introuvable")

func runVBoxManage(ctx context.Context, user, home string, keys []string) ([]byte, error) {
	vbm, ok := findTool("VBoxManage")
	if !ok {
		if vbm, ok = findTool("vboxmanage"); !ok {
			return nil, errNoVBoxManage
		}
	}
	sh, ok := findTool("sh")
	if !ok {
		return nil, i18n.Errorf("sh introuvable")
	}
	args := append([]string{"-c", vboxScript, "hypha-vbox", vbm}, keys...)
	tool := sh
	if sr, ok := findTool("systemd-run"); ok && fileExists("/run/systemd/system") && os.Geteuid() == 0 {
		pre := []string{"--quiet", "--wait", "--pipe", "--collect", "-p", "MemoryMax=256M", "-p", "CPUQuota=50%",
			"-p", "Nice=10", "-p", "IOSchedulingClass=idle", "-p", "NoNewPrivileges=yes", "-p", "ProtectSystem=full",
			"-p", "RuntimeMaxSec=50", "-E", "HOME=" + home, "-E", "LC_ALL=C"}
		if user != "" && user != "root" {
			pre = append(pre, "--uid="+user)
		}
		args = append(append(pre, sh), args...)
		tool = sr
	}
	return runTool(ctx, 55*time.Second, tool, args...)
}

type vbLive struct {
	name, uuid, state, osType string
	since                     time.Time
	cpus, memMB               int
}

// parseRunningLong lit « VBoxManage list --long runningvms » : une fiche par VM, dont seules les
// lignes de premier niveau comptent (les instantanés et partages ont aussi un « Name: »).
func parseRunningLong(out []byte) map[string]vbLive {
	res := map[string]vbLive{}
	var cur *vbLive
	flush := func() {
		if cur != nil && cur.uuid != "" {
			res[cur.uuid] = *cur
		}
	}
	sc := bufio.NewScanner(bytes.NewReader(out))
	sc.Buffer(make([]byte, 64<<10), 1<<20)
	for sc.Scan() {
		line := sc.Text()
		k, val, ok := strings.Cut(line, ":")
		if !ok || strings.HasPrefix(line, " ") || strings.HasPrefix(line, "\t") {
			continue
		}
		val = strings.TrimSpace(val)
		switch k {
		case "Name":
			flush()
			cur = &vbLive{name: val}
		case "UUID":
			if cur != nil && cur.uuid == "" {
				cur.uuid = normUUID(val)
			}
		case "Guest OS":
			if cur != nil {
				cur.osType = val
			}
		case "Number of CPUs":
			if cur != nil {
				cur.cpus, _ = strconv.Atoi(val)
			}
		case "Memory size":
			if cur != nil {
				cur.memMB, _ = strconv.Atoi(strings.TrimSuffix(val, "MB"))
			}
		case "State":
			if cur != nil {
				st, rest, _ := strings.Cut(val, " (since ")
				cur.state = strings.TrimSpace(st)
				if t, err := time.Parse("2006-01-02T15:04:05.000000000", strings.TrimSuffix(rest, ")")); err == nil {
					cur.since = t.UTC()
				}
			}
		}
	}
	flush()
	return res
}

type vbCounters struct {
	at                                time.Time
	cpu, rd, wr, rdOps, wrOps, rx, tx float64
	io                                bool
}

// parseVBoxStats lit la sortie XML de « debugvm statistics » : octets et requêtes de chaque port
// de stockage, octets de chaque carte réseau, additionnés.
func parseVBoxStats(data []byte) (c vbCounters, ok bool) {
	dec := xml.NewDecoder(bytes.NewReader(data))
	for {
		tok, err := dec.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			return c, false
		}
		se, isStart := tok.(xml.StartElement)
		if !isStart || se.Name.Local == "Statistics" {
			continue
		}
		var name, raw string
		for _, a := range se.Attr {
			switch a.Name.Local {
			case "name":
				name = a.Value
			case "c", "val":
				raw = a.Value
			}
		}
		f, err := strconv.ParseFloat(raw, 64)
		if err != nil || name == "" {
			continue
		}
		switch {
		case strings.HasPrefix(name, "/Public/Storage/"):
			switch vpath.Base(name) {
			case "BytesRead":
				c.rd += f
			case "BytesWritten":
				c.wr += f
			case "ReqsRead":
				c.rdOps += f
			case "ReqsWrite":
				c.wrOps += f
			default:
				continue
			}
		case strings.HasPrefix(name, "/Public/NetAdapter/"):
			switch vpath.Base(name) {
			case "BytesReceived":
				c.rx += f
			case "BytesTransmitted":
				c.tx += f
			default:
				continue
			}
		default:
			continue
		}
		c.io = true
	}
	return c, true
}

// splitVBoxOutput découpe la sortie du script : fiches de list --long, puis compteurs par VM.
func splitVBoxOutput(out []byte) (list []byte, stats map[string][]byte) {
	stats = map[string][]byte{}
	var cur *bytes.Buffer
	var curKey string
	var listBuf bytes.Buffer
	inList := false
	sc := bufio.NewScanner(bytes.NewReader(out))
	sc.Buffer(make([]byte, 64<<10), 4<<20)
	for sc.Scan() {
		line := sc.Text()
		switch {
		case line == "@@hypha-list":
			inList, cur = true, nil
			continue
		case strings.HasPrefix(line, "@@hypha-vm "):
			if cur != nil {
				stats[curKey] = cur.Bytes()
			}
			inList, curKey, cur = false, normUUID(strings.TrimPrefix(line, "@@hypha-vm ")), &bytes.Buffer{}
			continue
		case line == "@@hypha-err":
			cur = nil
			continue
		}
		if inList {
			listBuf.WriteString(line + "\n")
		} else if cur != nil {
			cur.WriteString(line + "\n")
		}
	}
	if cur != nil {
		stats[curKey] = cur.Bytes()
	}
	return listBuf.Bytes(), stats
}

// ── état d'une VM ──────────────────────────────────────────────────────────────────────────

// vmState : état lu (VBoxManage pour une VM en marche, .vbox sinon) et verdict du contrôle.
func vmState(vm vbVM, live *vbLive, running bool) (state string, st int, msg i18n.Msg) {
	switch {
	case live != nil:
		state = live.state
	case running:
		state = "running" // processus présent, état non lu (VBoxManage en échec)
	case vm.aborted:
		state = "aborted"
	case vm.saved:
		state = "saved"
	default:
		state = "poweroff"
	}
	switch state {
	case "running":
		return state, model.CheckOK, i18n.F("en marche")
	case "paused":
		return state, model.CheckCrit, i18n.F("en pause : la VM ne s'exécute plus")
	case "stuck", "guru meditation", "gurumeditation":
		return state, model.CheckCrit, i18n.F("bloquée par une erreur de l'hyperviseur")
	case "aborted":
		return state, model.CheckCrit, i18n.F("arrêtée brutalement")
	case "saved":
		return state, model.CheckWarn, i18n.F("suspendue (état sauvegardé)")
	case "poweroff", "powered off":
		if vm.autostart {
			return "poweroff", model.CheckWarn, i18n.F("arrêtée alors que son démarrage automatique est actif (extinction depuis le système ?)")
		}
		return "poweroff", model.CheckOK, i18n.F("arrêtée à la demande")
	case "starting", "stopping", "saving", "restoring", "live snapshotting", "snapshotting":
		return state, model.CheckOK, i18n.F("en transition (%s)", state)
	}
	return state, model.CheckWarn, i18n.F("état « %s »", state)
}

func (v *VirtualBox) isResource(name string) bool {
	for _, p := range v.cfg.Resources {
		if ok, _ := vpath.Match(p, name); ok {
			return true
		}
	}
	return false
}

func (v *VirtualBox) collect(ctx context.Context, now time.Time, b *model.SeriesBuilder, tags model.TagFunc) ([]model.Check, string) {
	if skip, st := v.det.skip(now); skip {
		return nil, st
	}
	vms, err := v.reg.get(now, 10*time.Minute, v.registry)
	if err != nil {
		_, st := v.det.failed("aucune VM VirtualBox déclarée")
		return nil, st
	}
	v.det.ok()
	perVM := (v.cfg.VMMetrics || len(v.cfg.Resources) > 0) && runtime.GOOS == "linux"
	if perVM {
		// Le .vbox dit l'arrêt brutal et l'état sauvegardé : relu à chaque passage, pas à 10 min.
		for i := range vms {
			vms[i].fill(vms[i].src)
		}
	}
	ts := model.Ms(now)
	procs := v.proc(ctx)
	keyOf := func(vm vbVM) (string, bool) {
		if _, ok := procs[vm.uuid]; ok {
			return vm.uuid, true
		}
		if _, ok := procs[strings.ToLower(vm.name)]; ok {
			return strings.ToLower(vm.name), true
		}
		return "", false
	}
	running := 0
	for _, vm := range vms {
		if _, ok := keyOf(vm); ok {
			running++
		}
	}
	b.Gauge("virtualbox.vms.total", "count", float64(len(vms)))
	b.Gauge("virtualbox.vms.running", "count", float64(running))
	msg := i18n.F("%d VM déclarée(s), %d en marche", len(vms), running)

	lives := map[string]vbLive{}
	stats := map[string][]byte{}
	var readErr i18n.Msg
	if perVM && running > 0 {
		byUser := map[string][]string{}
		homeOf := map[string]string{}
		for _, vm := range vms {
			if k, ok := keyOf(vm); ok {
				byUser[vm.user] = append(byUser[vm.user], k)
				homeOf[vm.user] = vm.home
			}
		}
		users := make([]string, 0, len(byUser))
		for u := range byUser {
			users = append(users, u)
		}
		sort.Strings(users)
		for _, u := range users {
			out, err := v.run(ctx, u, homeOf[u], byUser[u])
			if err != nil {
				readErr = i18n.FromErr(err).Truncate(200)
				continue
			}
			list, st := splitVBoxOutput(out)
			for k, l := range parseRunningLong(list) {
				lives[k] = l
			}
			for k, s := range st {
				stats[k] = s
			}
		}
	}
	if !readErr.IsZero() {
		msg = i18n.F("%s ; mesures par VM illisibles : %s", msg, readErr)
	}
	checks := []model.Check{canConnect("virtualbox", ts, true, msg, tags())}

	var resources []*cloudResource
	cur := map[string]vbCounters{}
	for _, vm := range vms {
		key, isUp := keyOf(vm)
		asRes := perVM && v.isResource(vm.name)
		if !asRes && vm.autostart {
			st, m := model.CheckOK, i18n.F("en marche")
			if !isUp {
				st, m = model.CheckCrit, i18n.F("arrêtée alors que son démarrage automatique est actif")
			} else if l, ok := lives[vm.uuid]; ok && l.state != "running" {
				_, st, m = vmState(vm, &l, true)
			}
			checks = append(checks, model.Check{TS: ts, Name: "virtualbox.vm.running", Status: st, Message: m,
				Tags: tags("vm", vm.name, "user", vm.user)})
		}
		if !perVM || (!asRes && !v.cfg.VMMetrics) {
			continue
		}
		var live *vbLive
		if l, ok := lives[vm.uuid]; ok {
			live = &l
		}
		state, st, smsg := vmState(vm, live, isUp)
		var gauges []ovhGauge
		g := func(name, unit string, val float64) {
			gauges = append(gauges, ovhGauge{name: name, unit: unit, v: val})
		}
		cpus, memMB := vm.cpus, vm.memMB
		if live != nil && live.cpus > 0 {
			cpus, memMB = live.cpus, live.memMB
		}
		g("vm.vcpus", "core", float64(cpus))
		if memMB > 0 {
			g("vm.memory", "byte", float64(memMB)*1024*1024)
		}
		var boot int64
		if isUp {
			c := vbCounters{at: now, cpu: procs[key]}
			if s, ok := stats[key]; ok {
				if sc, ok := parseVBoxStats(s); ok {
					sc.at, sc.cpu = now, c.cpu
					c = sc
				}
			}
			cur[vm.uuid] = c
			if live != nil && !live.since.IsZero() {
				boot = live.since.UnixMilli()
				g("vm.uptime", "second", math0(now.Sub(live.since).Seconds()))
			}
			if p, ok := v.prev[vm.uuid]; ok {
				el := now.Sub(p.at).Seconds()
				if el > 0 {
					if d, ok := deltaF(c.cpu, p.cpu); ok && cpus > 0 {
						g("vm.cpu.usage", "percent", round1(min(100, 100*d/el/float64(cpus))))
					}
					if c.io && p.io {
						for _, x := range []struct {
							name, unit string
							now, pr    float64
						}{{"vm.disk.read", "byte_per_second", c.rd, p.rd}, {"vm.disk.write", "byte_per_second", c.wr, p.wr},
							{"vm.disk.read_ops", "operation_per_second", c.rdOps, p.rdOps},
							{"vm.disk.write_ops", "operation_per_second", c.wrOps, p.wrOps},
							{"vm.net.rx", "byte_per_second", c.rx, p.rx}, {"vm.net.tx", "byte_per_second", c.tx, p.tx}} {
							if d, ok := deltaF(x.now, x.pr); ok {
								g(x.name, x.unit, round1(d/el))
							}
						}
					}
				}
			}
		}
		if asRes {
			r := &cloudResource{key: "virtualbox:vm:" + vm.uuid, name: vm.name,
				device: model.Device{Type: "virtual_machine", Provider: "virtualbox", DisplayName: vm.name,
					Parent: v.host, PowerState: state},
				tags:     map[string]string{"provider": "virtualbox", "virtualbox_host": v.host},
				gauges:   gauges,
				cpuCores: cpus, memTotal: uint64(max(0, memMB)) * 1024 * 1024, bootTime: boot,
				checks: []ovhCheck{{name: "vm.state", status: st, msg: smsg}}}
			if live != nil {
				r.platform = live.osType
			}
			resources = append(resources, r)
			continue
		}
		for _, x := range gauges {
			b.Gauge("virtualbox."+x.name, x.unit, x.v, "vm", vm.name)
		}
		if isUp && st != model.CheckOK && !vm.autostart {
			checks = append(checks, model.Check{TS: ts, Name: "virtualbox.vm.running", Status: st, Message: smsg,
				Tags: tags("vm", vm.name, "user", vm.user)})
		}
	}
	v.prev = cur
	if len(resources) > 0 {
		v.pub.publish(now, resources, "virtualbox", "ok")
	}
	return checks, "ok"
}

func math0(x float64) float64 {
	if x < 0 {
		return 0
	}
	return float64(int64(x))
}
