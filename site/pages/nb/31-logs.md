---
id: logs
path: /nb/docs/logs/
title: Logger
nav: Logger
section: Observer
order: 31
updated: 2026-11-19
description: "Samle inn, søk i og kontroller logger i HYPHA: søkesyntaks, fasetter, mønstre, direkte oppfølging, utelukkelsesfiltre, tolking ved ankomst, maskering, loggbaserte metrikker."
lead: Alle loggene i serverparken på ett sted, søkbare på én linje, tolket og maskert ved ankomst, med kontroll over volumet.
---
## Hvor loggene kommer fra

- **Linux**: systemd-journalen og filene som er deklarert i `logs.files`.
- **Windows**: hendelseslogger (System og Application som standard; andre kanaler og filtre: se [Windows](/nb/docs/windows/)).
- **Applikasjoner**: OpenTelemetry (`/v1/logs`), direkte eller via agentens relé.
- En JSON-linje dekodes av agenten: `message` eller `msg`, `level` eller `severity`, resten som attributter.

Se [konfigurasjon av logger](/nb/docs/configuration/#logs).

{{video:2-journaux}}

## Søk

| Syntaks | Virkning |
|---|---|
| `timeout connection` | linjer som inneholder begge ordene (implisitt OG, uavhengig av store og små bokstaver) |
| `"exact phrase"` | frasen slik den står |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | likhet på et felt; `service:shop*` for et prefiks |
| `@http.status_code:502` | verdien til et attributt |
| `-service:sshd` | utelukkelse |
| `status:error OR status:critical` | den ene eller den andre |

Statuser: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Siden viser histogrammet etter status og fasettene: status, tjeneste, vert, kilde og, når de finnes, HTTP-kode og metode. Et klikk på en verdi legger den til i spørringen.

- **Direkte**: nye linjer kommer hvert 2. sekund.
- **Kontekst**: linjene fra samme vert og tjeneste rundt en linje.
- **Mønstre**: lignende meldinger gruppert i maler (tall, identifikatorer, adresser og stier erstattet), telt, med andel og statuser. Et klikk filtrerer på mønsteret.
- **Visninger**: et søk kan lagres og finnes igjen i menyen Visninger.
- **Forklar**: fra detaljene til en linje beskriver S33Ds KI hva som skjer (se [Forklar og reparer](/nb/docs/explain-and-repair/)).

## Tolking ved ankomst

HYPHA tolker vanlige formater til attributter, uten å overskrive et eksisterende attributt:

- tilgangslogger fra uvicorn, nginx og Apache (formatet combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

En info-linje med en HTTP-kode på 500 eller mer blir en feil, 400 eller mer en advarsel. En alvorligere status som allerede er satt, senkes aldri.

## Utelukkelsesfiltre og sampling

Tilgangslogger og helseprober utgjør ofte mesteparten av volumet. **Innstillinger › Logger** viser volumet per tjeneste og per vert, og setter filtre som brukes ved ankomst, før skriving:

- **Utelukk**: linjer som treffer spørringen forkastes.
- **Sampl**: en andel av linjene beholdes (for eksempel 10 %), trukket på en stabil måte.
- Det første filteret som treffer, avgjør; endre rekkefølgen ved å dra.
- Før lagring gir forhåndsvisningen antall linjer per time som berøres, andelen av totalen og fem eksempler.
- Feil og alvorligere linjer forkastes aldri av sampling, bare av en uttrykkelig utelukkelse på status.

Fra siden Logger fyller **Utelukk disse linjene** ut et filter med gjeldende spørring. Forkastede linjer teller ikke i forbruket ditt.

## Maskering av sensitive data

Brukes ved ankomst, før skriving, på meldingen og tekstattributtene i logger, og på andre data som kan inneholde en hemmelighet: kommandolinjer for prosesser, melding, ressurs og attributter for span, spørringstekst fra databaser (DBM), adresse, navn og attributter for RUM-hendelser, tittel og tekst for hendelser, utdata fra fjernhandlinger. Konteksten som sendes til modellen (forklaring, etteranalyse) går også gjennom de aktive reglene, eldre data inkludert. Utenfor logger gjelder en regel uten omfang, som er en loggspørring. Maskerte data blir `[masqué:<rule>]`.

| Regel | Hva den maskerer | Tilstand i et nytt arbeidsområde |
|---|---|---|
| `secrets` | Bearer-tokener, `password=…`, passord gitt som argumenter (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) eller i en URL (`postgresql://account:…@host`), nøkler fra AWS, GitHub og Slack, HYPHA-nøkler, JWT-er, private PEM-nøkler | på |
| `credit_card` | kortnumre (Luhn-kontroll) | tilbudt |
| `iban` | IBAN-er | tilbudt |
| `email` | e-postadresser | tilbudt |
| `phone_fr` | franske telefonnumre | tilbudt |
| `ipv4_public` | offentlige IPv4-adresser | tilbudt |
| `fr_nir` | franske personnumre (trygdenumre) | tilbudt |

En administrator slår på reglene og tester en eksempeltekst i **Innstillinger › Logger**.

En egendefinert regel er et regulært uttrykk, kjørt av RE2-motoren i lineær tid: ingen linje, uansett hvor lang, bremser mottaket. RE2 har ingen tilbakereferanser (`\1`) og ingen lookahead eller lookbehind (`(?=…)`, `(?<=…)`), og `\w`, `\d` og `\b` treffer bare ASCII. Et uttrykk som avvises, avvises ved lagring, med årsaken; en regel som allerede er lagret og ikke lenger kompilerer, ignoreres og meldes av en hendelse (kilden `hypha`). Påstandene i syntetiske tester bruker den samme motoren, agentens.

## Loggbaserte metrikker

En loggspørring kan mate en metrikk: et antall linjer, eller fordelingen av et attributt (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), per gruppe. Disse metrikkene tegnes og varsles på som alle andre og består etter at loggenes oppbevaring er utløpt.

## Applikasjonsfeil

En feillinje med en stakksporing (Python, Java, Go, Node) eller attributtene `error.kind` og `error.stack` mater siden **Feil**, sammen med feil fra sporinger og nettlesere. Se [Sporinger](/nb/docs/traces/#error-tracking).

## Oppbevaring

Oppbevaringen avhenger av abonnementet: se [priser](/nb/pricing/). Når du driver selv, bestemmer du den.
