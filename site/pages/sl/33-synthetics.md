---
id: synthetics
path: /sl/docs/synthetics/
title: Sintetični testi
nav: Sintetični testi
section: Opazovanje
order: 33
updated: 2026-11-19
description: "Sintetični testi HYPHA: HTTP, TCP, TLS, DNS, ICMP, večkoračni poteki, SMTP, IMAP, krožno potovanje pošte in DNS pošte, iz S33D ali iz vaših agentov."
lead: HYPHA v rednih presledkih preizkuša vaša spletna mesta, API-je in pošto, iz S33D ali iz notranjosti vašega omrežja.
---
## Vrste testov

| Vrsta | Kaj preverja |
|---|---|
| `http` | pričakovano stanje, pričakovano besedilo, trajanje, preusmeritve, potek certifikata |
| `multistep` | potek več zahtev, s trditvami in spremenljivkami, izluščenimi iz enega koraka v naslednjega |
| `tcp` | vrata so odprta |
| `ssl` | predloženi certifikat (veriga, ime, potek), tudi za STARTTLS (SMTP, IMAP, POP3) |
| `dns` | odgovor za zapis (vrsta, povprašani strežnik, pričakovana vrednost) |
| `icmp` | odgovor na ping |
| `smtp`, `imap` | pozdrav, zmožnosti, STARTTLS ali TLS glede na vrata, certifikat |
| `mail_roundtrip` | overjeno pošiljanje, nato prevzem sporočila prek IMAP; ali prek zunanjega odmeva, katerega poročilo SPF in DKIM se prebere |
| `mail_dns` | MX, SPF (en sam, končni kvalifikator, največ 10 poizvedb), DMARC, DKIM za dane izbirnike, črni seznami |

Interval: od 30 sekund do 24 ur; vsaj 5 minut za `mail_roundtrip` in `mail_dns`.

## Trditve

Testi `http`, `ssl` in vsak korak testa `multistep` sprejemajo trditve:

| Trditev | Primer |
|---|---|
| `status` | je enako 200 |
| `header` | `content-type` vsebuje `json` |
| `body_contains` | telo vsebuje `Order confirmed` |
| `json_path` | `$.stock` večje od 0 |
| `latency_ms` | manj kot 800 |

Operatorji: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Večkoračni poteki

Vsak korak lahko izlušči vrednost (`json_path`, glavo ali regularni izraz) in jo pozneje znova uporabi kot `{{name}}` v naslovu, glavah ali telesu. Primer: pridobite žeton, nato z njim pokličite API. Rezultat podrobno navaja trajanje, stanje in trditve vsakega koraka.

## Lokacije

- **S33D**: test teče s strežnikov S33D, samo proti javnim naslovom.
- **Vaši agenti** (zasebna lokacija): test teče iz omrežja gostitelja, vključno z notranjimi naslovi. Vklopite `synthetics.enabled: true` na agentu; teste prejme prek kontrolnega kanala in vrača rezultate. `max_concurrent` omeji istočasne teste (privzeto 4). Naslovi metapodatkov oblaka (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) so zavrnjeni, vključno s preusmeritvami, da test ne more brati poverilnic gostitelja; `synthetics.allow_link_local: true` v nastavitvi agenta jih dovoli.

Test lahko teče z več lokacij; stran testa prikaže rezultate po lokacijah, monitor pa lahko alarmira šele od določenega števila lokacij z napako. Testa `mail_roundtrip` in `mail_dns` tečeta samo iz S33D.

## Pošta

Za pošto, spremljano od začetka do konca:

1. `smtp` na vsakem MX (vrata 25) in na oddaji (587);
2. `imap` na 993;
3. `ssl` s STARTTLS za potek certifikata;
4. `mail_roundtrip`: namenski poštni predal pošlje sebi sporočilo in ga prevzame; vsak zagon izbriše samo svoje sporočilo;
5. `mail_dns` na vsaki vaši domeni: SPF, DMARC, DKIM in črni seznami.

Geslo preizkusnega poštnega predala API vrne prekrito in se nikoli ne prikaže.

## Alarmiranje

Predloga **Sintetični test odpoveduje** sproži alarm po N zaporednih neuspehih (privzeto 2). Certifikati, zbrani s testi, se prikažejo tudi na strani **Certifikati**.

## Kaj štejejo paketi

Testi, izvedeni iz S33D, se štejejo po paketu; testi, izvedeni iz vaših agentov, niso nikoli omejeni. Glejte [cenik](/sl/pricing/).
