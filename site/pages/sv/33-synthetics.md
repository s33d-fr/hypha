---
id: synthetics
path: /sv/docs/synthetics/
title: Syntetiska tester
nav: Syntetiska tester
section: Observera
order: 33
updated: 2026-11-19
description: "HYPHA:s syntetiska tester: HTTP, TCP, TLS, DNS, ICMP, flerstegsförlopp, SMTP, IMAP, e-postrundtur och e-post-DNS, från S33D eller från dina agenter."
lead: HYPHA prövar dina webbplatser, API:er och e-post med jämna mellanrum, från S33D eller inifrån ditt nätverk.
---
## Testtyper

| Typ | Vad den kontrollerar |
|---|---|
| `http` | förväntad status, förväntad text, varaktighet, omdirigeringar, certifikatets utgång |
| `multistep` | ett förlopp med flera förfrågningar, med påståenden och variabler som plockas ut från ett steg till nästa |
| `tcp` | en port är öppen |
| `ssl` | det presenterade certifikatet (kedja, namn, utgång), även bakom STARTTLS (SMTP, IMAP, POP3) |
| `dns` | svaret för en post (typ, tillfrågad server, förväntat värde) |
| `icmp` | svar på ping |
| `smtp`, `imap` | banner, capabilities, STARTTLS eller TLS beroende på porten, certifikat |
| `mail_roundtrip` | autentiserad sändning, därefter IMAP-hämtning av meddelandet; eller via ett externt eko vars SPF- och DKIM-rapport läses |
| `mail_dns` | MX, SPF (enkel, slutlig kvalificerare, högst 10 uppslag), DMARC, DKIM för angivna selektorer, blocklistor |

Intervall: 30 sekunder till 24 timmar; minst 5 minuter för `mail_roundtrip` och `mail_dns`.

## Påståenden

Testerna `http`, `ssl` och varje steg i ett `multistep` accepterar påståenden:

| Påstående | Exempel |
|---|---|
| `status` | är lika med 200 |
| `header` | `content-type` innehåller `json` |
| `body_contains` | bodyn innehåller `Order confirmed` |
| `json_path` | `$.stock` större än 0 |
| `latency_ms` | mindre än 800 |

Operatorer: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Flerstegsförlopp

Varje steg kan plocka ut ett värde (`json_path`, rubrik eller reguljärt uttryck) och återanvända det senare som `{{name}}` i adressen, rubrikerna eller bodyn. Exempel: hämta en token och anropa sedan API:et med den. Resultatet anger varje stegs varaktighet, status och påståenden.

## Platser

- **S33D**: testet körs från S33D:s servrar, enbart mot publika adresser.
- **Dina agenter** (privat plats): testet körs från en värds nätverk, interna adresser inräknade. Slå på `synthetics.enabled: true` på agenten; den får sina test via kontrollkanalen och skickar tillbaka resultaten. `max_concurrent` begränsar samtidiga test (4 som standard). Adresser till molnmetadata (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) nekas, omdirigeringar inräknade, så att ett test inte kan läsa värdens inloggningsuppgifter; `synthetics.allow_link_local: true` i agentens konfiguration tillåter dem.

Ett test kan köras från flera platser; testsidan visar resultaten per plats, och övervakaren kan larma först från ett visst antal misslyckade platser. Testerna `mail_roundtrip` och `mail_dns` körs bara från S33D.

## E-post

För e-post som övervakas från början till slut:

1. `smtp` på varje MX (port 25) och på submission (587);
2. `imap` på 993;
3. `ssl` med STARTTLS för certifikatets utgång;
4. `mail_roundtrip`: en särskild brevlåda skickar ett meddelande till sig själv och hämtar det; varje körning raderar bara sitt eget meddelande;
5. `mail_dns` på var och en av dina domäner: SPF, DMARC, DKIM och blocklistor.

En testbrevlådas lösenord returneras maskerat av API:et och visas aldrig.

## Larm

Mallen **Syntetiskt test misslyckas** larmar efter N på varandra följande misslyckanden (2 som standard). Certifikat som samlas in av test visas också på sidan **Certifikat**.

## Vad planerna räknar

Test från S33D räknas per plan; test från dina egna agenter begränsas aldrig. Se [priser](/sv/pricing/).
