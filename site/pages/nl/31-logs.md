---
id: logs
path: /nl/docs/logs/
title: Logboeken
nav: Logboeken
section: Observeren
order: 31
updated: 2026-11-19
description: "Logboeken verzamelen, doorzoeken en beheersen in HYPHA: zoeksyntaxis, facetten, patronen, live tail, uitsluitingsfilters, parsing bij binnenkomst, maskering, metrieken op basis van logboeken."
lead: Elk logboek van het serverpark op één plek, in één regel doorzocht, bij binnenkomst geparsed en gemaskeerd, met controle over hun volume.
---
## Waar logboeken vandaan komen

- **Linux**: het systemd-journal en de bestanden die in `logs.files` zijn gedeclareerd.
- **Windows**: gebeurtenislogboeken (standaard System en Application; andere kanalen en filters: zie [Windows](/nl/docs/windows/)).
- **Applicaties**: OpenTelemetry (`/v1/logs`), rechtstreeks of via het relay van de agent.
- Een JSON-regel wordt door de agent gedecodeerd: `message` of `msg`, `level` of `severity`, de rest als attributen.

Zie [configuratie van logboeken](/nl/docs/configuration/#logs).

{{video:2-journaux}}

## Zoeken

| Syntaxis | Effect |
|---|---|
| `timeout connection` | regels die beide woorden bevatten (impliciete EN-koppeling, hoofdletterongevoelig) |
| `"exact phrase"` | de zin zoals hij is |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | gelijkheid van een veld; `service:shop*` voor een prefix |
| `@http.status_code:502` | waarde van een attribuut |
| `-service:sshd` | uitsluiting |
| `status:error OR status:critical` | een van beide |

Statussen: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

De pagina toont het histogram per status en de facetten: status, service, host, source en, indien aanwezig, HTTP-code en -methode. Een klik op een waarde voegt die toe aan de query.

- **Live**: nieuwe regels komen elke 2 seconden binnen.
- **Context**: de regels van dezelfde host en service rond een regel.
- **Patronen**: vergelijkbare berichten gegroepeerd in sjablonen (getallen, identificaties, adressen en paden vervangen), geteld, met hun aandeel en statussen. Een klik filtert op het patroon.
- **Weergaven**: een zoekopdracht kan worden bewaard en teruggevonden in het menu Weergaven.
- **Uitleggen**: vanuit de details van een regel beschrijft de AI van S33D wat er gebeurt (zie [Uitleggen en herstellen](/nl/docs/explain-and-repair/)).

## Parsing bij binnenkomst

HYPHA parset gangbare formaten tot attributen, zonder een bestaand attribuut te overschrijven:

- toegangslogboeken van uvicorn, nginx en Apache (combined-formaat), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Een info-regel met een HTTP-code van 500 of hoger wordt een fout, van 400 of hoger een waarschuwing. Een al ingestelde ernstigere status wordt nooit verlaagd.

## Uitsluitingsfilters en sampling

Toegangslogboeken en gezondheidsprobes vormen vaak het grootste deel van het volume. **Instellingen › Logboeken** toont het volume per service en per host en stelt filters in die bij binnenkomst worden toegepast, vóór het schrijven:

- **Uitsluiten**: regels die overeenkomen met de query worden weggegooid.
- **Bemonsteren**: een deel van de regels wordt bewaard (bijvoorbeeld 10%), op een stabiele manier getrokken.
- Het eerste overeenkomende filter beslist; wijzig de volgorde door te slepen.
- Vóór het opslaan geeft de voorvertoning de betrokken regels per uur, hun aandeel in het totaal en vijf voorbeelden.
- Fouten en ernstigere regels worden nooit door sampling weggegooid, alleen door een expliciete uitsluiting op de status.

Vanaf de pagina Logboeken vult **Deze regels uitsluiten** een filter vooraf in met de huidige query. Weggegooide regels tellen niet mee in je verbruik.

## Gevoelige gegevens maskeren

Bij binnenkomst toegepast, vóór het schrijven, op het bericht en de tekstattributen van logboeken en op de andere gegevens die een geheim kunnen bevatten: opdrachtregels van processen, spanbericht, resource en attributen, querytekst van databases (DBM), adres, naam en attributen van RUM-gebeurtenissen, titel en tekst van gebeurtenissen, uitvoer van acties op afstand. De context die naar het model wordt gestuurd (uitleg, postmortem) gaat ook door de actieve regels, oudere gegevens inbegrepen. Buiten logboeken geldt een regel zonder haar bereik, dat een logquery is. Gemaskeerde gegevens worden `[masqué:<rule>]`.

| Regel | Wat ze maskeert | Status in een nieuwe omgeving |
|---|---|---|
| `secrets` | Bearer-tokens, `password=…`, wachtwoorden als argument (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) of in een URL (`postgresql://account:…@host`), sleutels van AWS, GitHub en Slack, sleutels van HYPHA, JWT’s, PEM-privésleutels | aan |
| `credit_card` | kaartnummers (Luhn-controle) | aangeboden |
| `iban` | IBAN’s | aangeboden |
| `email` | e-mailadressen | aangeboden |
| `phone_fr` | Franse telefoonnummers | aangeboden |
| `ipv4_public` | openbare IPv4-adressen | aangeboden |
| `fr_nir` | Franse sofinummers (sociale zekerheid) | aangeboden |

Een beheerder schakelt regels in en test een voorbeeldtekst in **Instellingen › Logboeken**.

Een eigen regel is een reguliere expressie, uitgevoerd door de RE2-engine in lineaire tijd: geen enkele regel, hoe lang ook, vertraagt de ontvangst. RE2 kent geen terugverwijzingen (`\1`) en geen lookahead of lookbehind (`(?=…)`, `(?<=…)`), en zijn `\w`, `\d` en `\b` komen alleen met ASCII overeen. Een geweigerde expressie wordt bij het opslaan geweigerd, met de reden; een al opgeslagen regel die niet meer compileert wordt genegeerd en gemeld door een gebeurtenis (source `hypha`). Asserties van synthetische tests gebruiken dezelfde engine, die van de agent.

## Metrieken op basis van logboeken

Een logquery kan een metriek voeden: een telling van regels, of de verdeling van een attribuut (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), per groep. Deze metrieken worden getekend en van alarmen voorzien zoals elke andere en blijven bestaan nadat de bewaartermijn van de logboeken is verstreken.

## Applicatiefouten

Een foutregel met een stacktrace (Python, Java, Go, Node) of met de attributen `error.kind` en `error.stack` voedt de pagina **Fouten**, samen met fouten uit traces en browsers. Zie [Traces](/nl/docs/traces/#error-tracking).

## Bewaartermijn

De bewaartermijn hangt af van het abonnement: zie [prijzen](/nl/pricing/). Bij zelf hosten stel je haar zelf in.
