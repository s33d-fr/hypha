package integrations

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/state"
)

// ── Appareils jamais vus sur une box (0.17.3) ────────────────────────────────────────────────
//
// Le nombre d'appareils d'une box varie quand elle oublie puis réapprend un appareil connu, et la
// date de première vue que donne la box (FirstSeen de la Livebox) repart alors à zéro : ni l'un ni
// l'autre ne dit qu'un appareil est nouveau. L'agent garde donc, sur l'hôte seulement, l'empreinte
// salée de l'adresse MAC de chaque appareil vu (fichier appareils-<box>.json du dossier d'état,
// protégé comme un secret), et compte ceux qu'il n'avait jamais vus : box.devices.new = appareils
// vus pour la première fois depuis une heure. Le premier relevé pose la liste sans rien compter.
// Une empreinte absente des relevés depuis 180 jours est oubliée. L'empreinte d'une adresse MAC
// n'est pas anonyme : elle ne quitte jamais l'hôte.

const (
	devicesNewWindow = time.Hour
	devicesRetention = 180 * 24 * time.Hour
	devicesTouch     = 24 * time.Hour // date de dernière vue réécrite au plus une fois par jour
)

type devicesFile struct {
	Salt    string             `json:"salt"`
	Devices map[string]seenDev `json:"devices"`
}

type seenDev struct {
	First int64 `json:"first,omitempty"` // 0 : appareil du premier relevé
	Last  int64 `json:"last"`
}

type seenDevices struct {
	store  *state.Store
	file   string
	f      *devicesFile
	loaded bool
}

func newSeenDevices(store *state.Store, box string) *seenDevices {
	return &seenDevices{store: store, file: "appareils-" + box + ".json"}
}

// devID : identifiant d'un appareil (adresse MAC, à défaut la clé que donne la box), en minuscules.
func devID(mac, fallback string) string {
	if id := strings.ToLower(strings.TrimSpace(mac)); id != "" {
		return id
	}
	return strings.ToLower(strings.TrimSpace(fallback))
}

func (s *seenDevices) load() {
	if s.loaded {
		return
	}
	s.loaded = true
	if s.store == nil {
		return
	}
	var f devicesFile
	if err := s.store.ReadJSON(s.file, &f); err == nil && f.Salt != "" && f.Devices != nil {
		s.f = &f
	}
}

func (s *seenDevices) save() error {
	if s.store == nil || s.store.ReadOnly {
		return nil
	}
	data, err := json.MarshalIndent(s.f, "", "  ")
	if err != nil {
		return err
	}
	return s.store.WriteSecret(s.file, data)
}

func (s *seenDevices) hash(id string) string {
	h := sha256.Sum256([]byte(s.f.Salt + "|" + id))
	return hex.EncodeToString(h[:16])
}

// observe tient la liste à jour avec un relevé complet des appareils.
func (s *seenDevices) observe(now time.Time, ids []string) error {
	s.load()
	if len(ids) == 0 {
		return nil
	}
	t := now.Unix()
	if s.f == nil {
		salt := make([]byte, 16)
		if _, err := rand.Read(salt); err != nil {
			return err
		}
		s.f = &devicesFile{Salt: hex.EncodeToString(salt), Devices: map[string]seenDev{}}
		for _, id := range ids {
			s.f.Devices[s.hash(id)] = seenDev{Last: t}
		}
		return s.save()
	}
	dirty := false
	for _, id := range ids {
		h := s.hash(id)
		d, ok := s.f.Devices[h]
		switch {
		case !ok:
			s.f.Devices[h] = seenDev{First: t, Last: t}
			dirty = true
		case t-d.Last >= int64(devicesTouch/time.Second):
			d.Last = t
			s.f.Devices[h] = d
			dirty = true
		}
	}
	for h, d := range s.f.Devices {
		if t-d.Last > int64(devicesRetention/time.Second) {
			delete(s.f.Devices, h)
			dirty = true
		}
	}
	if !dirty {
		return nil
	}
	return s.save()
}

// fresh : appareils vus pour la première fois depuis une heure.
func (s *seenDevices) fresh(now time.Time) int {
	s.load()
	if s.f == nil {
		return 0
	}
	n := 0
	for _, d := range s.f.Devices {
		if d.First > 0 && now.Unix()-d.First < int64(devicesNewWindow/time.Second) {
			n++
		}
	}
	return n
}
