---
id: alerts
path: /nb/docs/alerts-and-channels/
title: Alarmer, problemvisning og varslingskanaler
nav: Alarmer og kanaler
section: Varsle og handle
order: 41
updated: 2026-11-21
description: "Problemvisningen i HYPHA, kvittering, prioriteter, eskaleringer og de tretten varslingskanalene: e-post, pushvarsler, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: En enkelt liste over det som er galt, sortert etter prioritet, og varsler som når fram til stedet der teamet jobber.
---
## Problemvisningen

Øverst i sidefeltet lister **Problemer** hver overvåkergruppe i arbeidsområdet som ikke er OK, sortert etter prioritet og deretter alder. Antallet problemer uten kvittering forblir synlig i sidefeltet.

For hver linje: prioritet, tilstand, overvåker, gruppe, vert, verdi, varighet så langt, kvittering, siste varsel. Handlinger:

- **Kvitter**, med en kommentar: gjentatte varsler og eskaleringer stopper; en retur til OK fjerner kvitteringen. Flervalg kvitterer i bulk.
- **Forklar**: S33Ds KI beskriver sannsynlig årsak (se [Forklar og reparer](/nb/docs/explain-and-repair/)).
- **Sett i nedetid** (se [Nedetider](/nb/docs/downtimes/)).
- **Åpne en incident**, forhåndsutfylt med overvåkeren, gruppen og historikken deres (se [Incidenter](/nb/docs/incidents/)).

Filtre: prioritet, tilstand, kvittert eller ikke, holdt tilbake av en nedetid eller en avhengighet, fritekst.

## Prioriteter

| Prioritet | Farge | Foreslått bruk |
|---|---|---|
| P1 | rød | tjeneste nede for kundene |
| P2 | oransje | driftsstans som forverres eller rammer en funksjon |
| P3 | gul | forringelse som skal håndteres i løpet av dagen |
| P4 | blå | skal planlegges |
| P5 | grå | informasjon |

## Varslingskanaler

**Innstillinger › Varslingskanaler** (rollen administrator). Hver kanal har en knapp **Send en test**.

| Kanal | Innstillinger |
|---|---|
| E-post | én eller flere adresser; enkel HTML-melding med tilstand, verdi, terskel, lenke til overvåkeren og til forklaringen, og de siste logglinjene fra verten |
| Pushvarsler | alle medlemmer av arbeidsområdet eller utvalgte medlemmer; varsel på telefonene og datamaskinene de har aktivert, med lenken til problemet og forklaringen, og en knapp **Kvitter** (se [Mobilapp](/nb/docs/mobile-app/)) |
| Webhook | adresse og headere; JSON-innhold `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adressen til innkommende webhook |
| Telegram | bot-token og chat-identifikator |
| ntfy | server, topic, valgfri token |
| PagerDuty | rutingnøkkel (Events API v2): utløs, deretter løs |
| Opsgenie | API-nøkkel og region (EU eller US): opprett, deretter lukk |
| GLPI | adresse til REST-API-et, applikasjonstoken og en brukers API-token: sak åpnet ved alarm, løst ved gjenoppretting (se nedenfor) |

Hver sending har 10 sekunder på seg til å lykkes, og to nye forsøk. Hemmelighetene til en kanal (tokener, nøkler, headere) vises aldri igjen.

SMS-varsler, planlagt for abonnementene Pro og Entreprise (0,10 € eks. mva. per stykk), er ikke åpne ennå.

### GLPI-kanalen

En alarm åpner en sak i [GLPI](https://glpi-project.org) gjennom REST-API-et (`apirest.php`); gjenopprettingen løser den.

- **Alarm** (ALERT, WARN, ingen data): en sak åpnes, med tittel etter overvåkeren og gruppen fulgt av en stabil referanse (`[HYPHA-1a2b3c4d5e]`); hastegraden følger prioriteten til overvåkeren (P1 svært høy til P5 svært lav). Så lenge saken ikke er løst, legger påminnelser, eskaleringer og forverring til en **oppfølging** i den i stedet for å åpne en ny sak.
- **Gjenoppretting**: en oppfølging «gjenopprettet», deretter en **løsning**: saken blir «Løst» (lukking forblir hos GLPI og godkjenningsregelen).
- **Send en test**: en sak åpnes og løses med en gang.

Innstillinger: adressen (`https://your-glpi/apirest.php`, eller GLPI-adressen, fullført automatisk), **applikasjonstokenen** (Setup › General › API: slå på REST-API-et, deretter en API-klient med tokenen) og en **brukers API-token** (Preferences › Remote access keys), helst en tjenestekonto med profilen Technician (som kan opprette saker og legge til oppfølginger og løsninger). Valgfritt: type (incident eller forespørsel), enhet, ITIL-kategori, forespørselskilde (numeriske ID-er i GLPI). API-et nås bare med tokener: ingen brukernavn eller passord. En økt åpnes og lukkes for hver sending. En GLPI på et privat nettverk nås bare når arbeidsområdet tillater private mål (egendrift).

Testet mot GLPI 12.0.2 (offisielt image, MariaDB 11.4): sak åpnet med hastegraden «svært høy» for en P1-overvåker, oppfølging lagt til av påminnelsen, oppfølging og løsning ved gjenoppretting (status «Løst»), test av kanalen, avvist token (feilen `ERROR_GLPI_LOGIN_USER_TOKEN` vist som den er).

## Eskaleringer

I alternativene til en overvåker: hvis en gruppe forblir ikke-OK og uten kvittering etter en frist (for eksempel 15 minutter), varsler HYPHA andre kanaler, med egen melding. Flere trinn kan følge etter hverandre.

## Planlagte rapporter

**Innstillinger › Rapporter** sender på e-post, etter valgt tidsplan:

- en **oppsummering**: tilgjengelighet for verter, alarmer etter prioritet, de mest støyende overvåkerne, varighet på problemer, SLO-er, incidenter, verter som har dukket opp eller forsvunnet, ventende sikkerhetsoppdateringer, sertifikater som skal fornyes innen 30 dager;
- **SLO-statusen**;
- et **dashbord** gjengitt som verdier og små diagrammer.

Hver rapport har en forhåndsvisning og en knapp for å sende nå.
