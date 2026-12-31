package sender

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http"
	"strconv"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
)

// Envoi groupé (contrat § 3.11) : les corps produits pendant un intervalle partent dans une seule
// requête, et le serveur rend un verdict par corps. Le rythme est donné par la boucle des métriques
// (Beat) ; ce qui arrive entre deux attend au plus batchMaxWait.
//
// Un refus de l'enveloppe ne perd aucun corps : un serveur antérieur (404), un mandataire ou un
// pare-feu qui refuse le lot ramènent l'agent aux routes simples, qui rendent leur propre verdict.
const (
	RouteBatch = "/api/v1/intake/batch"

	batchMaxWait  = 15 * time.Second
	batchBeat     = 2 * time.Second // laisse aux intégrations le temps de finir le même intervalle
	batchMaxRaw   = 3 << 20         // sous les 10 Mio décompressés du serveur
	batchMaxPart  = 1 << 20         // au-delà, le corps part seul
	batchMaxParts = 100
	queueMaxRaw   = 8 << 20 // corps non compressés en attente ; au-delà, le disque prend le relais

	batchOffAbsent  = time.Hour        // serveur sans route groupée
	batchOffRefused = 10 * time.Minute // lot refusé en chemin
)

// batchable dit si une route peut entrer dans un lot (les comptes rendus d'action partent seuls).
func batchable(route string) bool {
	switch route {
	case RouteHost, RouteMetrics, RouteLogs, RouteChecks, RouteEvents, RouteProcesses, RouteConnections,
		RouteContainers, RouteInventory, RouteSynthetics, RouteDBM:
		return true
	}
	return false
}

// Beat annonce la fin d'un intervalle de collecte : le lot en cours part peu après.
func (s *Sender) Beat() {
	select {
	case s.beat <- struct{}{}:
	default:
	}
}

func (s *Sender) batching() bool { return time.Now().UnixNano() >= s.batchOff.Load() }

func (s *Sender) stopBatching(d time.Duration) { s.batchOff.Store(time.Now().Add(d).UnixNano()) }

// worker regroupe les corps de la file et les envoie dans l'ordre où ils sont arrivés.
func (s *Sender) worker(ctx context.Context) {
	var (
		pending  []*payload
		size     int
		deadline time.Time
	)
	timer := time.NewTimer(time.Hour)
	timer.Stop()
	defer timer.Stop()
	due := func(d time.Duration) {
		if at := time.Now().Add(d); deadline.IsZero() || at.Before(deadline) {
			deadline = at
			timer.Reset(d)
		}
	}
	flush := func() {
		timer.Stop()
		deadline = time.Time{}
		ps := pending
		pending, size = nil, 0
		s.sendAll(ctx, ps)
	}
	for {
		select {
		case p, ok := <-s.queue:
			if !ok {
				flush()
				return
			}
			s.queuedRaw.Add(-int64(len(p.raw)))
			if len(pending) > 0 && (p.raw == nil || size+len(p.raw) > batchMaxRaw) {
				flush() // l'ordre d'arrivée est gardé : les positions des journaux en dépendent
			}
			pending = append(pending, p)
			size += len(p.raw)
			if p.raw == nil || p.urgent || len(pending) >= batchMaxParts || !s.batching() {
				flush()
			} else {
				due(batchMaxWait)
			}
		case <-s.beat:
			due(batchBeat)
		case <-timer.C:
			flush()
		}
	}
}

// sendAll envoie des corps : ensemble si le serveur le permet, sinon un par un.
func (s *Sender) sendAll(ctx context.Context, ps []*payload) {
	if len(ps) > 1 && s.batching() && ctx.Err() == nil && !s.inBackoff() {
		ps = s.sendBatch(ctx, ps)
	}
	for _, p := range ps {
		s.sendOne(ctx, p)
	}
}

func (s *Sender) sendOne(ctx context.Context, p *payload) {
	if ctx.Err() != nil || s.inBackoff() {
		s.toBuffer(p)
		return
	}
	gz, err := p.compressed()
	if err != nil {
		s.o.Logger.Error("compression impossible", "route", p.route, "err", err)
		return
	}
	switch s.attempt(ctx, p.route, gz) {
	case outcomeOK, outcomeDrop:
		p.done()
	case outcomeRetry, outcomeQuota:
		s.toBuffer(p)
	}
}

type partVerdict struct {
	Status   int    `json:"status"`
	Error    string `json:"error"`
	Detail   string `json:"detail"`
	Accepted int    `json:"accepted"`
	Dropped  int    `json:"dropped"`
}

// batchBody assemble le lot sans relire les corps déjà encodés.
func batchBody(ps []*payload) []byte {
	var b bytes.Buffer
	b.WriteString(`{"parts":[`)
	for i, p := range ps {
		if i > 0 {
			b.WriteByte(',')
		}
		b.WriteString(`{"route":`)
		b.WriteString(strconv.Quote(p.route))
		b.WriteString(`,"body":`)
		b.Write(p.raw)
		b.WriteByte('}')
	}
	b.WriteString(`]}`)
	return b.Bytes()
}

// sendBatch envoie un lot ; rend les corps qui doivent repartir seuls.
func (s *Sender) sendBatch(ctx context.Context, ps []*payload) (alone []*payload) {
	gz, err := compress(batchBody(ps))
	if err != nil {
		return ps
	}
	status, body, err := s.roundTrip(ctx, RouteBatch, gz)
	switch {
	case err != nil || status == http.StatusTooManyRequests || status >= 500:
		msg := refusal(status, body)
		if err != nil {
			msg = err.Error()
		}
		s.retryLater(RouteBatch, status, msg)
		for _, p := range ps {
			s.toBuffer(p)
		}
		return nil
	case status == http.StatusUnauthorized:
		// Clé inconnue : chaque route simple rendrait le même refus.
		for _, p := range ps {
			s.drop(p.route, status, refusal(status, body))
			p.done()
		}
		return nil
	case status == http.StatusNotFound || status == http.StatusMethodNotAllowed:
		s.stopBatching(batchOffAbsent)
		s.o.Logger.Info("serveur sans envoi groupé : un envoi par type de donnée", "statut", status, "nouvel_essai", batchOffAbsent)
		return ps
	}
	var r struct {
		Parts []partVerdict `json:"parts"`
	}
	if status/100 != 2 || json.Unmarshal(body, &r) != nil || len(r.Parts) != len(ps) {
		s.stopBatching(batchOffRefused)
		if s.limiter.Allow("batch-refused") {
			s.o.Logger.Warn("lot refusé : les corps repartent un par un", "statut", status, "détail", refusal(status, body), "nouvel_essai", batchOffRefused)
		}
		return ps
	}
	accepted, last := 0, partVerdict{}
	for i, v := range r.Parts {
		p := ps[i]
		switch {
		case v.Status/100 == 2:
			accepted++
			s.noteServerDropped(p.route, v.Accepted, v.Dropped)
			p.done()
		case v.Status == http.StatusTooManyRequests || v.Status >= 500:
			last = v
			s.lastErr.Store(i18n.F("%s : %s", p.route, v.text()))
			s.toBuffer(p)
		case v.Status == http.StatusNotFound || v.Status == http.StatusMethodNotAllowed:
			alone = append(alone, p) // route que ce serveur ne prend pas en lot
		default:
			s.drop(p.route, v.Status, v.text())
			p.done()
		}
	}
	if accepted > 0 {
		s.accepted(len(gz))
	} else if last.Status != 0 {
		s.retryLater(RouteBatch, last.Status, last.text())
	}
	return alone
}

func (v partVerdict) text() string {
	switch {
	case v.Error != "":
		return v.Error + " : " + v.Detail
	case v.Detail != "":
		return v.Detail
	}
	return http.StatusText(v.Status)
}

// refusal rend le motif d'une réponse d'erreur du serveur (ou le libellé du statut).
func refusal(status int, body []byte) string {
	var v partVerdict
	_ = json.Unmarshal(body, &v)
	v.Status = status
	return v.text()
}
