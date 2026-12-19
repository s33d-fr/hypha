---
id: alerts
path: /sv/docs/alerts-and-channels/
title: Larm, vyn Problem och aviseringskanaler
nav: Larm och kanaler
section: Larma och agera
order: 41
updated: 2026-12-19
description: "HYPHA:s vy Problem, kvittering, prioriteter, eskaleringar, aviseringskanalerna (e-post, pushnotiser, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) och ärendehanteringsverktygen: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | ärendehanteringsverktyg, anslutna i Inställningar › Ärendehantering (se nedan) |

Varje sändning har 10 sekunder på sig att lyckas, och två nya försök. En kanals hemligheter (token, nycklar, rubriker) visas aldrig igen.

SMS-aviseringar, planerade för planerna Pro och Entreprise (0,10 euro exkl. moms per styck), är inte öppna ännu.

### Ärendehanteringsverktyg

Inställningar › **Ärendehantering** ansluter GLPI, ServiceNow, Jira (Cloud eller Data Center, Jira Service Management inräknat), iTop, Znuny (eller OTRS Community) och Redmine. HYPHA öppnar där tre sorters ärenden:

- **Problem**: verktyget läggs till som kanal på de övervakare som ska öppna ärenden. Ett ärende per övervakare och grupp så länge det inte är löst. Som standard öppnar bara ett larm ett ärende; inställningen ”Varning och larm” lägger till varningar och saknade data.
- **Anmälda incidenter**: rutan **Incidenter** för ett verktyg öppnar där ett ärende för varje anmäld incident (se [Incidenter](/sv/docs/incidents/)), oavsett allvarlighetsgrad. Varje statusändring skriver en anteckning; när incidenten löses löses ärendet. En incidents ärenden visas på dess sida.
- **Underhållsfönster**: med rutan för underhållsfönster blir varje planerat underhållsfönster en **ändring** (se [Driftstopp](/sv/docs/downtimes/)), med sitt tidsfönster. En redigering skriver en anteckning; fönstrets slut eller borttagningen av underhållsfönstret stänger ändringen (ServiceNow och iTop: bara en anteckning, stängningen av en ändring ligger kvar hos deras ändringsprocess). Ett underhållsfönster som redan är slut när det skapas öppnar ingenting; ett återkommande underhållsfönster öppnar en enda ändring.

Rubriken bär en stabil referens (`[HYPHA-1a2b3c4d5e]`), som också skrivs i ServiceNows korrelationsfält och som Jira-etikett. Följande aviseringar (påminnelse, eskalering, instabilitet, upprepning) skriver en anteckning på det öppna ärendet. Vid återhämtning löser HYPHA ärendet och läser det sedan igen: en lösning som verktyget inte har genomfört visas som ett fel.

**Bevakning**: varannan minut läser HYPHA om varje öppet ärende. Numret, statusen och den tilldelade personen visas på problemet, på incidenten och i Inställningar › Ärendehantering. Ett ärende som stängs för hand i verktyget stänger aldrig larmet; en återhämtning som inte kunde överföras tas igen vid denna omläsning.

Inget går förlorat när verktyget inte går att nå: begäran väntar i HYPHA:s kö och görs om efter 1, 2, 5, 15, 30 och därefter 60 minuter (eller efter den fördröjning som verktyget begär) i 24 timmar. Före varje skapande söker HYPHA efter referensen i verktyget: en sändning som avbröts efter skapandet tar över det befintliga ärendet i stället för att öppna ett andra. **Skicka ett test** öppnar ett ärende, skriver en anteckning i det och löser det direkt.

| Verktyg | Åtkomst | Vad HYPHA gör |
|---|---|---|
| GLPI | adress till REST-API:et (`apirest.php`), applikationstoken, en användares API-token (Preferences › Remote access keys), helst ett tjänstekonto med profilen Technician | ärende (incident eller begäran), uppföljningar, lösning (status ”Löst”); underhållsfönster som ändring, löst vid slutet. Brådska efter övervakarens prioritet. Valfritt: entitet, ITIL-kategori, begärans källa |
| ServiceNow | instansens adress, konto och lösenord eller OAuth-klient; rollen itil | incident, arbetsanteckningar, inställbart lösningstillstånd och lösningskod (tom kod: en aktiv kod i instansen); underhållsfönster som ändringsbegäran (`change_request`, inställbar typ), anteckning vid slutet |
| Jira | webbplatsens adress, API-token (Cloud) eller personlig åtkomsttoken (Data Center), projektnyckel | ärende av vald typ (valfria typer för incidenter och underhållsfönster), kommentarer, övergång till en slutförd status |
| iTop | adress, konto med profilen ”REST Services User”, organisation, team och agent | användarbegäran (eller incident, inställbar klass), privat logg; vid återhämtning tilldelning till teamet och agenten (iTop löser inte en ny begäran) och sedan lösning; underhållsfönster som normal ändring, anteckning vid slutet, stängningen lämnas åt ändringsprocessen |
| Znuny | adress som slutar på `/otrs`, agent och lösenord, befintlig kundanvändare, webbtjänst importerad från mallen GenericTicketConnectorREST | ärende i vald kö med en intern artikel, därefter interna artiklar, inställbart stängningstillstånd (”closed successful”); underhållsfönster som ärende av vald typ. Omläsningarna går via en Znuny-session: lösenordet står aldrig i en adress |
| Redmine | adress, API-nyckel (REST-webbtjänsten aktiverad), projekt | ärende med vald tracker, anteckningar, stängd status; underhållsfönster som ärende daterat efter fönstret |

GLPI, iTop, Znuny och Redmine godtar en http-adress för ett verktyg i ditt nätverk; ServiceNow och Jira kräver https. Ett verktyg i ett privat nätverk nås bara när miljön tillåter privata mål (egen drift).

Provat i december 2026 mot Jira Cloud, en utvecklarinstans av ServiceNow (konto med enbart rollen itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 och Redmine 6.1.7: för vart och ett test av kanalen, anmäld incident öppnad och sedan löst, underhållsfönster öppnat som ändring och sedan stängt, tilldelning gjord i verktyget och sedan tillbakaläst. Jira: ett verkligt larm öppnade ett ärende inom 30 sekunder, och ett ärende som stängts för hand lästes tillbaka utan att larmet stängdes. ServiceNow: ”Solution provided” finns inte längre i den instansen; lämnas fältet tomt tas lösningskoden från de koder som instansen godtar.

## Eskaleringar

I en övervakares alternativ: om en grupp förblir icke-OK och okvitterad efter en fördröjning (till exempel 15 minuter) aviserar HYPHA andra kanaler, med deras eget meddelande. Flera steg kan följa på varandra.

## Schemalagda rapporter

**Inställningar › Rapporter** skickar med e-post, enligt det valda schemat:

- en **sammanfattning**: värdars tillgänglighet, larm per prioritet, mest brusande övervakare, problemens varaktighet, SLO, incidenter, värdar som dykt upp eller försvunnit, väntande säkerhetsuppdateringar, certifikat som ska förnyas inom 30 dagar;
- **SLO-statusen**;
- en **instrumentpanel** återgiven som värden och små diagram.

Varje rapport har en förhandsvisning och en knapp för att skicka direkt.
