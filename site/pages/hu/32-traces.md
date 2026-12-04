---
id: traces
path: /hu/docs/traces/
title: Nyomkövetések, OpenTelemetry, hibák és RUM
nav: Nyomkövetések és OpenTelemetry
section: Megfigyelés
order: 32
updated: 2026-11-19
description: "Küldj OpenTelemetry nyomkövetéseket, metrikákat és naplókat a HYPHA-ba; APM, szolgáltatástérkép, hibakövetés és valós felhasználói megfigyelés (RUM)."
lead: A HYPHA beszéli az OpenTelemetryt. Az alkalmazásaid közvetlenül vagy a gazdagép ügynökén át küldik a nyomkövetéseiket, a HYPHA pedig szolgáltatásokat, késleltetéseket, hibákat és függőségi térképet vezet le belőlük.
---
## OpenTelemetry-adatok küldése

A HYPHA OTLP-t fogad HTTP-n, protobuf vagy JSON formátumban:

| Jel | Cím |
|---|---|
| Nyomkövetések | `https://hypha.s33d.fr/v1/traces` |
| Metrikák | `https://hypha.s33d.fr/v1/metrics` |
| Naplók | `https://hypha.s33d.fr/v1/logs` |

A betöltési kulcs az `X-Hypha-Api-Key` fejlécbe kerül, vagy az `Authorization: Bearer <key>` fejlécbe.

### Az ügynökön át (ajánlott)

Kapcsold be az ügynök továbbítóját: az alkalmazások a loopbackre céloznak, az ügynök hozzáadja a kulcsot, és újrapróbálkozik, ha a szerver nem érhető el.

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

### Közvetlenül

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Mit tart meg a HYPHA

- A `service.name` adja a szolgáltatást; a `host.name` a nyomkövetést az azonos nevű gazdagéphez kapcsolja.
- Egy span erőforrása az `http.route` értékből származik, ennek hiányában az `url.path` értékből, azután a `db.statement` értékből (200 karakter).
- Az OTLP „error” státuszú span hiba.
- OTLP-metrikák: a mérők (gauge) és az összegek pontokká válnak (egy kumulatív összegből ráta lesz); egy hisztogram `.count`, `.sum`, `.avg` értéket és közelítő `.p50`, `.p95`, `.p99` kvantiliseket ad.

## APM

{{video:3-traces}}

- **Szolgáltatások**: az egyes szolgáltatások átbocsátása, hibaaránya, p50, p95 és p99 késleltetése.
- **Szolgáltatásoldal**: műveletek, erőforrások, grafikonok, ráhelyezett telepítések, kapcsolt naplók és monitorok.
- **Nyomkövetések**: szűrés szolgáltatás, művelet, státusz és minimális időtartam szerint; a nyomkövetés vízesésként jelenik meg a spanjeivel, attribútumaival, eseményeivel és kapcsolt naplóival.
- **Szolgáltatástérkép**: a spanekből rajzolt függőségek (egy szolgáltatás, amely másikat hív, egy adatbázis, egy külső szolgáltatás), állapot szerint színezve.
- **Szolgáltatáskatalógus**: az egyes szolgáltatások csapata, szintje, hivatkozásai (üzemeltetési kézikönyv, tárhely, dokumentáció, csevegés), monitorai, SLO-i és hibái. A kézikönyv hivatkozása megjelenik a monitorai értesítéseiben.

Monitorsablonok: egy szolgáltatás HTTP 5xx hibái, p95 késleltetés, új alkalmazáshiba.

## Hibakövetés

A **Hibák** oldal a hasonló hibákat problémákba (issue) csoportosítja:

- az `exception` eseményt hordozó hibás spanek (`exception.type`, `exception.message`, `exception.stacktrace`);
- a veremnyomot (Python, Java, Go, Node) vagy az `error.kind` és `error.stack` attribútumokat hordozó hibás naplósorok;
- a RUM által jelentett JavaScript-hibák.

Egy probléma ujjlenyomata figyelembe veszi az eredetet, a szolgáltatást, a típust és a verem első öt keretét, sorszámok és értékek nélkül. Minden probléma mutatja a vermét, a hisztogramját és a legutóbbi előfordulásait a hozzájuk tartozó nyomkövetéssel vagy sorral. Egy megoldott probléma, amely visszatér, újranyílik, és „regresszióként” jelölődik. Gombok: **Megoldva**, **Mellőzés** és **Magyarázd el**.

## RUM: valós felhasználói megfigyelés

Hozz létre egy alkalmazást a **RUM** oldalon, majd add hozzá a szkriptjét az oldalaidhoz:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Opcionális attribútumok: `data-env`, `data-version`, `data-sample` (a követett munkamenetek hányada, 0-tól 1-ig), `data-full-url` (`true` a teljes cím megtartásához, a lekérdezéssel együtt).

A függőségmentes szkript gyűjti az oldalmegtekintéseket és a betöltési idejüket, az LCP, CLS és INP webes vitális mutatókat, a JavaScript-hibákat és az egy másodpercnél lassabb erőforrásokat. Nem állít be sütit: a munkamenet a lapon él (`sessionStorage`), és 30 perc tétlenség után lejár. A RUM oldal megtekintéseket, munkameneteket, hibákat, a webes vitális mutatók 75. percentilisét és a leglassabb oldalakat mutatja.

A kliens token csak a RUM-események küldését nyitja meg: megjelenhet nyilvános oldalon. Hogy ne legyen elég az adataid más webhelyről való feltöltéséhez, add meg az alkalmazás **engedélyezett eredeteit** (Telepítés lap, soronként egy, `https://www.example.com`): bármely más eredetről érkező küldést ekkor elutasít a rendszer. Minden alkalmazás legfeljebb napi 5 millió eseményt kap a hosztolt szolgáltatáson.
