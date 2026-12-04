---
id: logs
path: /ro/docs/logs/
title: Jurnale
nav: Jurnale
section: Observare
order: 31
updated: 2026-11-19
description: "Colectează, caută și controlează jurnalele în HYPHA: sintaxa de căutare, faceturi, tipare, urmărire în direct, filtre de excludere, parsare la sosire, mascare, metrici bazate pe jurnale."
lead: Toate jurnalele flotei într-un singur loc, căutate dintr-o linie, parsate și mascate la sosire, cu control asupra volumului lor.
---
## De unde vin jurnalele

- **Linux**: jurnalul systemd și fișierele declarate în `logs.files`.
- **Windows**: jurnalele de evenimente (System și Application implicit; alte canale și filtre: vezi [Windows](/ro/docs/windows/)).
- **Aplicații**: OpenTelemetry (`/v1/logs`), direct sau prin releul agentului.
- O linie JSON este decodată de agent: `message` sau `msg`, `level` sau `severity`, restul ca atribute.

Vezi [configurarea jurnalelor](/ro/docs/configuration/#logs).

{{video:2-journaux}}

## Căutare

| Sintaxă | Efect |
|---|---|
| `timeout connection` | liniile care conțin ambele cuvinte (ȘI implicit, fără distincție între majuscule și minuscule) |
| `"exact phrase"` | expresia ca atare |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | egalitate pe câmp; `service:shop*` pentru un prefix |
| `@http.status_code:502` | valoarea unui atribut |
| `-service:sshd` | excludere |
| `status:error OR status:critical` | oricare dintre ele |

Statusuri: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Pagina arată histograma pe status și faceturile: status, serviciu, gazdă, sursă și, când există, codul și metoda HTTP. Un clic pe o valoare o adaugă la interogare.

- **În direct**: liniile noi sosesc la fiecare 2 secunde.
- **Context**: liniile aceleiași gazde și ale aceluiași serviciu din jurul unei linii.
- **Tipare**: mesajele asemănătoare grupate în șabloane (numerele, identificatorii, adresele, căile înlocuite), numărate, cu ponderea și statusurile lor. Un clic filtrează după tipar.
- **Vizualizări**: o căutare poate fi salvată și regăsită în meniul Vizualizări.
- **Explică**: din detaliile unei linii, IA-ul S33D descrie ce se întâmplă (vezi [Explică și repară](/ro/docs/explain-and-repair/)).

## Parsare la sosire

HYPHA parsează formatele uzuale în atribute, fără să suprascrie un atribut existent:

- jurnale de acces uvicorn, nginx și Apache (format combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

O linie info cu un cod HTTP de 500 sau mai mare devine eroare, de 400 sau mai mare, avertisment. Un status mai sever deja setat nu este coborât niciodată.

## Filtre de excludere și eșantionare

Jurnalele de acces și sondele de sănătate reprezintă adesea cea mai mare parte a volumului. **Setări › Jurnale** arată volumul pe serviciu și pe gazdă și stabilește filtre aplicate la sosire, înainte de scriere:

- **Exclude**: liniile care corespund interogării sunt eliminate.
- **Eșantionează**: se păstrează o parte din linii (de exemplu 10%), aleasă într-un mod stabil.
- Primul filtru care se potrivește decide; reordonează prin tragere.
- Înainte de salvare, previzualizarea arată liniile pe oră vizate, ponderea lor din total și cinci exemple.
- Erorile și liniile mai severe nu sunt niciodată eliminate prin eșantionare, ci doar printr-o excludere explicită pe status.

Din pagina Jurnale, **Exclude aceste linii** precompletează un filtru cu interogarea curentă. Liniile eliminate nu se numără în consumul tău.

## Mascarea datelor sensibile

Se aplică la sosire, înainte de scriere, pe mesajul și pe atributele text ale jurnalelor, precum și pe celelalte date care pot purta un secret: liniile de comandă ale proceselor, mesajul, resursa și atributele unui span, textul interogărilor de baze de date (DBM), adresa, numele și atributele evenimentelor RUM, titlul și textul evenimentelor, rezultatul acțiunilor de la distanță. Contextul trimis modelului (explicație, analiză post-mortem) trece și el prin regulile active, datele mai vechi incluse. În afara jurnalelor, o regulă se aplică fără domeniul ei, care este o interogare de jurnale. O dată mascată devine `[masqué:<rule>]`.

| Regulă | Ce maschează | Stare într-un spațiu de lucru nou |
|---|---|---|
| `secrets` | tokenuri Bearer, `password=…`, parole date ca argumente (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) sau într-un URL (`postgresql://account:…@host`), chei AWS, GitHub și Slack, chei HYPHA, JWT-uri, chei private PEM | activă |
| `credit_card` | numere de card (verificare Luhn) | propusă |
| `iban` | IBAN-uri | propusă |
| `email` | adrese de e-mail | propusă |
| `phone_fr` | numere de telefon franceze | propusă |
| `ipv4_public` | adrese IPv4 publice | propusă |
| `fr_nir` | numere de securitate socială franceze | propusă |

Un administrator activează regulile și testează un text de probă în **Setări › Jurnale**.

O regulă personalizată este o expresie regulată, rulată de motorul RE2 în timp liniar: nicio linie, oricât de lungă, nu încetinește recepția. RE2 nu are retroreferințe (`\1`) și nici lookahead sau lookbehind (`(?=…)`, `(?<=…)`), iar `\w`, `\d` și `\b` se potrivesc doar cu ASCII. O expresie refuzată este refuzată la salvare, cu motivul; o regulă deja salvată care nu se mai compilează este ignorată și semnalată printr-un eveniment (sursa `hypha`). Aserțiunile testelor sintetice folosesc același motor, cel al agentului.

## Metrici bazate pe jurnale

O interogare de jurnale poate alimenta o metrică: un număr de linii sau distribuția unui atribut (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), pe grup. Aceste metrici sunt trasate și alertate ca oricare alta și rămân după ce se încheie retenția jurnalelor.

## Erori de aplicație

O linie de eroare care poartă o stivă de apeluri (Python, Java, Go, Node) sau atributele `error.kind` și `error.stack` alimentează pagina **Erori**, alături de erorile din urme și din browsere. Vezi [Urme](/ro/docs/traces/#error-tracking).

## Retenție

Retenția depinde de formulă: vezi [prețuri](/ro/pricing/). Când te găzduiești singur, o stabilești tu.
