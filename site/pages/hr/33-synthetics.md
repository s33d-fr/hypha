---
id: synthetics
path: /hr/docs/synthetics/
title: Sintetički testovi
nav: Sintetički testovi
section: Promatranje
order: 33
updated: 2026-11-19
description: "Sintetički testovi HYPHA-e: HTTP, TCP, TLS, DNS, ICMP, višekoračni tokovi, SMTP, IMAP, kružno putovanje pošte i DNS pošte, iz S33D-a ili s vaših agenata."
lead: HYPHA u redovitim razmacima ispituje vaše web stranice, API-je i poštu, iz S33D-a ili iz unutrašnjosti vaše mreže.
---
## Vrste testova

| Vrsta | Što provjerava |
|---|---|
| `http` | očekivani status, očekivani tekst, trajanje, preusmjeravanja, istek certifikata |
| `multistep` | tok od više zahtjeva, s tvrdnjama i varijablama izvučenima iz jednog koraka u sljedeći |
| `tcp` | port je otvoren |
| `ssl` | predočeni certifikat (lanac, ime, istek), također iza STARTTLS-a (SMTP, IMAP, POP3) |
| `dns` | odgovor za zapis (vrsta, upitani poslužitelj, očekivana vrijednost) |
| `icmp` | odgovor na ping |
| `smtp`, `imap` | banner, mogućnosti, STARTTLS ili TLS ovisno o portu, certifikat |
| `mail_roundtrip` | autentificirano slanje, zatim IMAP dohvat poruke; ili preko vanjskog eha čije se SPF i DKIM izvješće čita |
| `mail_dns` | MX, SPF (jedan, završni kvalifikator, najviše 10 upita), DMARC, DKIM za zadane selektore, crne liste |

Interval: od 30 sekundi do 24 sata; najmanje 5 minuta za `mail_roundtrip` i `mail_dns`.

## Tvrdnje

Testovi `http`, `ssl` i svaki korak testa `multistep` prihvaćaju tvrdnje:

| Tvrdnja | Primjer |
|---|---|
| `status` | jednako 200 |
| `header` | `content-type` sadrži `json` |
| `body_contains` | tijelo sadrži `Order confirmed` |
| `json_path` | `$.stock` veće od 0 |
| `latency_ms` | manje od 800 |

Operatori: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Višekoračni tokovi

Svaki korak može izvući vrijednost (`json_path`, zaglavlje ili regularni izraz) i kasnije je ponovno upotrijebiti kao `{{name}}` u adresi, zaglavljima ili tijelu. Primjer: dohvatite token, a zatim njime pozovite API. Rezultat detaljno navodi trajanje, status i tvrdnje svakog koraka.

## Lokacije

- **S33D**: test radi s poslužitelja S33D-a, samo prema javnim adresama.
- **Vaši agenti** (privatna lokacija): test radi iz mreže hosta, uključujući interne adrese. Uključite `synthetics.enabled: true` na agentu; testove prima preko kontrolnog kanala i vraća rezultate. `max_concurrent` ograničava istodobne testove (prema zadanim postavkama 4). Adrese metapodataka oblaka (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) odbijaju se, uključujući preusmjeravanja, kako test ne bi mogao čitati vjerodajnice hosta; `synthetics.allow_link_local: true` u konfiguraciji agenta dopušta ih.

Test može raditi s više lokacija; stranica testa prikazuje rezultate po lokaciji, a monitor može alarmirati tek od određenog broja lokacija s pogreškom. Testovi `mail_roundtrip` i `mail_dns` rade samo iz S33D-a.

## Pošta

Za poštu praćenu od početka do kraja:

1. `smtp` na svakom MX-u (port 25) i na slanju (587);
2. `imap` na 993;
3. `ssl` sa STARTTLS-om za istek certifikata;
4. `mail_roundtrip`: namjenski poštanski sandučić šalje sebi poruku i dohvaća je; svako izvođenje briše samo svoju poruku;
5. `mail_dns` na svakoj vašoj domeni: SPF, DMARC, DKIM i crne liste.

Lozinku testnog poštanskog sandučića API vraća maskiranu i nikad se ne prikazuje.

## Alarmiranje

Predložak **Sintetički test ne prolazi** alarmira nakon N uzastopnih neuspjeha (prema zadanim postavkama 2). Certifikati prikupljeni testovima pojavljuju se i na stranici **Certifikati**.

## Što paketi broje

Testovi izvedeni iz S33D-a broje se po paketu; testovi izvedeni s vaših agenata nikad nisu ograničeni. Vidi [cjenik](/hr/pricing/).
