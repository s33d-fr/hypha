---
id: traces
path: /hr/docs/traces/
title: Tragovi, OpenTelemetry, pogreške i RUM
nav: Tragovi i OpenTelemetry
section: Promatranje
order: 32
updated: 2026-11-19
description: "Pošaljite OpenTelemetry tragove, metrike i dnevnike u HYPHA-u; APM, karta servisa, praćenje pogrešaka i praćenje stvarnih korisnika (RUM)."
lead: HYPHA govori OpenTelemetry. Vaše aplikacije šalju svoje tragove, izravno ili preko agenta hosta, a HYPHA iz njih izvodi servise, latencije, pogreške i kartu ovisnosti.
---
## Slanje OpenTelemetry podataka

HYPHA prima OTLP preko HTTP-a, kao protobuf ili JSON:

| Signal | Adresa |
|---|---|
| Tragovi | `https://hypha.s33d.fr/v1/traces` |
| Metrike | `https://hypha.s33d.fr/v1/metrics` |
| Dnevnici | `https://hypha.s33d.fr/v1/logs` |

Ključ za unos ide u zaglavlje `X-Hypha-Api-Key` ili `Authorization: Bearer <key>`.

### Preko agenta (preporučeno)

Uključite relej agenta: aplikacije ciljaju loopback, agent dodaje ključ i ponovno pokušava ako je poslužitelj nedostupan.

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

### Izravno

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Što HYPHA zadržava

- `service.name` određuje servis; `host.name` veže trag na host istog imena.
- Resurs spana potječe iz `http.route`, inače iz `url.path`, inače iz `db.statement` (200 znakova).
- Span sa statusom „error” OTLP-a je pogreška.
- OTLP metrike: gauge i sume postaju točke (kumulativna suma postaje stopa); histogram daje `.count`, `.sum`, `.avg` i približne kvantile `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Servisi**: propusnost, stopa pogrešaka, latencija p50, p95 i p99 svakog servisa.
- **Stranica servisa**: operacije, resursi, grafikoni, preklopljene isporuke, povezani dnevnici i monitori.
- **Tragovi**: filtriranje po servisu, operaciji, statusu i minimalnom trajanju; trag se prikazuje kao kaskada sa svojim spanovima, atributima, događajima i povezanim dnevnicima.
- **Karta servisa**: ovisnosti nacrtane iz spanova (servis koji poziva drugi, bazu podataka, vanjski servis), obojene prema stanju.
- **Katalog servisa**: tim, razina, poveznice (runbook, repozitorij, dokumentacija, chat), monitori, SLO-ovi i pogreške svakog servisa. Poveznica na runbook pojavljuje se u obavijestima njegovih monitora.

Predlošci monitora: HTTP 5xx pogreške servisa, latencija p95, nova pogreška aplikacije.

## Praćenje pogrešaka

Stranica **Pogreške** slične pogreške grupira u probleme:

- spanovi pogrešaka koji nose događaj `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- retci pogrešaka u dnevnicima koji nose stack trace (Python, Java, Go, Node) ili `error.kind` i `error.stack`;
- JavaScript pogreške koje prijavljuje RUM.

Otisak problema uzima u obzir podrijetlo, servis, vrstu i prvih pet okvira stacka, bez brojeva redaka ili vrijednosti. Svaki problem prikazuje svoj stack, svoj histogram i najnovije pojave s odgovarajućim tragom ili retkom. Riješeni problem koji se vrati ponovno se otvara i označava kao „regresija”. Gumbi **Riješi**, **Zanemari** i **Objasni**.

## RUM: praćenje stvarnih korisnika

Stvorite aplikaciju na stranici **RUM**, a zatim njezinu skriptu dodajte svojim stranicama:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Neobavezni atributi: `data-env`, `data-version`, `data-sample` (udio praćenih sesija, od 0 do 1), `data-full-url` (`true` za zadržavanje pune adrese, uključujući upit).

Skripta bez ovisnosti prikuplja prikaze stranica i njihovo vrijeme učitavanja, web vitals LCP, CLS i INP, JavaScript pogreške i resurse sporije od jedne sekunde. Ne postavlja nijedan kolačić: sesija živi u kartici (`sessionStorage`) i istječe nakon 30 minuta neaktivnosti. Stranica RUM prikazuje prikaze, sesije, pogreške, 75. percentil web vitalsa i najsporije stranice.

Token klijenta otvara samo slanje RUM događaja: može se pojaviti na javnoj stranici. Da ne bi bio dovoljan za punjenje vaših podataka s druge web stranice, deklarirajte **dopuštena porijekla** aplikacije (kartica Instalacija, po jedno u retku, `https://www.example.com`): slanje s bilo kojeg drugog porijekla tada se odbija. Svaka aplikacija na hostiranom servisu prima najviše 5 milijuna događaja na dan.
