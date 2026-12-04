---
id: synthetics
path: /sk/docs/synthetics/
title: Syntetické testy
nav: Syntetické testy
section: Sledovanie
order: 33
updated: 2026-11-19
description: "Syntetické testy HYPHA: HTTP, TCP, TLS, DNS, ICMP, viackrokové scenáre, SMTP, IMAP, okružná cesta pošty a DNS pošty, zo S33D alebo z vašich agentov."
lead: HYPHA v pravidelných intervaloch skúša vaše weby, API a poštu, zo S33D alebo zvnútra vašej siete.
---
## Typy testov

| Typ | Čo kontroluje |
|---|---|
| `http` | očakávaný stav, očakávaný text, dobu trvania, presmerovania, vypršanie certifikátu |
| `multistep` | scenár z niekoľkých požiadaviek s aserciami a premennými extrahovanými z jedného kroku do ďalšieho |
| `tcp` | port je otvorený |
| `ssl` | predkladaný certifikát (reťazec, názov, vypršanie), vrátane za STARTTLS (SMTP, IMAP, POP3) |
| `dns` | odpoveď na záznam (typ, dopytovaný server, očakávaná hodnota) |
| `icmp` | odpoveď na ping |
| `smtp`, `imap` | banner, schopnosti, STARTTLS alebo TLS podľa portu, certifikát |
| `mail_roundtrip` | overené odoslanie a potom stiahnutie správy cez IMAP; alebo cez externé echo, ktorého správa SPF a DKIM sa číta |
| `mail_dns` | MX, SPF (jediný, koncový kvalifikátor, najviac 10 vyhľadaní), DMARC, DKIM pre zadané selektory, zoznamy blokovania |

Interval: 30 sekúnd až 24 hodín; aspoň 5 minút pre `mail_roundtrip` a `mail_dns`.

## Asercie

Testy `http`, `ssl` a každý krok `multistep` prijímajú asercie:

| Asercia | Príklad |
|---|---|
| `status` | rovná sa 200 |
| `header` | `content-type` obsahuje `json` |
| `body_contains` | telo obsahuje `Order confirmed` |
| `json_path` | `$.stock` väčšie ako 0 |
| `latency_ms` | menej ako 800 |

Operátory: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Viackrokové scenáre

Každý krok môže extrahovať hodnotu (`json_path`, hlavičku alebo regulárny výraz) a neskôr ju znova použiť ako `{{name}}` v adrese, hlavičkách alebo tele. Príklad: získať token a potom s ním volať API. Výsledok podrobne uvádza dobu trvania, stav a asercie každého kroku.

## Miesta merania

- **S33D**: test beží zo serverov S33D, iba na verejné adresy.
- **Vaši agenti** (súkromné miesto merania): test beží zo siete hostiteľa, vrátane interných adries. Zapnite `synthetics.enabled: true` na agentovi; ten prijíma svoje testy riadiacim kanálom a vracia výsledky. `max_concurrent` obmedzuje súbežné testy (predvolene 4). Adresy metadát cloudu (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) sú odmietnuté, vrátane presmerovaní, aby test nemohol čítať prihlasovacie údaje hostiteľa; `synthetics.allow_link_local: true` v konfigurácii agenta ich povolí.

Test môže bežať z viacerých miest merania; stránka testu zobrazuje výsledky podľa miesta a monitor môže vyvolať výstrahu až od daného počtu zlyhávajúcich miest. Testy `mail_roundtrip` a `mail_dns` bežia iba zo S33D.

## Pošta

Pre poštu monitorovanú od začiatku do konca:

1. `smtp` na každom MX (port 25) a na odosielaní (587);
2. `imap` na 993;
3. `ssl` so STARTTLS pre vypršanie certifikátu;
4. `mail_roundtrip`: vyhradená schránka si pošle správu a stiahne ju; každý beh maže iba svoju vlastnú správu;
5. `mail_dns` na každej z vašich domén: SPF, DMARC, DKIM a zoznamy blokovania.

Heslo testovacej schránky vracia API zamaskované a nikdy sa nezobrazuje.

## Výstrahy

Šablóna **Syntetický test zlyháva** vyvolá výstrahu po N po sebe idúcich zlyhaniach (predvolene 2). Certifikáty zhromaždené testami sa objavujú aj na stránke **Certifikáty**.

## Čo plány počítajú

Testy spúšťané zo S33D sa počítajú podľa plánu; testy spúšťané z vašich agentov nie sú nikdy obmedzené. Pozrite [cenník](/sk/pricing/).
