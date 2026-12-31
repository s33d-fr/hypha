// Package sender envoie les corps JSON au serveur (contrat § 3) : gzip, en-tête
// X-Hypha-Api-Key, objet "agent" ajouté à chaque corps, reprise sur 429/5xx/réseau avec
// recul exponentiel (1 s → 1 min) et tampon disque, abandon journalisé sur 400/401/403/413.
//
// Les collecteurs ne sont jamais bloqués par le réseau : Post confie le corps à une file ; un
// ouvrier regroupe les corps d'un intervalle et les envoie (batch.go), ou les range sur disque si
// le serveur ne répond pas. Un second ouvrier vide le tampon disque quand le serveur revient.
package sender

import (
	"bytes"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"crypto/subtle"
	"crypto/tls"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io"
	"log/slog"
	"math/rand/v2"
	"net"
	"net/http"
	"net/url"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"s33d.fr/hypha/agent/internal/agentlog"
	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

// Routes d'ingestion (contrat § 3).
const (
	RouteHost        = "/api/v1/intake/host"
	RouteMetrics     = "/api/v1/intake/metrics"
	RouteLogs        = "/api/v1/intake/logs"
	RouteChecks      = "/api/v1/intake/checks"
	RouteEvents      = "/api/v1/intake/events"
	RouteProcesses   = "/api/v1/intake/processes"
	RouteConnections = "/api/v1/intake/connections"
	RouteContainers  = "/api/v1/intake/containers"

	// 0.4.0 (CONTRAT-04 §§ 15, 27, 28, 29, 30).
	RouteInventory  = "/api/v1/intake/inventory"
	RouteSynthetics = "/api/v1/intake/synthetics"
	RouteDBM        = "/api/v1/intake/dbm"
	RouteControl    = "/api/v1/agent/control"
)

// RouteActionResult rend la route du compte rendu d'une action (§ 28).
func RouteActionResult(id int64) string {
	return fmt.Sprintf("/api/v1/agent/actions/%d/result", id)
}

// maxBackoff reste sous le délai de « Hôte sans nouvelles » (300 s) : après une panne courte du
// serveur, l'agent revient avant que le moniteur le déclare muet.
const (
	minBackoff     = time.Second
	maxBackoff     = time.Minute
	requestTimeout = 30 * time.Second
	queueSize      = 64
)

// Options règle l'expéditeur.
type Options struct {
	URL            string
	APIKey         string
	Agent          model.AgentInfo
	Proxy          string
	TLSSkipVerify  bool
	TLSPin         string // tls_pin : empreintes sha256// de la clé publique du serveur
	BufferDir      string
	BufferMaxBytes int64
	DryRun         bool
	Out            io.Writer // sortie du --dry-run
	Logger         *slog.Logger
}

// Sender est l'expéditeur unique de l'agent.
type Sender struct {
	o       Options
	client  *http.Client
	buf     *Buffer
	limiter *agentlog.Limiter

	queue     chan *payload
	queuedRaw atomic.Int64 // octets non compressés dans la file
	beat      chan struct{}
	batchOff  atomic.Int64 // envoi groupé coupé jusqu'à cet instant (UnixNano)

	closeMu  sync.RWMutex
	closed   bool
	workerWG sync.WaitGroup

	mu        sync.Mutex
	backoff   time.Duration
	nextTry   time.Time
	outMu     sync.Mutex
	sentBytes atomic.Int64
	dropped   atomic.Int64
	lastOK    atomic.Int64
	lastErr   atomic.Value // i18n.Msg
	// secret : secret propre de l'agent (revue A4), présenté sur toutes les requêtes une fois reçu.
	secret atomic.Value // string
}

// En-têtes de l'identité propre de l'agent (revue A4).
const (
	HeaderAgentSecret   = "X-Hypha-Agent-Secret"
	HeaderAgentFeatures = "X-Hypha-Agent-Features"
	// Features : ce que l'agent sait faire au-delà de la 0.15 ; le serveur n'émet un secret qu'à
	// un agent qui le demande.
	Features = "agent-secret, signed-actions"
)

// SetAgentSecret pose le secret propre présenté sur toutes les requêtes (vide : aucun).
func (s *Sender) SetAgentSecret(v string) { s.secret.Store(v) }

// AgentSecret rend le secret propre en usage (vide : aucun).
func (s *Sender) AgentSecret() string {
	v, _ := s.secret.Load().(string)
	return v
}

func (s *Sender) setIdentity(h http.Header) {
	if v := s.AgentSecret(); v != "" {
		h.Set(HeaderAgentSecret, v)
	}
}

// payload est un corps en route : raw pour un corps qui peut entrer dans un lot, gz pour les autres.
type payload struct {
	route     string
	raw       []byte
	gz        []byte
	urgent    bool
	onDurable func()
}

func (p *payload) compressed() ([]byte, error) {
	if p.gz == nil {
		gz, err := compress(p.raw)
		if err != nil {
			return nil, err
		}
		p.gz = gz
	}
	return p.gz, nil
}

func (p *payload) done() {
	if p.onDurable != nil {
		p.onDurable()
	}
}

// New crée l'expéditeur ; en --dry-run, ni réseau ni tampon disque.
func New(o Options) (*Sender, error) {
	s := &Sender{o: o, limiter: agentlog.NewLimiter(time.Minute), queue: make(chan *payload, queueSize), beat: make(chan struct{}, 1)}
	s.lastErr.Store(i18n.Msg{})
	if o.DryRun {
		return s, nil
	}
	tr, err := NewTransport(o.Proxy, o.TLSSkipVerify, o.TLSPin)
	if err != nil {
		return nil, err
	}
	s.client = &http.Client{
		Transport: tr,
		Timeout:   requestTimeout,
		// Une redirection transformerait le POST en GET et perdrait le corps : on la refuse
		// et on la signale (l'url de la conf est à corriger).
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
	}
	if s.buf, err = OpenBuffer(o.BufferDir, o.BufferMaxBytes); err != nil {
		return nil, fmt.Errorf("tampon disque %s : %w", o.BufferDir, err)
	}
	return s, nil
}

// NewTransport crée le transport HTTP commun (envoi, relais OTLP, mise à jour) : mandataire
// de la conf, sinon celui de l'environnement (HTTPS_PROXY), et vérification TLS réglable.
// pin (tls_pin) : la clé publique du certificat présenté par le serveur doit avoir l'une de
// ces empreintes ; la chaîne de certification n'est alors plus exigée (certificat autosigné
// ou autorité interne d'un serveur auto-hébergé), mais la clé l'est, sur chaque connexion.
func NewTransport(proxy string, skipVerify bool, pin string) (*http.Transport, error) {
	proxyFn := http.ProxyFromEnvironment
	if proxy != "" {
		u, err := url.Parse(proxy)
		if err != nil {
			return nil, fmt.Errorf("proxy %q : %w", proxy, err)
		}
		proxyFn = http.ProxyURL(u)
	}
	tc := &tls.Config{InsecureSkipVerify: skipVerify, MinVersion: tls.VersionTLS12} //nolint:gosec // choix explicite de la conf
	if strings.TrimSpace(pin) != "" {
		pins, err := ParsePins(pin)
		if err != nil {
			return nil, err
		}
		tc.InsecureSkipVerify = true //nolint:gosec // remplacé par la comparaison d'empreinte ci-dessous
		tc.VerifyConnection = func(cs tls.ConnectionState) error { return checkPin(cs, pins) }
	}
	return &http.Transport{
		Proxy:                 proxyFn,
		DialContext:           (&net.Dialer{Timeout: 10 * time.Second, KeepAlive: 30 * time.Second}).DialContext,
		TLSClientConfig:       tc,
		TLSHandshakeTimeout:   10 * time.Second,
		ResponseHeaderTimeout: requestTimeout,
		MaxIdleConns:          4,
		MaxIdleConnsPerHost:   4,
		IdleConnTimeout:       90 * time.Second,
		ForceAttemptHTTP2:     true,
	}, nil
}

// ParsePins lit tls_pin : « sha256//<base64> », plusieurs séparées par « ; » (même écriture
// que --pinnedpubkey de curl, pour qu'une seule valeur serve à l'installation et à l'agent).
func ParsePins(v string) ([][]byte, error) {
	var out [][]byte
	for _, p := range strings.Split(v, ";") {
		p = strings.TrimSpace(p)
		if p == "" {
			continue
		}
		b64, ok := strings.CutPrefix(p, "sha256//")
		if !ok {
			return nil, fmt.Errorf("tls_pin : %q ne commence pas par sha256//", p)
		}
		sum, err := base64.StdEncoding.DecodeString(b64)
		if err != nil || len(sum) != sha256.Size {
			return nil, i18n.Errorf("tls_pin : %q n'est pas une empreinte SHA-256 en base64", p)
		}
		out = append(out, sum)
	}
	if len(out) == 0 {
		return nil, i18n.Errorf("tls_pin vide")
	}
	return out, nil
}

// PinOf rend l'empreinte tls_pin d'un certificat DER (clé publique du sujet).
func PinOf(spkiDER []byte) string {
	sum := sha256.Sum256(spkiDER)
	return "sha256//" + base64.StdEncoding.EncodeToString(sum[:])
}

func checkPin(cs tls.ConnectionState, pins [][]byte) error {
	if len(cs.PeerCertificates) == 0 {
		return i18n.Errorf("tls_pin : le serveur ne présente aucun certificat")
	}
	sum := sha256.Sum256(cs.PeerCertificates[0].RawSubjectPublicKeyInfo)
	for _, p := range pins {
		if subtle.ConstantTimeCompare(sum[:], p) == 1 {
			return nil
		}
	}
	return i18n.Errorf("tls_pin : la clé du serveur (%s) n'est pas celle attendue", PinOf(cs.PeerCertificates[0].RawSubjectPublicKeyInfo))
}

// Start lance l'ouvrier d'envoi et, si drain, celui qui vide le tampon disque.
func (s *Sender) Start(ctx context.Context, drain bool) {
	if s.o.DryRun {
		return
	}
	s.workerWG.Add(1)
	go func() {
		defer s.workerWG.Done()
		s.worker(ctx)
	}()
	if drain {
		go s.drainer(ctx)
	}
}

// Close attend que la file soit vidée (envoyée ou rangée sur disque).
func (s *Sender) Close() {
	s.closeMu.Lock()
	if s.closed {
		s.closeMu.Unlock()
		return
	}
	s.closed = true
	close(s.queue)
	s.closeMu.Unlock()
	s.workerWG.Wait()
}

// Post envoie fields (plus l'objet agent) sur route. onDurable, s'il est donné, est appelé
// quand le corps est en sécurité : accepté par le serveur, rangé sur disque, ou refusé
// pour de bon (le renvoyer n'y changerait rien). Les curseurs de journaux avancent là.
// Un objet agent déjà posé dans fields est gardé : un équipement SNMP envoie sous sa propre
// identité (§ 14).
func (s *Sender) Post(route string, fields map[string]any, onDurable func()) {
	s.enqueue(route, fields, onDurable, false)
}

// PostNow envoie sans attendre la fin de l'intervalle (effet d'un geste que quelqu'un regarde).
func (s *Sender) PostNow(route string, fields map[string]any) {
	s.enqueue(route, fields, nil, true)
}

func (s *Sender) enqueue(route string, fields map[string]any, onDurable func(), urgent bool) {
	if _, ok := fields["agent"]; !ok {
		fields["agent"] = s.o.Agent
	}
	raw, err := json.Marshal(fields)
	if err != nil {
		s.o.Logger.Error("encodage JSON impossible", "route", route, "err", err)
		return
	}
	if s.o.DryRun {
		s.print(route, raw)
		if onDurable != nil {
			onDurable()
		}
		return
	}
	p := &payload{route: route, raw: raw, onDurable: onDurable, urgent: urgent}
	if !batchable(route) || len(raw) > batchMaxPart {
		if _, err := p.compressed(); err != nil {
			s.o.Logger.Error("compression impossible", "route", route, "err", err)
			return
		}
		p.raw = nil
	}

	s.closeMu.RLock()
	defer s.closeMu.RUnlock()
	if s.closed || s.queuedRaw.Load()+int64(len(p.raw)) > queueMaxRaw {
		s.toBuffer(p)
		return
	}
	s.queuedRaw.Add(int64(len(p.raw)))
	select {
	case s.queue <- p:
	default:
		// File pleine : le serveur est lent ; le disque prend le relais.
		s.queuedRaw.Add(-int64(len(p.raw)))
		s.toBuffer(p)
	}
}

func compress(raw []byte) ([]byte, error) {
	var b bytes.Buffer
	zw, _ := gzip.NewWriterLevel(&b, gzip.DefaultCompression)
	if _, err := zw.Write(raw); err != nil {
		return nil, err
	}
	if err := zw.Close(); err != nil {
		return nil, err
	}
	return b.Bytes(), nil
}

func (s *Sender) print(route string, raw []byte) {
	var pretty bytes.Buffer
	if err := json.Indent(&pretty, raw, "", "  "); err != nil {
		pretty.Write(raw)
	}
	s.outMu.Lock()
	defer s.outMu.Unlock()
	fmt.Fprintf(s.o.Out, "### POST %s (%d octets JSON)\n%s\n\n", route, len(raw), pretty.Bytes())
}

// drainer vide le tampon disque, du plus ancien au plus récent, quand le recul le permet. Un corps
// refusé pour débit ou plafond (429) fait attendre le tampon seul : les envois du moment continuent.
func (s *Sender) drainer(ctx context.Context) {
	t := time.NewTicker(time.Second)
	defer t.Stop()
	var wait time.Duration
	var next time.Time
	for {
		select {
		case <-ctx.Done():
			return
		case <-t.C:
		}
		for ctx.Err() == nil && !s.inBackoff() && !time.Now().Before(next) {
			name, route, gz, ok := s.buf.Oldest()
			if !ok {
				break
			}
			res := s.attempt(ctx, route, gz)
			if res == outcomeQuota {
				wait = min(max(2*wait, minBackoff), maxBackoff)
				next = time.Now().Add(wait)
				break
			}
			if res == outcomeRetry {
				break
			}
			wait = 0
			s.buf.Remove(name)
		}
	}
}

func (s *Sender) toBuffer(p *payload) {
	gz, err := p.compressed()
	if err != nil {
		s.dropped.Add(1)
		s.o.Logger.Error("compression impossible", "route", p.route, "err", err)
		return
	}
	evicted, err := s.buf.Put(p.route, gz)
	if evicted > 0 {
		s.dropped.Add(int64(evicted))
		if s.limiter.Allow("evict") {
			s.o.Logger.Warn("tampon disque plein : corps les plus anciens jetés", "jetés", evicted, "max_mb", s.o.BufferMaxBytes>>20)
		}
	}
	if err != nil {
		if evicted == 0 {
			s.dropped.Add(1)
		}
		if s.limiter.Allow("buffer") {
			s.o.Logger.Error("écriture dans le tampon disque impossible : corps perdu", "err", err)
		}
		return
	}
	if p.onDurable != nil {
		p.onDurable()
	}
}

type outcome int

const (
	outcomeOK outcome = iota
	outcomeRetry
	outcomeDrop
	outcomeQuota // 429 : le serveur répond, ce corps attend
)

// attempt fait un POST et classe le résultat selon le contrat.
func (s *Sender) attempt(ctx context.Context, route string, gz []byte) outcome {
	status, body, err := s.roundTrip(ctx, route, gz)
	switch {
	case err == nil && status/100 == 2:
		var v partVerdict
		_ = json.Unmarshal(body, &v)
		s.noteServerDropped(route, v.Accepted, v.Dropped)
		s.accepted(len(gz))
		return outcomeOK
	case err == nil && status == http.StatusTooManyRequests:
		msg := refusal(status, body)
		s.lastErr.Store(i18n.F("%s : %s", route, msg))
		if s.limiter.Allow("retry") {
			s.o.Logger.Warn("envoi refusé pour débit ou plafond, gardé sur disque", "route", route, "err", msg)
		}
		return outcomeQuota
	case err != nil || status >= 500:
		msg := refusal(status, body)
		if err != nil {
			msg = err.Error()
		}
		s.retryLater(route, status, msg)
		return outcomeRetry
	default:
		// 400, 401, 403, 413 (et tout autre refus) : renvoyer ne servirait à rien.
		s.drop(route, status, refusal(status, body))
		return outcomeDrop
	}
}

// accepted : le serveur a pris un envoi de n octets compressés.
func (s *Sender) accepted(n int) {
	s.sentBytes.Add(int64(n))
	s.lastOK.Store(time.Now().UnixMilli())
	s.resetBackoff()
}

// retryLater note l'échec et allonge l'attente avant tout nouvel envoi.
func (s *Sender) retryLater(route string, status int, msg string) {
	s.lastErr.Store(i18n.F("%s : %s", route, msg))
	d := s.growBackoff()
	if s.limiter.Allow("retry") {
		s.o.Logger.Warn("envoi en échec, nouvel essai plus tard", "route", route, "statut", status, "err", msg, "attente", d.Round(time.Second))
	}
}

// drop note un corps refusé pour de bon.
func (s *Sender) drop(route string, status int, detail string) {
	s.dropped.Add(1)
	s.lastErr.Store(i18n.F("%s : HTTP %d %s", route, status, detail))
	if s.limiter.Allow(fmt.Sprintf("drop-%d", status)) {
		s.o.Logger.Error("corps refusé par le serveur, abandonné", "route", route, "statut", status, "détail", detail, "conseil", hint(status))
	}
}

// noteServerDropped signale les éléments que le serveur a écartés d'un corps accepté.
func (s *Sender) noteServerDropped(route string, accepted, dropped int) {
	if dropped == 0 || !s.limiter.Allow("server-dropped") {
		return
	}
	if route == RouteLogs {
		// Le compte des journaux inclut les lignes retirées par les filtres d'exclusion de
		// l'espace (contrat § 11) : un écart y est le cas normal, pas une anomalie.
		s.o.Logger.Info("le serveur a écarté des lignes de journal (filtres d'exclusion compris)", "route", route, "acceptés", accepted, "écartés", dropped)
		return
	}
	s.o.Logger.Warn("le serveur a écarté des éléments (horodatage hors fenêtre ou élément invalide)", "route", route, "acceptés", accepted, "écartés", dropped)
}

func hint(status int) string {
	switch status {
	case http.StatusUnauthorized:
		return "clé absente ou inconnue : vérifier api_key"
	case http.StatusForbidden:
		return "clé révoquée ou de type app : créer une clé d'ingestion"
	case http.StatusRequestEntityTooLarge:
		return "corps trop gros"
	case http.StatusBadRequest:
		return "corps invalide : signaler ce message (version de l'agent et du serveur)"
	}
	if status/100 == 3 {
		return "redirection : corriger url dans la conf (https, chemin)"
	}
	return ""
}

// roundTrip fait un POST d'un corps compressé et rend le statut et la réponse.
func (s *Sender) roundTrip(ctx context.Context, route string, gz []byte) (int, []byte, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, s.o.URL+route, bytes.NewReader(gz))
	if err != nil {
		return 0, nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Content-Encoding", "gzip")
	req.Header.Set("X-Hypha-Api-Key", s.o.APIKey)
	req.Header.Set("User-Agent", "hypha-agent/"+s.o.Agent.Version)
	s.setIdentity(req.Header)
	resp, err := s.client.Do(req)
	if err != nil {
		return 0, nil, err
	}
	defer resp.Body.Close()
	body, _ := io.ReadAll(io.LimitReader(resp.Body, 256<<10))
	return resp.StatusCode, body, nil
}

// Agent rend l'objet agent des corps.
func (s *Sender) Agent() model.AgentInfo { return s.o.Agent }

// DryRun dit si l'expéditeur n'envoie rien.
func (s *Sender) DryRun() bool { return s.o.DryRun }

// Do fait une requête directe, hors file et hors tampon disque (canal de contrôle, compte
// rendu d'action) : en-têtes de clé et d'identité, corps JSON compressé s'il est donné
// (objet agent ajouté), réponse lue jusqu'à 4 Mio. Les redirections sont refusées comme
// pour les envois.
func (s *Sender) Do(ctx context.Context, method, route string, body map[string]any) (int, []byte, error) {
	if s.o.DryRun || s.client == nil {
		return 0, nil, i18n.Errorf("envoi coupé (--dry-run)")
	}
	var rd io.Reader
	if body != nil {
		if _, ok := body["agent"]; !ok {
			body["agent"] = s.o.Agent
		}
		raw, err := json.Marshal(body)
		if err != nil {
			return 0, nil, err
		}
		gz, err := compress(raw)
		if err != nil {
			return 0, nil, err
		}
		rd = bytes.NewReader(gz)
	}
	req, err := http.NewRequestWithContext(ctx, method, s.o.URL+route, rd)
	if err != nil {
		return 0, nil, err
	}
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Content-Encoding", "gzip")
	}
	req.Header.Set("Accept", "application/json")
	req.Header.Set("X-Hypha-Api-Key", s.o.APIKey)
	req.Header.Set("X-Hypha-Agent-Id", s.o.Agent.ID)
	req.Header.Set("X-Hypha-Agent-Version", s.o.Agent.Version)
	req.Header.Set("User-Agent", "hypha-agent/"+s.o.Agent.Version)
	req.Header.Set(HeaderAgentFeatures, Features)
	s.setIdentity(req.Header)
	resp, err := s.client.Do(req)
	if err != nil {
		return 0, nil, err
	}
	defer resp.Body.Close()
	data, err := io.ReadAll(io.LimitReader(resp.Body, 4<<20))
	if err != nil {
		return resp.StatusCode, nil, err
	}
	return resp.StatusCode, data, nil
}

func (s *Sender) inBackoff() bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	return time.Now().Before(s.nextTry)
}

func (s *Sender) resetBackoff() {
	s.mu.Lock()
	s.backoff, s.nextTry = 0, time.Time{}
	s.mu.Unlock()
}

// growBackoff double l'attente (1 s, 2 s, 4 s… 1 min) avec un peu d'aléa, pour que
// 50 agents ne reviennent pas tous à la même seconde après une panne du serveur.
// Les envois partis ensemble échouent ensemble : seul le premier échec allonge l'attente.
func (s *Sender) growBackoff() time.Duration {
	s.mu.Lock()
	defer s.mu.Unlock()
	if left := time.Until(s.nextTry); left > 0 {
		return left
	}
	if s.backoff == 0 {
		s.backoff = minBackoff
	} else {
		s.backoff = min(2*s.backoff, maxBackoff)
	}
	d := s.backoff + time.Duration(rand.Int64N(int64(s.backoff)/5+1))
	s.nextTry = time.Now().Add(d)
	return d
}

// Stats décrit l'activité depuis le dernier appel (métriques hypha.agent.*).
type Stats struct {
	SentBytes     int64 // octets compressés acceptés par le serveur depuis le dernier appel
	Dropped       int64 // corps abandonnés depuis le dernier appel
	BufferedBytes int64 // octets en attente dans le tampon disque
	BufferedCount int
	LastOK        time.Time
	LastError     i18n.Msg
}

// TakeStats rend les compteurs et remet à zéro ceux qui portent sur l'intervalle.
func (s *Sender) TakeStats() Stats {
	st := Stats{
		SentBytes: s.sentBytes.Swap(0),
		Dropped:   s.dropped.Swap(0),
		LastError: s.lastErr.Load().(i18n.Msg),
	}
	if ms := s.lastOK.Load(); ms > 0 {
		st.LastOK = time.UnixMilli(ms)
	}
	if s.buf != nil {
		st.BufferedCount, st.BufferedBytes = s.buf.Stats()
	}
	return st
}
