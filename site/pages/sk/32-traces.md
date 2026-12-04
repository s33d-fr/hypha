---
id: traces
path: /sk/docs/traces/
title: Trasy, OpenTelemetry, chyby a RUM
nav: Trasy a OpenTelemetry
section: Sledovanie
order: 32
updated: 2026-11-19
description: Posielajte trasy, metriky a záznamy OpenTelemetry do HYPHA; APM, mapa služieb, sledovanie chýb a monitorovanie skutočných používateľov (RUM).
lead: HYPHA hovorí OpenTelemetry. Vaše aplikácie posielajú svoje trasy priamo alebo cez agenta hostiteľa a HYPHA z nich odvodzuje služby, latencie, chyby a mapu závislostí.
---
## Posielanie údajov OpenTelemetry

HYPHA prijíma OTLP cez HTTP, ako protobuf alebo JSON:

| Signál | Adresa |
|---|---|
| Trasy | `https://hypha.s33d.fr/v1/traces` |
| Metriky | `https://hypha.s33d.fr/v1/metrics` |
| Záznamy | `https://hypha.s33d.fr/v1/logs` |

Kľúč na príjem údajov sa zadáva v hlavičke `X-Hypha-Api-Key` alebo `Authorization: Bearer <key>`.

### Cez agenta (odporúčané)

Zapnite relay agenta: aplikácie mieria na loopback, agent pridá kľúč a opakuje odoslanie, ak je server nedostupný.

```yaml
otlp:
  enabled: true
  listen: 127.0.0.1:4318
```

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=shop-api
export OTEL_RESOURCE_ATTRIBUTES=deployment.environment=prod,service.version=2.14.0
```

### Priamo

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Čo HYPHA uchováva

- `service.name` určuje službu; `host.name` pripojí trasu k hostiteľovi rovnakého názvu.
- Zdroj (resource) spanu pochádza z `http.route`, inak z `url.path`, inak z `db.statement` (200 znakov).
- Span so stavom „error“ podľa OTLP je chyba.
- Metriky OTLP: meradlá a súčty sa stávajú bodmi (kumulatívny súčet sa stáva rýchlosťou); histogram dáva `.count`, `.sum`, `.avg` a približné kvantily `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Služby**: priepustnosť, miera chýb, latencie p50, p95 a p99 každej služby.
- **Stránka služby**: operácie, zdroje, grafy, prekrytia nasadení, prepojené záznamy a monitory.
- **Trasy**: filtrovanie podľa služby, operácie, stavu a minimálnej doby trvania; trasa sa zobrazuje ako vodopád so svojimi spanmi, atribútmi, udalosťami a prepojenými záznamami.
- **Mapa služieb**: závislosti vykreslené zo spanov (služba volajúca inú, databázu, externú službu), zafarbené podľa stavu.
- **Katalóg služieb**: tím, úroveň, odkazy (runbook, repozitár, dokumentácia, chat), monitory, SLO a chyby každej služby. Odkaz na runbook sa objavuje v oznámeniach jej monitorov.

Šablóny monitorov: chyby HTTP 5xx služby, latencia p95, nová chyba aplikácie.

## Sledovanie chýb

Stránka **Chyby** zoskupuje podobné chyby do problémov:

- chybové spany nesúce udalosť `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- chybové riadky záznamov nesúce výpis zásobníka (Python, Java, Go, Node) alebo `error.kind` a `error.stack`;
- chyby JavaScriptu hlásené RUM.

Odtlačok problému zohľadňuje pôvod, službu, typ a prvých päť rámcov zásobníka, bez čísel riadkov a hodnôt. Každý problém zobrazuje svoj zásobník, svoj histogram a svoje posledné výskyty s zodpovedajúcou trasou alebo riadkom. Vyriešený problém, ktorý sa vráti, sa znova otvorí a je označený „regresia“. Tlačidlá **Vyriešiť**, **Ignorovať** a **Vysvetliť**.

## RUM: monitorovanie skutočných používateľov

Vytvorte aplikáciu na stránke **RUM** a potom pridajte jej skript na svoje stránky:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Voliteľné atribúty: `data-env`, `data-version`, `data-sample` (podiel sledovaných relácií, 0 až 1), `data-full-url` (`true` na zachovanie úplnej adresy vrátane dopytu).

Skript bez závislostí zhromažďuje zobrazenia stránok a dobu ich načítania, webové vitálne funkcie LCP, CLS a INP, chyby JavaScriptu a zdroje pomalšie než jedna sekunda. Nenastavuje žiadny cookie: relácia žije v karte (`sessionStorage`) a vyprší po 30 minútach nečinnosti. Stránka RUM zobrazuje zobrazenia, relácie, chyby, 75. percentil webových vitálnych funkcií a najpomalšie stránky.

Klientsky token otvára iba odosielanie udalostí RUM: môže sa objaviť na verejnej stránke. Aby nestačil na naplnenie vašich údajov z iného webu, deklarujte **povolené pôvody** aplikácie (karta Inštalácia, jeden na riadok, `https://www.example.com`): odoslanie z akéhokoľvek iného pôvodu je potom odmietnuté. Každá aplikácia prijme na hostovanej službe najviac 5 miliónov udalostí denne.
