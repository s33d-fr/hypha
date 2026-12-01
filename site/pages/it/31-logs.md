---
id: logs
path: /it/docs/logs/
title: Log
nav: Log
section: Osservare
order: 31
updated: 2026-11-19
description: Raccogli, cerca e controlla i log in HYPHA: sintassi di ricerca, faccette, pattern, live tail, filtri di esclusione, parsing all’arrivo, mascheramento, metriche basate sui log.
lead: Tutti i log della flotta in un unico posto, cercati con una riga, analizzati e mascherati all’arrivo, con controllo sul loro volume.
---
## Da dove arrivano i log

- **Linux**: il journal di systemd e i file dichiarati in `logs.files`.
- **Windows**: registri eventi (System e Application per impostazione predefinita; altri canali e filtri: vedi [Windows](/it/docs/windows/)).
- **Applicazioni**: OpenTelemetry (`/v1/logs`), direttamente o tramite il relay dell’agente.
- Una riga JSON viene decodificata dall’agente: `message` o `msg`, `level` o `severity`, il resto come attributi.

Vedi la [configurazione dei log](/it/docs/configuration/#log).

{{video:2-journaux}}

## Ricerca

| Sintassi | Effetto |
|---|---|
| `timeout connection` | righe che contengono entrambe le parole (AND implicito, senza distinzione tra maiuscole e minuscole) |
| `"exact phrase"` | la frase così com’è |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | uguaglianza su un campo; `service:shop*` per un prefisso |
| `@http.status_code:502` | valore di un attributo |
| `-service:sshd` | esclusione |
| `status:error OR status:critical` | l’uno o l’altro |

Stati: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

La pagina mostra l’istogramma per stato e le faccette: stato, servizio, host, sorgente e, quando presenti, codice e metodo HTTP. Un clic su un valore lo aggiunge alla query.

- **Live**: le nuove righe arrivano ogni 2 secondi.
- **Contesto**: le righe dello stesso host e servizio attorno a una riga.
- **Pattern**: messaggi simili raggruppati in modelli (numeri, identificatori, indirizzi, percorsi sostituiti), contati, con la loro quota e i loro stati. Un clic filtra sul pattern.
- **Viste**: una ricerca può essere salvata e ritrovata nel menu Viste.
- **Spiega**: dai dettagli di una riga, l’IA di S33D descrive cosa sta succedendo (vedi [Spiegare e riparare](/it/docs/explain-and-repair/)).

## Parsing all’arrivo

HYPHA analizza i formati comuni in attributi, senza sovrascrivere un attributo esistente:

- log di accesso di uvicorn, nginx e Apache (formato combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Una riga info con un codice HTTP pari o superiore a 500 diventa un errore, pari o superiore a 400 un avvertimento. Uno stato più grave già impostato non viene mai abbassato.

## Filtri di esclusione e campionamento

I log di accesso e le sonde di salute costituiscono spesso la maggior parte del volume. **Impostazioni › Log** mostra il volume per servizio e per host e definisce filtri applicati all’arrivo, prima della scrittura:

- **Escludi**: le righe che corrispondono alla query vengono scartate.
- **Campiona**: viene conservata una quota delle righe (per esempio il 10%), estratta in modo stabile.
- Decide il primo filtro corrispondente; riordina trascinando.
- Prima di salvare, l’anteprima indica le righe all’ora interessate, la loro quota sul totale e cinque esempi.
- Gli errori e le righe più gravi non vengono mai scartati dal campionamento, solo da un’esclusione esplicita sullo stato.

Dalla pagina Log, **Escludi queste righe** precompila un filtro con la query corrente. Le righe scartate non contano nei tuoi consumi.

## Mascheramento dei dati sensibili

Applicato all’arrivo, prima della scrittura, al messaggio e agli attributi di testo. I dati mascherati diventano `[masqué:<rule>]`.

| Regola | Cosa maschera | Stato in un nuovo workspace |
|---|---|---|
| `secrets` | token Bearer, `password=…`, chiavi AWS, GitHub e Slack, chiavi HYPHA, JWT, chiavi private PEM | attiva |
| `credit_card` | numeri di carta (verifica di Luhn) | proposta |
| `iban` | IBAN | proposta |
| `email` | indirizzi email | proposta |
| `phone_fr` | numeri di telefono francesi | proposta |
| `ipv4_public` | indirizzi IPv4 pubblici | proposta |
| `fr_nir` | numeri di sicurezza sociale francesi | proposta |

Un amministratore attiva le regole e prova un testo di esempio in **Impostazioni › Log**.

## Metriche basate sui log

Una query sui log può alimentare una metrica: un conteggio di righe, o la distribuzione di un attributo (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), per gruppo. Queste metriche si tracciano e generano avvisi come le altre e restano dopo la fine della retention dei log.

## Errori applicativi

Una riga di errore che contiene uno stack trace (Python, Java, Go, Node) o gli attributi `error.kind` ed `error.stack` alimenta la pagina **Errori**, insieme agli errori delle tracce e dei browser. Vedi [Tracce](/it/docs/traces/#tracciamento-degli-errori).

## Retention

La retention dipende dalla formula: vedi i [prezzi](/it/pricing/). In self-hosting la imposti tu.
