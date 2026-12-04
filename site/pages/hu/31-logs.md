---
id: logs
path: /hu/docs/logs/
title: Naplók
nav: Naplók
section: Megfigyelés
order: 31
updated: 2026-11-19
description: "Gyűjts, keress és szabályozz naplókat a HYPHA-ban: keresési szintaxis, fazetták, minták, élő követés, kizárási szűrők, feldolgozás érkezéskor, maszkolás, naplóalapú metrikák."
lead: A géppark minden naplója egy helyen, egy sorral kereshetően, érkezéskor feldolgozva és maszkolva, a mennyiségük feletti ellenőrzéssel.
---
## Honnan érkeznek a naplók

- **Linux**: a systemd journal és a `logs.files` alatt megadott fájlok.
- **Windows**: eseménynaplók (alapértelmezés szerint a System és az Application; más csatornák és szűrők: lásd: [Windows](/hu/docs/windows/)).
- **Alkalmazások**: OpenTelemetry (`/v1/logs`), közvetlenül vagy az ügynök továbbítóján át.
- A JSON-sort az ügynök dekódolja: `message` vagy `msg`, `level` vagy `severity`, a többi attribútumként.

Lásd: [naplókonfiguráció](/hu/docs/configuration/#logs).

{{video:2-journaux}}

## Keresés

| Szintaxis | Hatás |
|---|---|
| `timeout connection` | mindkét szót tartalmazó sorok (hallgatólagos ÉS, kis- és nagybetűre érzéketlen) |
| `"exact phrase"` | a kifejezés szó szerint |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | mezőegyezés; előtagra: `service:shop*` |
| `@http.status_code:502` | attribútumérték |
| `-service:sshd` | kizárás |
| `status:error OR status:critical` | bármelyik |

Státuszok: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Az oldal a státusz szerinti hisztogramot és a fazettákat mutatja: státusz, szolgáltatás, gazdagép, forrás, és ha van, HTTP-kód és metódus. Egy értékre kattintva az hozzáadódik a lekérdezéshez.

- **Élő**: az új sorok 2 másodpercenként érkeznek.
- **Környezet**: ugyanazon gazdagép és szolgáltatás sorai egy sor körül.
- **Minták**: a hasonló üzenetek sablonokba csoportosítva (a számok, azonosítók, címek, útvonalak lecserélve), megszámolva, az arányukkal és a státuszaikkal. Egy kattintás a mintára szűr.
- **Nézetek**: egy keresés menthető, és a Nézetek menüben újra megtalálható.
- **Magyarázd el**: egy sor részleteiből az S33D MI-je leírja, mi történik (lásd: [Magyarázat és javítás](/hu/docs/explain-and-repair/)).

## Feldolgozás érkezéskor

A HYPHA a gyakori formátumokat attribútumokká dolgozza fel, meglévő attribútumot nem írva felül:

- uvicorn, nginx és Apache hozzáférési naplók (combined formátum), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Az 500-as vagy magasabb HTTP-kódú info sor hibává válik, a 400-as vagy magasabb figyelmeztetéssé. Egy már beállított súlyosabb státuszt soha nem csökkentünk.

## Kizárási szűrők és mintavétel

A hozzáférési naplók és az állapotellenőrző próbák gyakran a mennyiség nagy részét adják. A **Beállítások › Naplók** oldal szolgáltatásonként és gazdagépenként mutatja a mennyiséget, és érkezéskor, az írás előtt alkalmazott szűrőket állít be:

- **Kizárás**: a lekérdezésre illeszkedő sorok eldobásra kerülnek.
- **Mintavétel**: a sorok egy hányada megmarad (például 10%), stabil módon kisorsolva.
- Az első illeszkedő szűrő dönt; húzással átrendezhető a sorrend.
- Mentés előtt az előnézet megadja az érintett sorok óránkénti számát, az összes közötti arányukat és öt példát.
- A hibákat és a súlyosabb sorokat a mintavétel soha nem dobja el, csak a státuszra vonatkozó kifejezett kizárás.

A Naplók oldalról az **E sorok kizárása** az aktuális lekérdezéssel előtölt egy szűrőt. Az eldobott sorok nem számítanak bele a használatodba.

## Érzékeny adatok maszkolása

Érkezéskor, az írás előtt érvényesül a naplók üzenetére és szöveges attribútumaira, valamint a többi olyan adatra, amely titkot hordozhat: folyamatok parancssorai, a span üzenete, erőforrása és attribútumai, adatbázis-lekérdezések szövege (DBM), RUM-események címe, neve és attribútumai, események címe és szövege, távoli műveletek kimenete. A modellnek küldött környezet (magyarázat, utólagos elemzés) szintén átmegy az aktív szabályokon, a régebbi adatokat is beleértve. A naplókon kívül egy szabály a hatóköre nélkül érvényesül, ami egy naplólekérdezés. A maszkolt adat `[masqué:<rule>]` lesz.

| Szabály | Mit maszkol | Állapot új munkaterületen |
|---|---|---|
| `secrets` | Bearer tokenek, `password=…`, argumentumként megadott jelszavak (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) vagy URL-ben lévők (`postgresql://account:…@host`), AWS-, GitHub- és Slack-kulcsok, HYPHA-kulcsok, JWT-k, PEM privát kulcsok | bekapcsolva |
| `credit_card` | kártyaszámok (Luhn-ellenőrzés) | felkínálva |
| `iban` | IBAN-ok | felkínálva |
| `email` | e-mail-címek | felkínálva |
| `phone_fr` | francia telefonszámok | felkínálva |
| `ipv4_public` | nyilvános IPv4-címek | felkínálva |
| `fr_nir` | francia társadalombiztosítási számok | felkínálva |

Egy rendszergazda a **Beállítások › Naplók** oldalon kapcsolja be a szabályokat, és próbál ki egy mintaszöveget.

Az egyéni szabály reguláris kifejezés, amelyet az RE2 motor futtat lineáris időben: egyetlen sor sem lassítja a fogadást, bármilyen hosszú is. Az RE2-ben nincs visszahivatkozás (`\1`), sem előre- vagy visszanézés (`(?=…)`, `(?<=…)`), és a `\w`, `\d` és `\b` csak ASCII-ra illeszkedik. Az elutasított kifejezést mentéskor utasítja el a rendszer, az ok megadásával; az már mentett szabályt, amely többé nem fordul le, figyelmen kívül hagyja, és egy esemény jelzi (forrás: `hypha`). A szintetikus tesztek állításai ugyanazt a motort használják, az ügynökét.

## Naplóalapú metrikák

Egy naplólekérdezés metrikát táplálhat: a sorok számát vagy egy attribútum eloszlását (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), csoportonként. Ezeket a metrikákat ugyanúgy rajzolja ki és riasztja a rendszer, mint bármely másikat, és a naplók megőrzési ideje után is megmaradnak.

## Alkalmazáshibák

A veremnyomot hordozó hibasor (Python, Java, Go, Node) vagy az `error.kind` és `error.stack` attribútumokat hordozó sor a **Hibák** oldalt táplálja, a nyomkövetésekből és böngészőkből származó hibákkal együtt. Lásd: [Nyomkövetések](/hu/docs/traces/#error-tracking).

## Megőrzés

A megőrzési idő a csomagtól függ: lásd: [árak](/hu/pricing/). Saját üzemeltetés esetén te állítod be.
