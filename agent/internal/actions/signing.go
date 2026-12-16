package actions

import (
	"crypto/ed25519"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"strings"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

// Actions signées (revue de sécurité A2). Chaque action approuvée est signée (Ed25519) par la clé
// d'approbation de l'organisation. L'agent épingle cette clé : par actions.signing_key dans sa conf
// (méthode recommandée : la clé est lue dans Réglages › Actions), ou à défaut à la première annonce
// du serveur, gardée dans le dossier d'état (pinnedKeyFile). Une fois une clé épinglée, une action
// non signée, une signature fausse ou une clé changée valent refus (journal ERROR, compte rendu
// refused_by_agent explicite) ; l'agent vérifie les octets reçus puis n'exécute que ce qu'ils
// contiennent. Face à un serveur qui n'annonce aucune clé (0.15.x, ou sans HYPHA_SECRET), un agent
// sans clé épinglée accepte les actions non signées comme avant, et l'écrit une fois au journal.

// pinnedKeyFile : clé épinglée à la première annonce du serveur.
const pinnedKeyFile = "actions_signing_key.json"

// SigningKey : clé publique annoncée par le canal de contrôle (signing_key).
type SigningKey struct {
	KeyID     string `json:"key_id"`
	PublicKey string `json:"public_key"`
	Algorithm string `json:"algorithm"`
}

// pinnedKey : contenu de pinnedKeyFile.
type pinnedKey struct {
	KeyID     string `json:"key_id"`
	PublicKey string `json:"public_key"`
	PinnedAt  int64  `json:"pinned_at"`
}

// signedPayload : octets signés par le serveur (JSON canonique). Version 2 : geste parti sur un accord
// permanent (grant_id) ; un agent plus ancien, qui ne connaît pas ses vérifications, la refuse.
type signedPayload struct {
	V         int            `json:"v"`
	ID        int64          `json:"id"`
	OrgID     int64          `json:"org_id"`
	AgentID   string         `json:"agent_id"`
	Kind      string         `json:"kind"`
	Params    map[string]any `json:"params"`
	ExpiresAt int64          `json:"expires_at"`
	KeyID     string         `json:"key_id"`
	GrantID   int64          `json:"grant_id"` // accord permanent (§ 55), 0 : approuvé par un humain
}

// KeyID rend l'identifiant d'une clé publique (même calcul que le serveur).
func KeyID(pub ed25519.PublicKey) string {
	sum := sha256.Sum256(pub)
	return "ed25519:" + hex.EncodeToString(sum[:])[:16]
}

// ParsePublicKey lit une clé publique Ed25519 en base64 (32 octets).
func ParsePublicKey(v string) (ed25519.PublicKey, error) {
	raw, err := base64.StdEncoding.DecodeString(strings.TrimSpace(v))
	if err != nil {
		return nil, i18n.Errorf("clé publique illisible (base64 attendu) : %w", err)
	}
	if len(raw) != ed25519.PublicKeySize {
		return nil, i18n.Errorf("clé publique de %d octets (%d attendus)", len(raw), ed25519.PublicKeySize)
	}
	return ed25519.PublicKey(raw), nil
}

// loadPin lit la clé épinglée : celle de la conf, sinon celle du dossier d'état.
func (e *Executor) loadPin() {
	if v := strings.TrimSpace(e.cfg.SigningKey); v != "" {
		pub, err := ParsePublicKey(v)
		if err != nil {
			// check-config refuse déjà cette conf ; jamais de repli sur une clé du serveur.
			e.log.Error("actions.signing_key illisible : toute action sera refusée", "err", err)
			e.pinBroken = "actions.signing_key illisible : " + err.Error()
			return
		}
		e.pinned, e.pinnedID, e.pinSource = pub, KeyID(pub), "conf"
		var p pinnedKey
		if err := e.store.ReadJSON(pinnedKeyFile, &p); err == nil && p.PublicKey != "" && p.PublicKey != base64.StdEncoding.EncodeToString(pub) {
			e.log.Warn("clé d'approbation de la conf différente de celle épinglée par le serveur : la conf l'emporte",
				"conf", e.pinnedID, "dossier_etat", p.KeyID)
		}
		return
	}
	var p pinnedKey
	if err := e.store.ReadJSON(pinnedKeyFile, &p); err != nil {
		return
	}
	pub, err := ParsePublicKey(p.PublicKey)
	if err != nil {
		e.log.Error("clé d'approbation épinglée illisible : toute action sera refusée", "fichier", e.store.Path(pinnedKeyFile), "err", err)
		e.pinBroken = "clé épinglée illisible (" + e.store.Path(pinnedKeyFile) + ") : " + err.Error()
		return
	}
	e.pinned, e.pinnedID, e.pinSource = pub, KeyID(pub), "serveur"
}

// pinFrom épingle la première clé annoncée par le serveur, si aucune ne l'est et que les actions
// sont actives. Une écriture impossible laisse la clé épinglée en mémoire (journal ERROR).
func (e *Executor) pinFrom(k *SigningKey) {
	if k == nil || !e.cfg.Enabled {
		return
	}
	e.mu.Lock()
	defer e.mu.Unlock()
	if e.pinned != nil || e.pinBroken != "" {
		return
	}
	pub, err := ParsePublicKey(k.PublicKey)
	if err != nil || (k.Algorithm != "" && k.Algorithm != "ed25519") {
		e.log.Error("clé d'approbation annoncée illisible : non épinglée", "key_id", k.KeyID, "err", err)
		return
	}
	if id := KeyID(pub); k.KeyID != "" && k.KeyID != id {
		e.log.Error("clé d'approbation annoncée avec un identifiant incohérent : non épinglée", "annoncé", k.KeyID, "calculé", id)
		return
	}
	e.pinned, e.pinnedID, e.pinSource = pub, KeyID(pub), "serveur"
	data, _ := json.MarshalIndent(pinnedKey{KeyID: e.pinnedID, PublicKey: k.PublicKey, PinnedAt: time.Now().UnixMilli()}, "", "  ")
	if err := e.store.WriteSecret(pinnedKeyFile, data); err != nil {
		e.log.Error("clé d'approbation épinglée en mémoire seulement (écriture impossible)", "key_id", e.pinnedID, "err", err)
		return
	}
	e.log.Info("clé d'approbation de l'organisation épinglée (première annonce du serveur) ; épingler plutôt actions.signing_key dans la conf",
		"key_id", e.pinnedID, "fichier", e.store.Path(pinnedKeyFile))
}

// verify contrôle une action reçue ; rend le motif d'un refus, ou "". Une action signée valide est
// réécrite avec le contenu signé (geste, paramètres, échéance) : rien d'autre n'est exécuté.
func (e *Executor) verify(a *Action, announced *SigningKey) string {
	e.mu.Lock()
	pinned, pinnedID, broken := e.pinned, e.pinnedID, e.pinBroken
	e.mu.Unlock()
	if broken != "" {
		return broken + " : action refusée"
	}
	if pinned == nil {
		if a.Signature == "" && !e.warnedUnsigned.Swap(true) {
			e.log.Warn("serveur sans clé d'approbation : actions non signées acceptées comme avant (serveur 0.15.x, ou sans HYPHA_SECRET) ; épingler actions.signing_key pour les exiger")
		}
		return ""
	}
	if announced != nil && strings.TrimSpace(announced.PublicKey) != base64.StdEncoding.EncodeToString(pinned) {
		return fmt.Sprintf("clé d'approbation annoncée par le serveur (%s) différente de la clé épinglée (%s) : action refusée",
			announced.KeyID, pinnedID)
	}
	if a.Signature == "" || a.Signed == "" {
		return fmt.Sprintf("action non signée alors que la clé d'approbation %s est épinglée : refusée", pinnedID)
	}
	sig, err := base64.StdEncoding.DecodeString(a.Signature)
	if err != nil || len(sig) != ed25519.SignatureSize || !ed25519.Verify(pinned, []byte(a.Signed), sig) {
		return fmt.Sprintf("signature de l'action fausse pour la clé épinglée %s : refusée", pinnedID)
	}
	var p signedPayload
	if err := json.Unmarshal([]byte(a.Signed), &p); err != nil {
		return "contenu signé illisible : action refusée"
	}
	a.Grant = 0
	switch {
	case p.V != 1 && p.V != 2:
		return fmt.Sprintf("contenu signé de version %d inconnue : action refusée", p.V)
	case (p.V == 2) != (p.GrantID > 0):
		return "accord permanent et version du contenu signé incohérents : action refusée"
	case p.ID != a.ID:
		return fmt.Sprintf("contenu signé pour l'action %d, reçu comme %d : refusée", p.ID, a.ID)
	case !strings.EqualFold(p.AgentID, e.d.AgentID) || e.d.AgentID == "":
		return fmt.Sprintf("action signée pour l'agent %s, pas pour celui-ci : refusée", p.AgentID)
	case p.KeyID != "" && p.KeyID != pinnedID:
		return fmt.Sprintf("action signée par la clé %s, clé épinglée %s : refusée", p.KeyID, pinnedID)
	}
	a.Kind, a.Params, a.ExpiresAt, a.Grant = p.Kind, p.Params, p.ExpiresAt, p.GrantID
	return ""
}

// PinnedKeyID rend l'identifiant de la clé épinglée (vide : aucune), pour les capacités.
func (e *Executor) PinnedKeyID() string {
	e.mu.Lock()
	defer e.mu.Unlock()
	return e.pinnedID
}
