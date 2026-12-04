---
id: traces
path: /cs/docs/traces/
title: Trasy, OpenTelemetry, chyby a RUM
nav: Trasy a OpenTelemetry
section: Sledování
order: 32
updated: 2026-11-19
description: Posílejte trasy, metriky a záznamy OpenTelemetry do HYPHA; APM, mapa služeb, sledování chyb a monitorování skutečných uživatelů (RUM).
lead: HYPHA mluví OpenTelemetry. Vaše aplikace posílají své trasy přímo nebo přes agenta hostitele a HYPHA z nich odvozuje služby, latence, chyby a mapu závislostí.
---
## Posílání dat OpenTelemetry

HYPHA přijímá OTLP přes HTTP, jako protobuf nebo JSON:

| Signál | Adresa |
|---|---|
| Trasy | `https://hypha.s33d.fr/v1/traces` |
| Metriky | `https://hypha.s33d.fr/v1/metrics` |
| Záznamy | `https://hypha.s33d.fr/v1/logs` |

Klíč pro příjem dat se zadává v hlavičce `X-Hypha-Api-Key` nebo `Authorization: Bearer <key>`.

### Přes agenta (doporučeno)

Zapněte relay agenta: aplikace míří na loopback, agent přidá klíč a opakuje odeslání, pokud je server nedostupný.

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

### Přímo

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Co HYPHA uchovává

- `service.name` určuje službu; `host.name` připojí trasu k hostiteli téhož názvu.
- Zdroj (resource) spanu pochází z `http.route`, jinak z `url.path`, jinak z `db.statement` (200 znaků).
- Span se stavem „error“ podle OTLP je chyba.
- Metriky OTLP: měřidla a součty se stávají body (kumulativní součet se stává rychlostí); histogram dává `.count`, `.sum`, `.avg` a přibližné kvantily `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Služby**: propustnost, míra chyb, latence p50, p95 a p99 každé služby.
- **Stránka služby**: operace, zdroje, grafy, překryvy nasazení, propojené záznamy a monitory.
- **Trasy**: filtrování podle služby, operace, stavu a minimální doby trvání; trasa se zobrazuje jako vodopád se svými spany, atributy, událostmi a propojenými záznamy.
- **Mapa služeb**: závislosti vykreslené ze spanů (služba volající jinou, databázi, externí službu), obarvené podle stavu.
- **Katalog služeb**: tým, úroveň, odkazy (runbook, repozitář, dokumentace, chat), monitory, SLO a chyby každé služby. Odkaz na runbook se objevuje v oznámeních jejích monitorů.

Šablony monitorů: chyby HTTP 5xx služby, latence p95, nová chyba aplikace.

## Sledování chyb

Stránka **Chyby** seskupuje podobné chyby do problémů:

- chybové spany nesoucí událost `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- chybové řádky záznamů nesoucí výpis zásobníku (Python, Java, Go, Node) nebo `error.kind` a `error.stack`;
- chyby JavaScriptu hlášené RUM.

Otisk problému zohledňuje původ, službu, typ a prvních pět rámců zásobníku, bez čísel řádků a hodnot. Každý problém zobrazuje svůj zásobník, svůj histogram a své poslední výskyty s odpovídající trasou nebo řádkem. Vyřešený problém, který se vrátí, se znovu otevře a je označen „regrese“. Tlačítka **Vyřešit**, **Ignorovat** a **Vysvětlit**.

## RUM: monitorování skutečných uživatelů

Vytvořte aplikaci na stránce **RUM** a poté přidejte její skript na své stránky:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Volitelné atributy: `data-env`, `data-version`, `data-sample` (podíl sledovaných relací, 0 až 1), `data-full-url` (`true` pro zachování úplné adresy včetně dotazu).

Skript bez závislostí shromažďuje zobrazení stránek a dobu jejich načtení, webové vitální funkce LCP, CLS a INP, chyby JavaScriptu a zdroje pomalejší než jedna sekunda. Nenastavuje žádný cookie: relace žije v kartě (`sessionStorage`) a vyprší po 30 minutách nečinnosti. Stránka RUM zobrazuje zobrazení, relace, chyby, 75. percentil webových vitálních funkcí a nejpomalejší stránky.

Klientský token otevírá pouze odesílání událostí RUM: může se objevit na veřejné stránce. Aby nestačil k naplnění vašich dat z jiného webu, deklarujte **povolené původy** aplikace (karta Instalace, jeden na řádek, `https://www.example.com`): odeslání z jakéhokoli jiného původu je pak odmítnuto. Každá aplikace přijme na hostované službě nejvýše 5 milionů událostí denně.
