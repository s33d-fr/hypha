package cmdb

import (
	"os"
	"path/filepath"
	"sort"
	"testing"
)

// Sorties inventées au format de system_profiler -json (macOS 26 et 27).
func TestParseSystemProfilerAppleSilicon(t *testing.T) {
	out := []byte(`{
  "SPHardwareDataType" : [ {
      "_name" : "hardware_overview", "boot_rom_version" : "1234.5.6", "chip_type" : "Apple M9 Max",
      "machine_model" : "Mac99,1", "machine_name" : "Mac Studio", "number_processors" : "proc 20:12:8:0",
      "physical_memory" : "64 GB", "serial_number" : "ZZTEST0001" } ],
  "SPMemoryDataType" : [ { "dimm_manufacturer" : "Fabricant", "dimm_type" : "LPDDR6", "SPMemoryDataType" : "64 GB" } ],
  "SPNVMeDataType" : [ { "_name" : "Contrôleur", "_items" : [ {
      "_name" : "DISQUE ESSAI 2T", "bsd_name" : "disk0", "device_model" : "DISQUE ESSAI 2T", "device_serial" : "SN-ESSAI-7",
      "size" : "2 TB", "size_in_bytes" : 2000000000000, "smart_status" : "Verified" } ] } ],
  "SPSerialATADataType" : [ ]
}`)
	p, err := parseSystemProfiler(out)
	if err != nil {
		t.Fatal(err)
	}
	if p.Product != "Mac Studio (Mac99,1)" || p.Serial != "ZZTEST0001" || p.Firmware != "1234.5.6" || p.Chip != "Apple M9 Max" {
		t.Errorf("matériel : %+v", p)
	}
	if len(p.Memory) != 1 || p.Memory[0].Size != 64<<30 || p.Memory[0].Type != "LPDDR6" {
		t.Errorf("mémoire : %+v", p.Memory)
	}
	if len(p.Disks) != 1 {
		t.Fatalf("disques : %+v", p.Disks)
	}
	d := p.Disks[0]
	if d.Name != "disk0" || d.Model != "DISQUE ESSAI 2T" || d.Serial != "SN-ESSAI-7" || d.Size != 2000000000000 || d.Rotational || d.SMART != "PASSED" {
		t.Errorf("disque : %+v", d)
	}
}

func TestParseSystemProfilerIntel(t *testing.T) {
	out := []byte(`{
  "SPHardwareDataType" : [ { "machine_model" : "Macmini1,9", "machine_name" : "Mac mini", "cpu_type" : "Quad-Core Intel Core i3",
      "number_processors" : 4, "boot_rom_version" : "9.0.0.0.0" } ],
  "SPMemoryDataType" : [ { "_name" : "memory", "_items" : [
      { "_name" : "BANK 0/ChannelA-DIMM0", "dimm_size" : "8 GB", "dimm_speed" : "2400 MHz", "dimm_type" : "DDR4" },
      { "_name" : "BANK 1/ChannelB-DIMM0", "dimm_size" : "empty", "dimm_speed" : "empty", "dimm_type" : "empty" } ] } ],
  "SPNVMeDataType" : [ ],
  "SPSerialATADataType" : [ { "_name" : "Contrôleur SATA", "_items" : [
      { "_name" : "DISQUE TOURNANT", "bsd_name" : "disk1", "device_serial" : "TOUR-01", "size_in_bytes" : 1000204886016,
        "spsata_medium_type" : "Rotational", "smart_status" : "Failing" },
      { "_name" : "Lecteur optique vide" } ] } ]
}`)
	p, err := parseSystemProfiler(out)
	if err != nil {
		t.Fatal(err)
	}
	if p.Product != "Mac mini (Macmini1,9)" || p.Chip != "" {
		t.Errorf("matériel : %+v", p)
	}
	if len(p.Memory) != 1 || p.Memory[0].Size != 8<<30 || p.Memory[0].SpeedMHz != 2400 || p.Memory[0].Slot != "BANK 0/ChannelA-DIMM0" {
		t.Errorf("mémoire : %+v", p.Memory)
	}
	if len(p.Disks) != 1 || p.Disks[0].Model != "DISQUE TOURNANT" || !p.Disks[0].Rotational || p.Disks[0].SMART != "FAILED" {
		t.Errorf("disques : %+v", p.Disks)
	}
}

func TestBrewPackagesAndApps(t *testing.T) {
	root := t.TempDir()
	for _, d := range []string{
		"Cellar/outil-a/1.2.3", "Cellar/outil-a/1.3.0", "Cellar/outil-b/0.9_1", "Caskroom/appli-c/4.5", "Caskroom/.metadata/x",
		"Applications/Essai.app/Contents", "Applications/Essai.app.disabled/Contents", "Applications/Outils/Sous.app/Contents",
		"Applications/Outils/notes",
	} {
		if err := os.MkdirAll(filepath.Join(root, d), 0o755); err != nil {
			t.Fatal(err)
		}
	}
	pk := brewPackages(root, "arm64")
	var got []string
	for _, p := range pk {
		got = append(got, p.Source+":"+p.Name+"="+p.Version+"/"+p.Arch)
	}
	sort.Strings(got)
	want := []string{"homebrew-cask:appli-c=4.5/", "homebrew:outil-a=1.2.3/arm64", "homebrew:outil-a=1.3.0/arm64", "homebrew:outil-b=0.9_1/arm64"}
	if len(got) != len(want) {
		t.Fatalf("paquets : %v", got)
	}
	for i := range want {
		if got[i] != want[i] {
			t.Errorf("paquet %d : %s, attendu %s", i, got[i], want[i])
		}
	}
	apps := appBundles(filepath.Join(root, "Applications"))
	sort.Strings(apps)
	if len(apps) != 2 || filepath.Base(apps[0]) != "Essai.app" || filepath.Base(apps[1]) != "Sous.app" {
		t.Errorf("applications : %v", apps)
	}
	if brewPackages(filepath.Join(root, "absent"), "x86_64") != nil {
		t.Error("préfixe absent : rien attendu")
	}
}
