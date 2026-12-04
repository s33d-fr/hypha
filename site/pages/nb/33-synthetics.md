---
id: synthetics
path: /nb/docs/synthetics/
title: Syntetiske tester
nav: Syntetiske tester
section: Observer
order: 33
updated: 2026-11-19
description: "Syntetiske tester i HYPHA: HTTP, TCP, TLS, DNS, ICMP, flertrinns forløp, SMTP, IMAP, rundtur for e-post og DNS for e-post, fra S33D eller fra agentene dine."
lead: HYPHA prøver nettstedene, API-ene og e-posten din med jevne mellomrom, fra S33D eller fra innsiden av nettverket ditt.
---
## Testtyper

| Type | Hva den kontrollerer |
|---|---|
| `http` | forventet status, forventet tekst, varighet, omdirigeringer, utløp av sertifikat |
| `multistep` | et forløp med flere forespørsler, med påstander og verdier som hentes ut fra ett trinn til det neste |
| `tcp` | en port er åpen |
| `ssl` | sertifikatet som presenteres (kjede, navn, utløp), også bak STARTTLS (SMTP, IMAP, POP3) |
| `dns` | svaret for en oppføring (type, spurt server, forventet verdi) |
| `icmp` | svar på ping |
| `smtp`, `imap` | banner, egenskaper, STARTTLS eller TLS etter port, sertifikat |
| `mail_roundtrip` | autentisert sending, deretter IMAP-henting av meldingen; eller gjennom et eksternt ekko der SPF- og DKIM-rapporten leses |
| `mail_dns` | MX, SPF (enkelt, siste kvalifikator, høyst 10 oppslag), DMARC, DKIM for de oppgitte selektorene, blokkeringslister |

Intervall: 30 sekunder til 24 timer; minst 5 minutter for `mail_roundtrip` og `mail_dns`.

## Påstander

Testene `http` og `ssl` og hvert trinn i en `multistep` godtar påstander:

| Påstand | Eksempel |
|---|---|
| `status` | er lik 200 |
| `header` | `content-type` inneholder `json` |
| `body_contains` | innholdet inneholder `Order confirmed` |
| `json_path` | `$.stock` større enn 0 |
| `latency_ms` | mindre enn 800 |

Operatorer: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Flertrinns forløp

Hvert trinn kan hente ut en verdi (`json_path`, header eller regulært uttrykk) og bruke den senere som `{{name}}` i adressen, headerne eller innholdet. Eksempel: hent en token, og kall deretter API-et med den. Resultatet beskriver varighet, status og påstander for hvert trinn.

## Steder

- **S33D**: testen kjører fra S33Ds servere, bare mot offentlige adresser.
- **Agentene dine** (privat sted): testen kjører fra nettverket til en vert, interne adresser inkludert. Slå på `synthetics.enabled: true` på agenten; den mottar testene sine gjennom kontrollkanalen og returnerer resultatene. `max_concurrent` begrenser samtidige tester (4 som standard). Adresser til skymetadata (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) avvises, omdirigeringer inkludert, slik at en test ikke kan lese vertens legitimasjon; `synthetics.allow_link_local: true` i agentens konfigurasjon tillater dem.

En test kan kjøre fra flere steder; testsiden viser resultater per sted, og overvåkeren kan varsle først fra et gitt antall steder som feiler. Testene `mail_roundtrip` og `mail_dns` kjører bare fra S33D.

## E-post

For e-post som overvåkes fra ende til ende:

1. `smtp` på hver MX (port 25) og på innsending (587);
2. `imap` på 993;
3. `ssl` med STARTTLS for utløp av sertifikat;
4. `mail_roundtrip`: en dedikert postboks sender seg selv en melding og henter den; hver kjøring sletter bare sin egen melding;
5. `mail_dns` på hvert av domenene dine: SPF, DMARC, DKIM og blokkeringslister.

Passordet til en testpostboks returneres maskert av API-et og vises aldri.

## Varsling

Malen **Syntetisk test feiler** varsler etter N feil på rad (2 som standard). Sertifikater som samles inn av tester vises også på siden **Sertifikater**.

## Hva abonnementene teller

Tester som kjører fra S33D telles per abonnement; tester som kjører fra agentene dine er aldri begrenset. Se [priser](/nb/pricing/).
