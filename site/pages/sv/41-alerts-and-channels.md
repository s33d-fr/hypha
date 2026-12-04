---
id: alerts
path: /sv/docs/alerts-and-channels/
title: Larm, vyn Problem och aviseringskanaler
nav: Larm och kanaler
section: Larma och agera
order: 41
updated: 2026-11-21
description: "HYPHA:s vy Problem, kvittering, prioriteter, eskaleringar och de tretton aviseringskanalerna: e-post, pushnotiser, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: En enda lista över vad som är fel, sorterad efter prioritet, och aviseringar som når platsen där teamet arbetar.
---
## Vyn Problem

Överst i sidofältet listar **Problem** varje övervakargrupp i miljön som inte är OK, sorterad efter prioritet och därefter ålder. Antalet okvitterade problem förblir synligt i sidofältet.

För varje rad: prioritet, tillstånd, övervakare, grupp, värd, värde, pågående varaktighet, kvittering, senaste avisering. Åtgärder:

- **Kvittera**, med en kommentar: nya aviseringar och eskaleringar upphör; vid en återgång till OK hävs kvitteringen. Med flerval kvitterar du i bulk.
- **Förklara**: S33D:s AI beskriver den sannolika orsaken (se [Förklara och reparera](/sv/docs/explain-and-repair/)).
- **Sätt i driftstopp** (se [Driftstopp](/sv/docs/downtimes/)).
- **Öppna en incident**, förifylld med övervakaren, gruppen och deras historik (se [Incidenter](/sv/docs/incidents/)).

Filter: prioritet, tillstånd, kvitterad eller inte, hållen av ett driftstopp eller ett beroende, fri text.

## Prioriteter

| Prioritet | Färg | Föreslagen användning |
|---|---|---|
| P1 | röd | tjänsten nere för kunderna |
| P2 | orange | avbrott som förvärras eller drabbar en funktion |
| P3 | gul | försämring som ska hanteras inom dagen |
| P4 | blå | att planera |
| P5 | grå | information |

## Aviseringskanaler

**Inställningar › Aviseringskanaler** (rollen administratör). Varje kanal har en knapp **Skicka ett test**.

| Kanal | Inställningar |
|---|---|
| E-post | en eller flera adresser; enkelt HTML-meddelande med tillstånd, värde, tröskel, länk till övervakaren och till förklaringen samt värdens senaste loggrader |
| Pushnotiser | alla medlemmar i miljön eller utvalda medlemmar; avisering på de telefoner och datorer de har aktiverat, med länken till problemet och dess förklaring, och en knapp **Kvittera** (se [Mobilapp](/sv/docs/mobile-app/)) |
| Webhook | adress och rubriker; JSON-body `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adress till inkommande webhook |
| Telegram | bottoken och chattidentifierare |
| ntfy | server, topic, valfri token |
| PagerDuty | routingnyckel (Events API v2): trigger och därefter resolve |
| Opsgenie | API-nyckel och region (EU eller US): skapa och därefter stänga |
| GLPI | adress till REST-API:et, applikationstoken och en användares API-token: ärende öppnas vid larm, löses vid återhämtning (se nedan) |

Varje sändning har 10 sekunder på sig att lyckas, och två nya försök. En kanals hemligheter (token, nycklar, rubriker) visas aldrig igen.

SMS-aviseringar, planerade för planerna Pro och Entreprise (0,10 euro exkl. moms per styck), är inte öppna ännu.

### GLPI-kanal

Ett larm öppnar ett ärende i [GLPI](https://glpi-project.org) via dess REST-API (`apirest.php`); återhämtningen löser det.

- **Larm** (ALERT, WARN, inga data): ett ärende öppnas, med övervakaren och gruppen som rubrik följt av en stabil referens (`[HYPHA-1a2b3c4d5e]`); dess brådska följer övervakarens prioritet (P1 mycket hög till P5 mycket låg). Så länge ärendet inte är löst lägger påminnelser, eskaleringar och förvärring till en **uppföljning** i det i stället för att öppna ett annat ärende.
- **Återhämtning**: en uppföljning ”återställd”, därefter en **lösning**: ärendet blir ”Löst” (stängningen ligger kvar hos GLPI och dess godkännanderegel).
- **Skicka ett test**: ett ärende som öppnas och löses direkt.

Inställningar: adressen (`https://your-glpi/apirest.php`, eller GLPI-adressen, kompletteras automatiskt), **applikationstoken** (Setup › General › API: aktivera REST-API:et och skapa sedan en API-klient med sin token) och **en användares API-token** (Preferences › Remote access keys), helst ett tjänstekonto med profilen Technician (får skapa ärenden och lägga till uppföljningar och lösningar). Valfritt: typ (incident eller begäran), enhet, ITIL-kategori, begärans källa (numeriska ID:n i GLPI). API:et nås enbart med token: ingen inloggning eller lösenord. En session öppnas och stängs för varje sändning. Ett GLPI i ett privat nätverk nås bara när miljön tillåter privata mål (egen drift).

Testat mot GLPI 12.0.2 (officiell avbildning, MariaDB 11.4): ärende öppnat med brådskan ”mycket hög” för en P1-övervakare, uppföljning tillagd av påminnelsen, uppföljning och lösning vid återhämtning (status ”Löst”), kanaltest, nekad token (felet `ERROR_GLPI_LOGIN_USER_TOKEN` visat som det är).

## Eskaleringar

I en övervakares alternativ: om en grupp förblir icke-OK och okvitterad efter en fördröjning (till exempel 15 minuter) aviserar HYPHA andra kanaler, med deras eget meddelande. Flera steg kan följa på varandra.

## Schemalagda rapporter

**Inställningar › Rapporter** skickar med e-post, enligt det valda schemat:

- en **sammanfattning**: värdars tillgänglighet, larm per prioritet, mest brusande övervakare, problemens varaktighet, SLO, incidenter, värdar som dykt upp eller försvunnit, väntande säkerhetsuppdateringar, certifikat som ska förnyas inom 30 dagar;
- **SLO-statusen**;
- en **instrumentpanel** återgiven som värden och små diagram.

Varje rapport har en förhandsvisning och en knapp för att skicka direkt.
