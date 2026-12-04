---
id: logs
path: /hr/docs/logs/
title: Dnevnici
nav: Dnevnici
section: Promatranje
order: 31
updated: 2026-11-19
description: "Prikupljajte, pretražujte i nadzirite dnevnike u HYPHA-i: sintaksa pretraživanja, fasete, uzorci, praćenje uživo, filtri isključivanja, parsiranje pri dolasku, maskiranje, metrike iz dnevnika."
lead: Svi dnevnici flote na jednom mjestu, pretraživani u jednom retku, parsirani i maskirani pri dolasku, s nadzorom nad njihovim volumenom.
---
## Odakle dolaze dnevnici

- **Linux**: systemd dnevnik i datoteke navedene u `logs.files`.
- **Windows**: dnevnici događaja (prema zadanim postavkama System i Application; drugi kanali i filtri: vidi [Windows](/hr/docs/windows/)).
- **Aplikacije**: OpenTelemetry (`/v1/logs`), izravno ili preko releja agenta.
- JSON redak agent dekodira: `message` ili `msg`, `level` ili `severity`, ostalo kao atribute.

Vidi [konfiguraciju dnevnika](/hr/docs/configuration/#logs).

{{video:2-journaux}}

## Pretraživanje

| Sintaksa | Učinak |
|---|---|
| `timeout connection` | retci koji sadrže obje riječi (implicitno logičko I, bez razlikovanja velikih i malih slova) |
| `"exact phrase"` | fraza onakva kakva jest |
| `service:nginx`, `host:web-01`, `status:error`, `source:journald` | jednakost polja; `service:shop*` za prefiks |
| `@http.status_code:502` | vrijednost atributa |
| `-service:sshd` | isključivanje |
| `status:error OR status:critical` | jedno ili drugo |

Statusi: `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info`, `debug`.

Stranica prikazuje histogram po statusu i fasete: status, servis, host, izvor te, kad su prisutni, HTTP kod i metodu. Klik na vrijednost dodaje je upitu.

- **Uživo**: novi retci stižu svake 2 sekunde.
- **Kontekst**: reci istog hosta i servisa oko retka.
- **Uzorci**: slične poruke grupirane u predloške (brojevi, identifikatori, adrese, putovi zamijenjeni), prebrojane, s udjelom i statusima. Klik filtrira po uzorku.
- **Prikazi**: pretraga se može spremiti i ponovno pronaći u izborniku Prikazi.
- **Objasni**: iz detalja retka AI S33D-a opisuje što se događa (vidi [Objašnjenje i popravak](/hr/docs/explain-and-repair/)).

## Parsiranje pri dolasku

HYPHA parsira uobičajene formate u atribute, bez prepisivanja postojećeg atributa:

- uvicorn, nginx i Apache pristupni dnevnici (format combined), HAProxy (httplog): `http.method`, `http.url_path`, `http.status_code`, `http.useragent`, `network.client.ip`, `network.bytes_written`, `duration`, `haproxy.frontend`, `haproxy.backend`, `haproxy.server`;
- `sshd`, `sudo`, `su`, `fail2ban`: `evt.name`, `evt.outcome`, `usr.name`, `network.client.ip`, `sudo.command`, `fail2ban.jail`.

Redak info s HTTP kodom 500 ili većim postaje pogreška, s 400 ili većim upozorenje. Ozbiljniji status koji je već postavljen nikad se ne snižava.

## Filtri isključivanja i uzorkovanje

Pristupni dnevnici i sonde zdravlja često čine većinu volumena. **Postavke › Dnevnici** prikazuje volumen po servisu i po hostu te postavlja filtre primijenjene pri dolasku, prije upisa:

- **Isključi**: retci koji odgovaraju upitu odbacuju se.
- **Uzorkuj**: zadržava se udio redaka (na primjer 10 %), odabran na stabilan način.
- Odlučuje prvi odgovarajući filtar; redoslijed promijenite povlačenjem.
- Prije spremanja pregled daje retke po satu na koje se odnosi, njihov udio u ukupnom i pet primjera.
- Pogreške i ozbiljnije retke uzorkovanje nikad ne odbacuje, samo izričito isključivanje po statusu.

Sa stranice Dnevnici **Isključi ove retke** unaprijed popunjava filtar trenutnim upitom. Odbačeni retci ne računaju se u vašu potrošnju.

## Maskiranje osjetljivih podataka

Primjenjuje se pri dolasku, prije upisa, na poruku i tekstualne atribute dnevnika te na druge podatke koji mogu nositi tajnu: naredbene retke procesa, poruku, resurs i atribute spanova, tekst upita baze podataka (DBM), adresu, ime i atribute RUM događaja, naslov i tekst događaja, izlaz udaljene akcije. Kontekst poslan modelu (objašnjenje, analiza nakon incidenta) također prolazi kroz aktivna pravila, uključujući starije podatke. Izvan dnevnika pravilo se primjenjuje bez svog opsega, koji je upit nad dnevnicima. Maskirani podaci postaju `[masqué:<rule>]`.

| Pravilo | Što maskira | Stanje u novom prostoru |
|---|---|---|
| `secrets` | Bearer tokeni, `password=…`, lozinke dane kao argumenti (`--password …`, `mysql -p…`, `sshpass -p`, `redis-cli -a`) ili u URL-u (`postgresql://account:…@host`), AWS, GitHub i Slack ključevi, HYPHA ključevi, JWT-ovi, PEM privatni ključevi | uključeno |
| `credit_card` | brojevi kartica (Luhnova provjera) | ponuđeno |
| `iban` | IBAN-ovi | ponuđeno |
| `email` | adrese e-pošte | ponuđeno |
| `phone_fr` | francuski telefonski brojevi | ponuđeno |
| `ipv4_public` | javne IPv4 adrese | ponuđeno |
| `fr_nir` | francuski brojevi socijalnog osiguranja | ponuđeno |

Administrator uključuje pravila i testira uzorak teksta u **Postavke › Dnevnici**.

Prilagođeno pravilo je regularni izraz, koji RE2 engine izvodi u linearnom vremenu: nijedan redak, ma koliko dug, ne usporava prijem. RE2 nema povratnih referenci (`\1`) ni lookaheada ili lookbehinda (`(?=…)`, `(?<=…)`), a njegovi `\w`, `\d` i `\b` odgovaraju samo ASCII-ju. Odbijeni izraz odbija se pri spremanju, s razlogom; već spremljeno pravilo koje se više ne kompilira zanemaruje se, a o tome izvješćuje događaj (izvor `hypha`). Tvrdnje sintetičkih testova koriste isti engine, agentov.

## Metrike iz dnevnika

Upit nad dnevnicima može hraniti metriku: broj redaka ili distribuciju atributa (`.avg`, `.p50`, `.p95`, `.p99`, `.max`), po grupi. Te se metrike crtaju i na njih se alarmira kao na svaku drugu, a ostaju i nakon isteka zadržavanja dnevnika.

## Pogreške aplikacija

Redak pogreške sa stack traceom (Python, Java, Go, Node) ili atributima `error.kind` i `error.stack` hrani stranicu **Pogreške**, zajedno s pogreškama iz tragova i preglednika. Vidi [Tragovi](/hr/docs/traces/#error-tracking).

## Zadržavanje

Zadržavanje ovisi o paketu: vidi [cjenik](/hr/pricing/). Pri samostalnom hostiranju postavljate ga sami.
