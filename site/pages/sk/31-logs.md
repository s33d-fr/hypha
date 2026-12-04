---
id: logs
path: /sk/docs/logs/
title: Záznamy
nav: Záznamy
section: Sledovanie
order: 31
updated: 2026-11-19
description: "Zhromažďujte, prehľadávajte a riaďte záznamy v HYPHA: syntax vyhľadávania, fasety, vzory, živé sledovanie, vylučovacie filtre, parsovanie pri príchode, maskovanie, metriky zo záznamov."
lead: Každý záznam flotily na jednom mieste, prehľadávaný jedným riadkom, pri príchode parsovaný a maskovaný, s kontrolou nad ich objemom.
---
## Odkiaľ záznamy pochádzajú

- **Linux**: žurnál systemd a súbory deklarované v `logs.files`.
- **Windows**: protokoly udalostí (predvolene System a Application; ďalšie kanály a filtre: pozrite [Windows](/sk/docs/windows/)).
- **Aplikácie**: OpenTelemetry (`/v1/logs`), priamo alebo cez relay agenta.
- Riadok JSON agent dekóduje: `message` alebo `msg`, `level` alebo `severity`, zvyšok ako atribúty.

Pozrite [konfiguráciu záznamov](/sk/docs/configuration/#logs).

{{video:2-journaux}}

## Vyhľadávanie

| Syntax | Účinok |
|---|---|
| `timeout connection` | riadky obsahujúce obe slová (implicitný logický súčin, bez rozlišovania veľkosti písmen) |
| `"exact phrase"` | fráza tak, ako je |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | rovnosť poľa; `service:shop*` pre predponu |
| `@http.status_code:502` | hodnota atribútu |
| `-service:sshd` | vylúčenie |
| `status:error OR status:critical` | jedno či druhé |

Stavy: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Stránka zobrazuje histogram podľa stavu a fasety: stav, služba, hostiteľ, zdroj a, ak sú prítomné, kód a metóda HTTP. Kliknutie na hodnotu ju pridá do dopytu.

- **Naživo**: nové riadky prichádzajú každé 2 sekundy.
- **Kontext**: riadky toho istého hostiteľa a tej istej služby okolo riadka.
- **Vzory**: podobné správy zoskupené do šablón (čísla, identifikátory, adresy a cesty nahradené), spočítané, s ich podielom a stavmi. Kliknutie filtruje podľa vzoru.
- **Zobrazenia**: vyhľadávanie možno uložiť a znova nájsť v ponuke Zobrazenia.
- **Vysvetliť**: z detailu riadka AI od S33D popíše, čo sa deje (pozrite [Vysvetlenie a oprava](/sk/docs/explain-and-repair/)).

## Parsovanie pri príchode

HYPHA parsuje bežné formáty do atribútov bez prepísania existujúceho atribútu:

- prístupové záznamy uvicorn, nginx a Apache (formát combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Riadok info s kódom HTTP 500 alebo vyšším sa stane chybou, s kódom 400 alebo vyšším upozornením. Závažnejší už nastavený stav sa nikdy neznižuje.

## Vylučovacie filtre a vzorkovanie

Prístupové záznamy a sondy zdravia často tvoria väčšinu objemu. **Nastavenia › Záznamy** ukazuje objem podľa služby a hostiteľa a nastavuje filtre použité pri príchode, pred zápisom:

- **Vylúčiť**: riadky zodpovedajúce dopytu sa zahodia.
- **Vzorkovať**: ponechá sa podiel riadkov (napríklad 10 %), vybraný stabilným spôsobom.
- Rozhoduje prvý zodpovedajúci filter; poradie zmeníte presunutím.
- Pred uložením náhľad uvedie počet dotknutých riadkov za hodinu, ich podiel na celku a päť príkladov.
- Chyby a závažnejšie riadky sa vzorkovaním nikdy nezahadzujú, iba výslovným vylúčením podľa stavu.

Na stránke Záznamy tlačidlo **Vylúčiť tieto riadky** predvyplní filter aktuálnym dopytom. Zahodené riadky sa nepočítajú do vašej spotreby.

## Maskovanie citlivých údajov

Používa sa pri príchode, pred zápisom, na správu a textové atribúty záznamov a na ďalšie údaje, ktoré môžu niesť tajný údaj: príkazové riadky procesov, správa spanu, zdroj a atribúty, text dopytov databázy (DBM), adresa, názov a atribúty udalosti RUM, názov a text udalosti, výstup vzdialenej akcie. Kontext odosielaný modelu (vysvetlenie, postmortem) tiež prechádza aktívnymi pravidlami, vrátane starších údajov. Mimo záznamov sa pravidlo používa bez svojho rozsahu, ktorým je dopyt na záznamy. Maskované údaje sa zmenia na `[masqué:<rule>]`.

| Pravidlo | Čo maskuje | Stav v novom priestore |
|---|---|---|
| `secrets` | tokeny Bearer, `password=…`, heslá zadané ako argumenty (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) alebo v URL (`postgresql://account:…@host`), kľúče AWS, GitHub a Slack, kľúče HYPHA, tokeny JWT, súkromné kľúče PEM | zapnuté |
| `credit_card` | čísla kariet (kontrola Luhn) | ponúkané |
| `iban` | čísla IBAN | ponúkané |
| `email` | e-mailové adresy | ponúkané |
| `phone_fr` | francúzske telefónne čísla | ponúkané |
| `ipv4_public` | verejné adresy IPv4 | ponúkané |
| `fr_nir` | francúzske čísla sociálneho poistenia | ponúkané |

Správca pravidlá zapína a skúša na ukážkovom texte v **Nastavenia › Záznamy**.

Vlastné pravidlo je regulárny výraz, ktorý beží v engine RE2 v lineárnom čase: žiadny riadok, nech je akokoľvek dlhý, nespomalí príjem. RE2 nemá spätné referencie (`\1`) ani lookahead či lookbehind (`(?=…)`, `(?<=…)`) a jeho `\w`, `\d` a `\b` zodpovedajú iba ASCII. Odmietnutý výraz je odmietnutý už pri uložení, s uvedením dôvodu; už uložené pravidlo, ktoré sa prestane kompilovať, sa ignoruje a oznámi ho udalosť (zdroj `hypha`). Asercie syntetických testov používajú rovnaký engine, engine agenta.

## Metriky zo záznamov

Dopyt na záznamy môže živiť metriku: počet riadkov alebo rozdelenie atribútu (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), podľa skupiny. Tieto metriky sa vykresľujú a výstrahy nad nimi sa nastavujú ako pri ktorejkoľvek inej a zostávajú aj po skončení uchovávania záznamov.

## Chyby aplikácií

Riadok chyby nesúci výpis zásobníka (Python, Java, Go, Node) alebo atribúty `error.kind` a `error.stack` živí stránku **Chyby** spolu s chybami z trás a prehliadačov. Pozrite [Trasy](/sk/docs/traces/#error-tracking).

## Uchovávanie

Uchovávanie závisí od plánu: pozrite [cenník](/sk/pricing/). Pri vlastnom hostovaní si ho nastavujete sami.
