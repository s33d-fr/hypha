---
id: traces
path: /sl/docs/traces/
title: Sledi, OpenTelemetry, napake in RUM
nav: Sledi in OpenTelemetry
section: Opazovanje
order: 32
updated: 2026-11-19
description: "Pošljite sledi, metrike in dnevnike OpenTelemetry v HYPHA; APM, zemljevid storitev, sledenje napakam in spremljanje resničnih uporabnikov (RUM)."
lead: HYPHA govori OpenTelemetry. Vaše aplikacije pošiljajo svoje sledi, neposredno ali prek agenta gostitelja, HYPHA pa iz njih izpelje storitve, zakasnitve, napake in zemljevid odvisnosti.
---
## Pošiljanje podatkov OpenTelemetry

HYPHA sprejema OTLP prek HTTP, kot protobuf ali JSON:

| Signal | Naslov |
|---|---|
| Sledi | `https://hypha.s33d.fr/v1/traces` |
| Metrike | `https://hypha.s33d.fr/v1/metrics` |
| Dnevniki | `https://hypha.s33d.fr/v1/logs` |

Ključ za zajem gre v glavo `X-Hypha-Api-Key` ali `Authorization: Bearer <key>`.

### Prek agenta (priporočeno)

Vklopite posrednika agenta: aplikacije ciljajo na povratno zanko, agent doda ključ in poskusi znova, če je strežnik nedosegljiv.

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

### Neposredno

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Kaj HYPHA ohrani

- `service.name` določa storitev; `host.name` veže sled na gostitelja z istim imenom.
- Vir spana izhaja iz `http.route`, sicer iz `url.path`, sicer iz `db.statement` (200 znakov).
- Span s stanjem „error“ OTLP je napaka.
- Metrike OTLP: merilniki in vsote postanejo točke (kumulativna vsota postane stopnja); histogram da `.count`, `.sum`, `.avg` in približne kvantile `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Storitve**: prepustnost, stopnja napak, zakasnitev p50, p95 in p99 vsake storitve.
- **Stran storitve**: operacije, viri, grafi, prekrite uvedbe, povezani dnevniki in monitorji.
- **Sledi**: filtriranje po storitvi, operaciji, stanju in najmanjšem trajanju; sled je prikazana kot slap s svojimi spani, atributi, dogodki in povezanimi dnevniki.
- **Zemljevid storitev**: odvisnosti, narisane iz spanov (storitev, ki kliče drugo, zbirko podatkov, zunanjo storitev), obarvane po stanju.
- **Katalog storitev**: ekipa, raven, povezave (priročnik, repozitorij, dokumentacija, klepet), monitorji, SLO in napake vsake storitve. Povezava na priročnik se pojavi v obvestilih njenih monitorjev.

Predloge monitorjev: napake HTTP 5xx storitve, zakasnitev p95, nova napaka aplikacije.

## Sledenje napakam

Stran **Napake** podobne napake združuje v težave:

- spani napak, ki nosijo dogodek `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- vrstice napak v dnevnikih, ki nosijo sled sklada (Python, Java, Go, Node) ali `error.kind` in `error.stack`;
- napake JavaScript, ki jih sporoča RUM.

Prstni odtis težave upošteva izvor, storitev, vrsto in prvih pet okvirjev sklada, brez številk vrstic ali vrednosti. Vsaka težava prikaže svoj sklad, svoj histogram in zadnje pojavitve z ustrezno sledjo ali vrstico. Težava, ki je bila rešena in se vrne, se ponovno odpre in je označena kot „regresirana“. Gumbi **Reši**, **Prezri** in **Razloži**.

## RUM: spremljanje resničnih uporabnikov

Ustvarite aplikacijo na strani **RUM**, nato njen skript dodajte svojim stranem:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Neobvezni atributi: `data-env`, `data-version`, `data-sample` (delež spremljanih sej, od 0 do 1), `data-full-url` (`true` za ohranitev celotnega naslova, vključno s poizvedbo).

Skript brez odvisnosti zbira prikaze strani in njihov čas nalaganja, spletne vitalne kazalnike LCP, CLS in INP, napake JavaScript in vire, počasnejše od ene sekunde. Ne nastavi nobenega piškotka: seja živi v zavihku (`sessionStorage`) in poteče po 30 minutah nedejavnosti. Stran RUM prikaže oglede, seje, napake, 75. percentil spletnih vitalnih kazalnikov in najpočasnejše strani.

Žeton odjemalca odpira samo pošiljanje dogodkov RUM: lahko se pojavi na javni strani. Da ne bi zadostoval za polnjenje vaših podatkov z drugega spletnega mesta, deklarirajte **dovoljene izvore** aplikacije (zavihek Namestitev, po eden v vrstici, `https://www.example.com`): pošiljanje z vsakega drugega izvora je tedaj zavrnjeno. Vsaka aplikacija na gostovani storitvi prejme največ 5 milijonov dogodkov na dan.
