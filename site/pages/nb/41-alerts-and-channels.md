---
id: alerts
path: /nb/docs/alerts-and-channels/
title: Alarmer, problemvisning og varslingskanaler
nav: Alarmer og kanaler
section: Varsle og handle
order: 41
updated: 2026-12-19
description: "Problemvisningen i HYPHA, kvittering, prioriteter, eskaleringer, varslingskanalene (e-post, pushvarsler, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) og sakshåndteringsverktøyene: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | sakshåndteringsverktøy, koblet til i Innstillinger › Sakshåndtering (se nedenfor) |

Hver sending har 10 sekunder på seg til å lykkes, og to nye forsøk. Hemmelighetene til en kanal (tokener, nøkler, headere) vises aldri igjen.

SMS-varsler, planlagt for abonnementene Pro og Entreprise (0,10 € eks. mva. per stykk), er ikke åpne ennå.

### Sakshåndteringsverktøy

Innstillinger › **Sakshåndtering** kobler til GLPI, ServiceNow, Jira (Cloud eller Data Center, Jira Service Management inkludert), iTop, Znuny (eller OTRS Community) og Redmine. HYPHA åpner tre slags saker der:

- **Problemer**: verktøyet legges til som kanal på overvåkerne som skal åpne saker. Én sak per overvåker og gruppe så lenge den ikke er løst. Som standard åpner bare en alarm en sak; innstillingen «Advarsel og alarm» tar med advarsler og manglende data.
- **Meldte incidenter**: avkrysningsboksen **Incidenter** på et verktøy åpner en sak der for hver meldt incident (se [Incidenter](/nb/docs/incidents/)), uansett alvorlighetsgrad. Hver statusendring skriver et notat; når incidenten løses, løses saken. Sakene til en incident vises på siden til incidenten.
- **Vedlikeholdsvinduer**: med avkrysningsboksen for vedlikeholdsvinduer blir hvert planlagt vedlikeholdsvindu en **endring** (se [Nedetider](/nb/docs/downtimes/)), med sitt tidsvindu. En redigering skriver et notat; slutten på vinduet eller slettingen av vedlikeholdsvinduet lukker endringen (ServiceNow og iTop: bare et notat, lukking av en endring forblir hos endringsprosessen deres). Et vedlikeholdsvindu som allerede er over når det opprettes, åpner ingenting; et gjentakende vedlikeholdsvindu åpner én enkelt endring.

Tittelen har en stabil referanse (`[HYPHA-1a2b3c4d5e]`), som også skrives i korrelasjonsfeltet i ServiceNow og som Jira-etikett. Senere varsler (påminnelse, eskalering, ustabilitet, gjentakelse) skriver et notat på den åpne saken. Ved gjenoppretting løser HYPHA saken og leser den deretter på nytt: en løsning som verktøyet ikke har gjennomført, vises som en feil.

**Sporing**: annethvert minutt leser HYPHA hver åpne sak på nytt. Nummeret, statusen og den tildelte personen vises på problemet, på incidenten og i Innstillinger › Sakshåndtering. En sak som lukkes for hånd i verktøyet, lukker aldri alarmen; en gjenoppretting som ikke kunne overføres, tas igjen ved denne nye lesingen.

Ingenting går tapt når verktøyet ikke kan nås: forespørselen venter i køen til HYPHA og prøves på nytt etter 1, 2, 5, 15, 30 og deretter 60 minutter (eller etter fristen verktøyet ber om) i 24 timer. Før hver oppretting ser HYPHA etter referansen i verktøyet: en sending som ble avbrutt etter opprettingen, tar over den eksisterende saken i stedet for å åpne en ny. **Send en test** åpner en sak, skriver et notat i den og løser den med en gang.

| Verktøy | Tilgang | Hva HYPHA gjør |
|---|---|---|
| GLPI | adresse til REST-API-et (`apirest.php`), applikasjonstoken, en brukers API-token (Preferences › Remote access keys), helst en tjenestekonto med profilen Technician | sak (hendelse eller forespørsel), oppfølginger, løsning (status «Løst»); vedlikeholdsvindu som endring, løst ved slutten. Hastegrad etter overvåkerens prioritet. Valgfritt: enhet, ITIL-kategori, forespørselens kilde |
| ServiceNow | adressen til instansen, konto og passord eller OAuth-klient; rollen itil | hendelse, arbeidsnotater, innstillbar løsningstilstand og løsningskode (tom kode: en aktiv kode i instansen); vedlikeholdsvindu som endringsforespørsel (`change_request`, innstillbar type), notat ved slutten |
| Jira | adressen til nettstedet, API-token (Cloud) eller personlig tilgangstoken (Data Center), prosjektnøkkel | sak av valgt type (valgfrie typer for incidenter og vedlikeholdsvinduer), kommentarer, overgang til en fullført status |
| iTop | adresse, konto med profilen «REST Services User», organisasjon, team og agent | brukerforespørsel (eller hendelse, innstillbar klasse), privat logg; ved gjenoppretting tildeling til teamet og agenten (iTop løser ikke en ny forespørsel) og deretter løsning; vedlikeholdsvindu som normal endring, notat ved slutten, lukking overlatt til endringsprosessen |
| Znuny | adresse som slutter på `/otrs`, agent og passord, eksisterende kundebruker, webtjeneste importert fra malen GenericTicketConnectorREST | sak i valgt kø med en intern artikkel, deretter interne artikler, innstillbar lukkestatus («closed successful»); vedlikeholdsvindu som sak av valgt type. Lesingene går gjennom en Znuny-økt: passordet står aldri i en adresse |
| Redmine | adresse, API-nøkkel (REST-webtjenesten slått på), prosjekt | sak med valgt tracker, notater, lukket status; vedlikeholdsvindu som sak datert etter vinduet |

GLPI, iTop, Znuny og Redmine godtar en http-adresse for et verktøy på nettverket ditt; ServiceNow og Jira krever https. Et verktøy på et privat nettverk nås bare når arbeidsområdet tillater private mål (egendrift).

Prøvd i desember 2026 mot Jira Cloud, en utviklerinstans av ServiceNow (konto med bare rollen itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 og Redmine 6.1.7: for hvert av dem test av kanalen, meldt incident åpnet og deretter løst, vedlikeholdsvindu åpnet som endring og deretter lukket, tildeling gjort i verktøyet og deretter lest på nytt. Jira: en ekte alarm åpnet en sak på 30 sekunder, og en sak som ble lukket for hånd ble lest på nytt uten at alarmen ble lukket. ServiceNow: «Solution provided» finnes ikke lenger i den instansen; står feltet tomt, hentes løsningskoden fra kodene instansen godtar.

## Eskaleringer

I alternativene til en overvåker: hvis en gruppe forblir ikke-OK og uten kvittering etter en frist (for eksempel 15 minutter), varsler HYPHA andre kanaler, med egen melding. Flere trinn kan følge etter hverandre.

## Planlagte rapporter

**Innstillinger › Rapporter** sender på e-post, etter valgt tidsplan:

- en **oppsummering**: tilgjengelighet for verter, alarmer etter prioritet, de mest støyende overvåkerne, varighet på problemer, SLO-er, incidenter, verter som har dukket opp eller forsvunnet, ventende sikkerhetsoppdateringer, sertifikater som skal fornyes innen 30 dager;
- **SLO-statusen**;
- et **dashbord** gjengitt som verdier og små diagrammer.

Hver rapport har en forhåndsvisning og en knapp for å sende nå.
