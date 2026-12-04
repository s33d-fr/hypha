---
id: traces
path: /ro/docs/traces/
title: Urme, OpenTelemetry, erori și RUM
nav: Urme și OpenTelemetry
section: Observare
order: 32
updated: 2026-11-19
description: "Trimite urme, metrici și jurnale OpenTelemetry către HYPHA; APM, hartă a serviciilor, urmărirea erorilor și monitorizarea utilizatorilor reali (RUM)."
lead: HYPHA vorbește OpenTelemetry. Aplicațiile tale îți trimit urmele, direct sau prin agentul gazdei, iar HYPHA deduce servicii, latențe, erori și o hartă a dependențelor.
---
## Trimite date OpenTelemetry

HYPHA primește OTLP peste HTTP, ca protobuf sau JSON:

| Semnal | Adresă |
|---|---|
| Urme | `https://hypha.s33d.fr/v1/traces` |
| Metrici | `https://hypha.s33d.fr/v1/metrics` |
| Jurnale | `https://hypha.s33d.fr/v1/logs` |

Cheia de ingestie se pune în antetul `X-Hypha-Api-Key` sau în `Authorization: Bearer <key>`.

### Prin agent (recomandat)

Activează releul agentului: aplicațiile țintesc bucla locală, agentul adaugă cheia și reîncearcă dacă serverul nu este accesibil.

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

### Direct

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT=https://hypha.s33d.fr
export OTEL_EXPORTER_OTLP_HEADERS="X-Hypha-Api-Key=hph_your_key"
```

### Ce păstrează HYPHA

- `service.name` dă serviciul; `host.name` atașează urma gazdei cu același nume.
- Resursa unui span provine din `http.route`, altfel din `url.path`, altfel din `db.statement` (200 de caractere).
- Un span cu statusul OTLP „error” este o eroare.
- Metrici OTLP: gauge-urile și sumele devin puncte (o sumă cumulativă devine o rată); o histogramă dă `.count`, `.sum`, `.avg` și cuantile aproximative `.p50`, `.p95`, `.p99`.

## APM

{{video:3-traces}}

- **Servicii**: debitul, rata de erori și latența p50, p95 și p99 ale fiecărui serviciu.
- **Pagina unui serviciu**: operații, resurse, grafice, implementări suprapuse, jurnale și monitoare legate.
- **Urme**: filtrează după serviciu, operație, status și durată minimă; o urmă este afișată ca o cascadă cu span-urile, atributele, evenimentele și jurnalele ei legate.
- **Harta serviciilor**: dependențe desenate din span-uri (un serviciu care îl apelează pe altul, o bază de date, un serviciu extern), colorate după stare.
- **Catalogul de servicii**: echipa, nivelul, legăturile (runbook, depozit, documentație, chat), monitoarele, SLO-urile și erorile fiecărui serviciu. Legătura către runbook apare în notificările monitoarelor sale.

Șabloane de monitoare: erori HTTP 5xx ale unui serviciu, latența p95, eroare nouă de aplicație.

## Urmărirea erorilor

Pagina **Erori** grupează erorile asemănătoare în probleme (issues):

- span-uri de eroare care poartă un eveniment `exception` (`exception.type`, `exception.message`, `exception.stacktrace`);
- linii de jurnal de eroare care poartă o stivă de apeluri (Python, Java, Go, Node) sau `error.kind` și `error.stack`;
- erori JavaScript raportate de RUM.

Amprenta unei probleme ține cont de origine, de serviciu, de tip și de primele cinci cadre ale stivei, fără numere de linie sau valori. Fiecare problemă arată stiva, histograma și ultimele apariții, cu urma sau linia corespunzătoare. O problemă rezolvată care revine se redeschide și este marcată „regresată”. Butoane **Rezolvă**, **Ignoră** și **Explică**.

## RUM: monitorizarea utilizatorilor reali

Creează o aplicație în pagina **RUM**, apoi adaugă scriptul ei în paginile tale:

```html
<script src="https://hypha.s33d.fr/rum/hypha-rum.js" data-token="client_token" data-service="shop-web" defer></script>
```

Atribute opționale: `data-env`, `data-version`, `data-sample` (ponderea sesiunilor urmărite, de la 0 la 1), `data-full-url` (`true` pentru a păstra adresa completă, cu tot cu interogare).

Scriptul, fără dependențe, colectează vizualizările de pagină și timpul lor de încărcare, indicatorii web LCP, CLS și INP, erorile JavaScript și resursele mai lente de o secundă. Nu setează niciun cookie: sesiunea trăiește în filă (`sessionStorage`) și expiră după 30 de minute de inactivitate. Pagina RUM arată vizualizări, sesiuni, erori, percentila 75 a indicatorilor web și cele mai lente pagini.

Tokenul de client deschide doar trimiterea evenimentelor RUM: poate apărea într-o pagină publică. Pentru ca el să nu fie suficient ca să-ți umple datele de pe alt site, declară **originile permise** ale aplicației (fila Instalare, câte una pe linie, `https://www.example.com`): orice trimitere de la altă origine este atunci refuzată. Fiecare aplicație primește cel mult 5 milioane de evenimente pe zi în serviciul găzduit.
