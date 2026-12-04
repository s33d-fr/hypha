---
id: synthetics
path: /nl/docs/synthetics/
title: Synthetische tests
nav: Synthetische tests
section: Observeren
order: 33
updated: 2026-11-19
description: "Synthetische tests van HYPHA: HTTP, TCP, TLS, DNS, ICMP, trajecten in meerdere stappen, SMTP, IMAP, mail-roundtrip en mail-DNS, vanuit S33D of vanuit je agents."
lead: HYPHA doorloopt je sites, API’s en mail met regelmatige tussenpozen, vanuit S33D of vanuit je eigen netwerk.
---
## Soorten tests

| Type | Wat het controleert |
|---|---|
| `http` | verwachte status, verwachte tekst, duur, omleidingen, verlopen van het certificaat |
| `multistep` | een traject van meerdere verzoeken, met asserties en variabelen die van de ene stap naar de volgende worden uitgelezen |
| `tcp` | een poort staat open |
| `ssl` | het getoonde certificaat (keten, naam, vervaldatum), ook achter STARTTLS (SMTP, IMAP, POP3) |
| `dns` | het antwoord voor een record (type, bevraagde server, verwachte waarde) |
| `icmp` | antwoord op ping |
| `smtp`, `imap` | banner, capabilities, STARTTLS of TLS afhankelijk van de poort, certificaat |
| `mail_roundtrip` | geauthenticeerd verzenden, daarna IMAP-ophalen van het bericht; of via een externe echo waarvan het SPF- en DKIM-rapport wordt gelezen |
| `mail_dns` | MX, SPF (enkel, eindqualifier, hooguit 10 lookups), DMARC, DKIM voor de opgegeven selectors, blocklists |

Interval: 30 seconden tot 24 uur; minstens 5 minuten voor `mail_roundtrip` en `mail_dns`.

## Asserties

Tests `http`, `ssl` en elke stap van een `multistep` accepteren asserties:

| Assertie | Voorbeeld |
|---|---|
| `status` | is gelijk aan 200 |
| `header` | `content-type` bevat `json` |
| `body_contains` | de body bevat `Order confirmed` |
| `json_path` | `$.stock` groter dan 0 |
| `latency_ms` | kleiner dan 800 |

Operatoren: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Trajecten in meerdere stappen

Elke stap kan een waarde uitlezen (`json_path`, header of reguliere expressie) en die later hergebruiken als `{{name}}` in het adres, de headers of de body. Voorbeeld: een token ophalen en daarmee de API aanroepen. Het resultaat geeft per stap de duur, status en asserties.

## Locaties

- **S33D**: de test draait vanaf de servers van S33D, alleen naar openbare adressen.
- **Je agents** (privélocatie): de test draait vanaf het netwerk van een host, interne adressen inbegrepen. Schakel `synthetics.enabled: true` in op de agent; hij ontvangt zijn tests via het controlekanaal en stuurt de resultaten terug. `max_concurrent` begrenst gelijktijdige tests (standaard 4). Adressen van cloudmetadata (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) worden geweigerd, omleidingen inbegrepen, zodat een test de inloggegevens van de host niet kan lezen; `synthetics.allow_link_local: true` in de configuratie van de agent staat ze toe.

Een test kan vanaf meerdere locaties draaien; de testpagina toont de resultaten per locatie, en de monitor kan pas alarm slaan vanaf een bepaald aantal falende locaties. De tests `mail_roundtrip` en `mail_dns` draaien alleen vanuit S33D.

## Mail

Voor mail die van begin tot eind wordt bewaakt:

1. `smtp` op elke MX (poort 25) en op submission (587);
2. `imap` op 993;
3. `ssl` met STARTTLS voor het verlopen van certificaten;
4. `mail_roundtrip`: een speciale mailbox stuurt zichzelf een bericht en haalt het op; elke run verwijdert alleen zijn eigen bericht;
5. `mail_dns` op elk van je domeinen: SPF, DMARC, DKIM en blocklists.

Het wachtwoord van een testmailbox wordt door de API gemaskeerd teruggegeven en nooit getoond.

## Alarmeren

Het sjabloon **Synthetische test faalt** slaat alarm na N opeenvolgende mislukkingen (standaard 2). Certificaten die door tests worden verzameld, verschijnen ook op de pagina **Certificaten**.

## Wat de abonnementen tellen

Tests vanuit S33D worden per abonnement geteld; tests vanuit je eigen agents worden nooit beperkt. Zie [prijzen](/nl/pricing/).
