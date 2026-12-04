package cmdb

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"s33d.fr/hypha/agent/internal/model"
)

// Lecture des sorties de macOS, sans contrainte de construction : les tests tournent partout.

// macProfile : ce que l'inventaire tire de « system_profiler -json SPHardwareDataType
// SPMemoryDataType SPNVMeDataType SPSerialATADataType ».
type macProfile struct {
	Product, Serial, Firmware, Chip string
	Memory                          []model.MemoryModule
	Disks                           []model.Disk
}

// parseSystemProfiler lit la sortie JSON de system_profiler (un tableau par type de données).
// Puce Apple : une seule entrée de mémoire, soudée (taille dans la clé SPMemoryDataType) ;
// Mac Intel : une barrette par élément de « _items ». Stockage : contrôleurs NVMe ou SATA, un
// disque par élément de « _items ».
func parseSystemProfiler(out []byte) (macProfile, error) {
	var doc map[string][]map[string]any
	if err := json.Unmarshal(out, &doc); err != nil {
		return macProfile{}, fmt.Errorf("system_profiler : %w", err)
	}
	var p macProfile
	if hw := doc["SPHardwareDataType"]; len(hw) > 0 {
		h := hw[0]
		name, ident := strings.TrimSpace(str(h["machine_name"])), strings.TrimSpace(str(h["machine_model"]))
		switch {
		case name != "" && ident != "":
			p.Product = name + " (" + ident + ")"
		case name != "":
			p.Product = name
		default:
			p.Product = ident
		}
		p.Serial = strings.TrimSpace(str(h["serial_number"]))
		p.Firmware = strings.TrimSpace(str(h["boot_rom_version"]))
		p.Chip = strings.TrimSpace(str(h["chip_type"]))
	}
	p.Memory = []model.MemoryModule{}
	for _, m := range doc["SPMemoryDataType"] {
		if size := parseSize(str(m["SPMemoryDataType"])); size > 0 {
			p.Memory = append(p.Memory, model.MemoryModule{Size: size, Type: str(m["dimm_type"])})
			continue
		}
		for _, it := range items(m) {
			size := parseSize(str(it["dimm_size"]))
			if size == 0 {
				continue // emplacement vide
			}
			p.Memory = append(p.Memory, model.MemoryModule{
				Size: size, Type: str(it["dimm_type"]), SpeedMHz: speedMHz(str(it["dimm_speed"])), Slot: str(it["_name"]),
			})
		}
	}
	p.Disks = []model.Disk{}
	for _, key := range []string{"SPNVMeDataType", "SPSerialATADataType"} {
		for _, ctrl := range doc[key] {
			for _, d := range items(ctrl) {
				name := str(d["bsd_name"])
				if name == "" {
					continue // emplacement sans disque, lecteur optique vide
				}
				dm := strings.TrimSpace(str(d["device_model"]))
				if dm == "" {
					dm = strings.TrimSpace(str(d["_name"]))
				}
				p.Disks = append(p.Disks, model.Disk{
					Name: name, Model: dm, Serial: strings.TrimSpace(str(d["device_serial"])),
					Size:       num(d["size_in_bytes"]),
					Rotational: strings.EqualFold(str(d["spsata_medium_type"]), "Rotational"),
					SMART:      macSMART(str(d["smart_status"])),
				})
			}
		}
	}
	return p, nil
}

func items(m map[string]any) []map[string]any {
	raw, _ := m["_items"].([]any)
	out := make([]map[string]any, 0, len(raw))
	for _, r := range raw {
		if it, ok := r.(map[string]any); ok {
			out = append(out, it)
		}
	}
	return out
}

// speedMHz lit « 2667 MHz » ; 0 si illisible.
func speedMHz(v string) int {
	f := strings.Fields(v)
	if len(f) == 0 {
		return 0
	}
	n, err := strconv.Atoi(f[0])
	if err != nil {
		return 0
	}
	return n
}

// macSMART : « Verified » → PASSED, « Failing » → FAILED ; « Not Supported » ou absent → inconnu.
func macSMART(v string) string {
	switch strings.ToLower(strings.TrimSpace(v)) {
	case "verified":
		return "PASSED"
	case "failing":
		return "FAILED"
	}
	return ""
}

// brewPackages lit les dossiers de Homebrew sous prefix (/opt/homebrew, /usr/local) sans lancer
// brew, qui refuse de tourner en root : Cellar/<formule>/<version> et Caskroom/<cask>/<version>.
// Une formule gardée en plusieurs versions compte une fois par version, comme dpkg ou rpm.
func brewPackages(prefix, arch string) []model.Package {
	var out []model.Package
	for _, src := range []struct{ dir, source, arch string }{
		{"Cellar", "homebrew", arch}, {"Caskroom", "homebrew-cask", ""},
	} {
		names, err := os.ReadDir(filepath.Join(prefix, src.dir))
		if err != nil {
			continue
		}
		for _, n := range names {
			if !n.IsDir() || strings.HasPrefix(n.Name(), ".") {
				continue
			}
			vers, err := os.ReadDir(filepath.Join(prefix, src.dir, n.Name()))
			if err != nil {
				continue
			}
			for _, v := range vers {
				if !v.IsDir() || strings.HasPrefix(v.Name(), ".") {
					continue
				}
				out = append(out, model.Package{Name: n.Name(), Version: v.Name(), Arch: src.arch, Source: src.source})
			}
		}
	}
	return out
}

// appBundles rend les applications de dir (« Nom.app ») et celles d'un dossier de premier
// niveau (Utilities, dossiers d'éditeur) ; « .app.disabled » et autres renommages sont écartés.
func appBundles(dir string) []string {
	var out []string
	entries, err := os.ReadDir(dir)
	if err != nil {
		return nil
	}
	for _, e := range entries {
		if !e.IsDir() || strings.HasPrefix(e.Name(), ".") {
			continue
		}
		p := filepath.Join(dir, e.Name())
		if strings.HasSuffix(e.Name(), ".app") {
			out = append(out, p)
			continue
		}
		sub, err := os.ReadDir(p)
		if err != nil {
			continue
		}
		for _, s := range sub {
			if s.IsDir() && strings.HasSuffix(s.Name(), ".app") {
				out = append(out, filepath.Join(p, s.Name()))
			}
		}
	}
	return out
}
