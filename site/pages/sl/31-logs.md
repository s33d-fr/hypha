---
id: logs
path: /sl/docs/logs/
title: Dnevniki
nav: Dnevniki
section: Opazovanje
order: 31
updated: 2026-11-19
description: "Zbirajte, iščite in nadzorujte dnevnike v HYPHA: sintaksa iskanja, fasete, vzorci, spremljanje v živo, izključitveni filtri, razčlenjevanje ob prihodu, prekrivanje, metrike iz dnevnikov."
lead: Vsi dnevniki flote na enem mestu, iskani v eni vrstici, razčlenjeni in prekriti ob prihodu, z nadzorom nad njihovo količino.
---
## Od kod prihajajo dnevniki

- **Linux**: dnevnik systemd in datoteke, navedene v `logs.files`.
- **Windows**: dnevniki dogodkov (privzeto System in Application; drugi kanali in filtri: glejte [Windows](/sl/docs/windows/)).
- **Aplikacije**: OpenTelemetry (`/v1/logs`), neposredno ali prek posrednika agenta.
- Vrstico JSON agent dekodira: `message` ali `msg`, `level` ali `severity`, ostalo kot atribute.

Glejte [nastavitev dnevnikov](/sl/docs/configuration/#logs).

{{video:2-journaux}}

## Iskanje

| Sintaksa | Učinek |
|---|---|
| `timeout connection` | vrstice, ki vsebujejo obe besedi (implicitni IN, brez razlikovanja velikih in malih črk) |
| `"exact phrase"` | fraza take, kot je |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | enakost polja; `service:shop*` za predpono |
| `@http.status_code:502` | vrednost atributa |
| `-service:sshd` | izključitev |
| `status:error OR status:critical` | eno ali drugo |

Stanja: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Stran prikaže histogram po stanju in fasete: stanje, storitev, gostitelj, vir in, kadar sta prisotna, kodo ter metodo HTTP. S klikom na vrednost se ta doda poizvedbi.

- **V živo**: nove vrstice prihajajo vsaki 2 sekundi.
- **Kontekst**: vrstice istega gostitelja in storitve okoli vrstice.
- **Vzorci**: podobna sporočila, združena v predloge (številke, identifikatorji, naslovi, poti so zamenjani), prešteta, z deležem in stanji. Klik filtrira po vzorcu.
- **Pogledi**: iskanje je mogoče shraniti in ga znova najti v meniju Pogledi.
- **Razloži**: iz podrobnosti vrstice UI S33D opiše, kaj se dogaja (glejte [Razlaga in popravilo](/sl/docs/explain-and-repair/)).

## Razčlenjevanje ob prihodu

HYPHA običajne oblike razčleni v atribute, ne da bi prepisala obstoječi atribut:

- dnevniki dostopa uvicorn, nginx in Apache (oblika combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Vrstica info s kodo HTTP 500 ali več postane napaka, s 400 ali več opozorilo. Strožje stanje, ki je že nastavljeno, se nikoli ne zniža.

## Izključitveni filtri in vzorčenje

Dnevniki dostopa in sonde zdravja pogosto tvorijo večino količine. **Nastavitve › Dnevniki** prikaže količino po storitvi in po gostitelju ter določi filtre, uporabljene ob prihodu, pred zapisom:

- **Izključi**: vrstice, ki ustrezajo poizvedbi, se zavržejo.
- **Vzorči**: ohrani se delež vrstic (na primer 10 %), izbran na stabilen način.
- Odloči prvi ustrezni filter; vrstni red spremenite z vlečenjem.
- Pred shranjevanjem predogled poda vrstice na uro, ki jih zadeva, njihov delež celote in pet primerov.
- Napake in strožjih vrstic vzorčenje nikoli ne zavrže, zavrže jih le izrecna izključitev po stanju.

S strani Dnevniki **Izključi te vrstice** vnaprej izpolni filter s trenutno poizvedbo. Zavržene vrstice se ne štejejo v vašo porabo.

## Prekrivanje občutljivih podatkov

Uporabi se ob prihodu, pred zapisom, na sporočilu in besedilnih atributih dnevnikov ter na drugih podatkih, ki lahko nosijo skrivnost: ukazne vrstice procesov, sporočilo, vir in atributi spanov, besedilo poizvedb zbirke podatkov (DBM), naslov, ime in atributi dogodka RUM, naslov in besedilo dogodka, izpis oddaljenega ukrepa. Kontekst, poslan modelu (razlaga, analiza po incidentu), prav tako gre skozi dejavna pravila, vključno s starejšimi podatki. Zunaj dnevnikov se pravilo uporabi brez svojega obsega, ki je poizvedba po dnevnikih. Prekriti podatki postanejo `[masqué:<rule>]`.

| Pravilo | Kaj prekrije | Stanje v novem prostoru |
|---|---|---|
| `secrets` | žetoni Bearer, `password=…`, gesla, podana kot argumenti (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) ali v naslovu URL (`postgresql://account:…@host`), ključi AWS, GitHub in Slack, ključi HYPHA, JWT, zasebni ključi PEM | vklopljeno |
| `credit_card` | številke kartic (preverjanje Luhn) | ponujeno |
| `iban` | IBAN | ponujeno |
| `email` | naslovi e-pošte | ponujeno |
| `phone_fr` | francoske telefonske številke | ponujeno |
| `ipv4_public` | javni naslovi IPv4 | ponujeno |
| `fr_nir` | francoske številke socialnega zavarovanja | ponujeno |

Skrbnik vklopi pravila in preizkusi vzorčno besedilo v **Nastavitve › Dnevniki**.

Pravilo po meri je regularni izraz, ki ga motor RE2 izvaja v linearnem času: nobena vrstica, ne glede na dolžino, ne upočasni sprejema. RE2 nima povratnih sklicev (`\1`) in nima pogleda naprej ali nazaj (`(?=…)`, `(?<=…)`), njegovi `\w`, `\d` in `\b` pa ustrezajo samo ASCII. Zavrnjen izraz se zavrne ob shranjevanju, z razlogom; že shranjeno pravilo, ki se ne prevede več, se prezre, o tem pa poroča dogodek (vir `hypha`). Trditve sintetičnih testov uporabljajo isti motor, agentov.

## Metrike iz dnevnikov

Poizvedba po dnevnikih lahko napaja metriko: število vrstic ali porazdelitev atributa (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), po skupinah. Te metrike se izrisujejo in nanje se alarmira kot na vsako drugo, ostanejo pa tudi po koncu hrambe dnevnikov.

## Napake aplikacij

Vrstica napake s sledjo sklada (Python, Java, Go, Node) ali atributoma `error.kind` in `error.stack` napaja stran **Napake**, skupaj z napakami iz sledi in brskalnikov. Glejte [Sledi](/sl/docs/traces/#error-tracking).

## Hramba

Hramba je odvisna od paketa: glejte [cenik](/sl/pricing/). Pri samostojnem gostovanju jo nastavite sami.
