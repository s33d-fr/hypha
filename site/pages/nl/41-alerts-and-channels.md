---
id: alerts
path: /nl/docs/alerts-and-channels/
title: Alarmen, het overzicht Problemen en meldingskanalen
nav: Alarmen en kanalen
section: Alarmeren en handelen
order: 41
updated: 2026-12-19
description: "Het overzicht Problemen van HYPHA, bevestiging, prioriteiten, escalaties, de meldingskanalen (e-mail, pushmeldingen, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) en de ticketsystemen: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
lead: Eén enkele lijst van wat er misgaat, gesorteerd op prioriteit, en meldingen die aankomen op de plek waar het team werkt.
---
## Het overzicht Problemen

Bovenaan de zijbalk toont **Problemen** elke monitorgroep van de omgeving die niet OK is, gesorteerd op prioriteit en daarna op leeftijd. Het aantal onbevestigde problemen blijft zichtbaar in de zijbalk.

Per regel: prioriteit, status, monitor, groep, host, waarde, lopende duur, bevestiging, laatste melding. Acties:

- **Bevestigen**, met een opmerking: hermeldingen en escalaties stoppen; een terugkeer naar OK heft de bevestiging op. Met meervoudige selectie bevestig je in bulk.
- **Uitleggen**: de AI van S33D beschrijft de waarschijnlijke oorzaak (zie [Uitleggen en herstellen](/nl/docs/explain-and-repair/)).
- **In downtime zetten** (zie [Downtimes](/nl/docs/downtimes/)).
- **Een incident openen**, vooraf ingevuld met de monitor, de groep en hun geschiedenis (zie [Incidenten](/nl/docs/incidents/)).

Filters: prioriteit, status, bevestigd of niet, vastgehouden door een downtime of een afhankelijkheid, vrije tekst.

## Prioriteiten

| Prioriteit | Kleur | Voorgesteld gebruik |
|---|---|---|
| P1 | rood | service onbeschikbaar voor klanten |
| P2 | oranje | storing die erger wordt of een functie treft |
| P3 | geel | degradatie die binnen de dag moet worden afgehandeld |
| P4 | blauw | in te plannen |
| P5 | grijs | informatie |

## Meldingskanalen

**Instellingen › Meldingskanalen** (rol beheerder). Elk kanaal heeft een knop **Een test sturen**.

| Kanaal | Instellingen |
|---|---|
| E-mail | een of meer adressen; eenvoudig HTML-bericht met de status, waarde, drempel, link naar de monitor en naar de uitleg, en de laatste logregels van de host |
| Pushmeldingen | alle leden van de omgeving of geselecteerde leden; melding op de telefoons en computers die ze hebben ingeschakeld, met de link naar het probleem en zijn uitleg, en een knop **Bevestigen** (zie [Mobiele app](/nl/docs/mobile-app/)) |
| Webhook | adres en headers; JSON-body `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adres van de inkomende webhook |
| Telegram | bottoken en chat-identificatie |
| ntfy | server, topic, optioneel token |
| PagerDuty | routeringssleutel (Events API v2): trigger en daarna resolve |
| Opsgenie | API-sleutel en regio (EU of US): aanmaken en daarna sluiten |
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | ticketsystemen, gekoppeld in Instellingen › Ticketbeheer (zie hieronder) |

Elke verzending heeft 10 seconden om te slagen en twee nieuwe pogingen. De geheimen van een kanaal (tokens, sleutels, headers) worden nooit meer getoond.

SMS-meldingen, gepland voor de abonnementen Pro en Entreprise (€ 0,10 excl. btw per stuk), zijn nog niet geopend.

### Ticketsystemen

Instellingen › **Ticketbeheer** koppelt GLPI, ServiceNow, Jira (Cloud of Data Center, Jira Service Management inbegrepen), iTop, Znuny (of OTRS Community) en Redmine. HYPHA opent daar drie soorten tickets:

- **Problemen**: het hulpmiddel wordt als kanaal toegevoegd aan de monitors die tickets moeten openen. Eén ticket per monitor en groep zolang het niet is opgelost. Standaard opent alleen een alarm er een; de instelling “Waarschuwing en alarm” voegt waarschuwingen en ontbrekende gegevens toe.
- **Gemelde incidenten**: het vakje **Incidenten** van een hulpmiddel opent daar een ticket voor elk gemeld incident (zie [Incidenten](/nl/docs/incidents/)), ongeacht de ernst. Elke statuswijziging schrijft er een notitie in; het opgeloste incident lost het ticket op. De tickets van een incident staan op de pagina ervan.
- **Onderhoudsvensters**: met het vakje voor onderhoudsvensters wordt elk gepland onderhoudsvenster een **wijziging** (zie [Downtimes](/nl/docs/downtimes/)), met zijn venster. Een aanpassing schrijft er een notitie in; het einde van het venster of het verwijderen van het onderhoudsvenster sluit de wijziging (ServiceNow en iTop: alleen een notitie, het sluiten van een wijziging blijft bij hun wijzigingsproces). Een onderhoudsvenster dat bij het aanmaken al voorbij is, opent niets; een terugkerend onderhoudsvenster opent één enkele wijziging.

De titel draagt een stabiele referentie (`[HYPHA-1a2b3c4d5e]`), die ook in het correlatieveld van ServiceNow en als Jira-label wordt geschreven. Volgende meldingen (herinnering, escalatie, instabiliteit, herhaling) schrijven een notitie op het open ticket. Bij herstel lost HYPHA het ticket op en leest het daarna opnieuw: een oplossing die het hulpmiddel niet heeft doorgevoerd, wordt als fout getoond.

**Bijhouden**: elke twee minuten leest HYPHA elk open ticket opnieuw. Het nummer, de status en de toegewezen persoon worden getoond bij het probleem, bij het incident en in Instellingen › Ticketbeheer. Een ticket dat in het hulpmiddel met de hand is gesloten, sluit het alarm nooit; een herstel dat niet kon worden doorgegeven, wordt bij dit opnieuw lezen ingehaald.

Er gaat niets verloren als het hulpmiddel onbereikbaar is: het verzoek wacht in de wachtrij van HYPHA en wordt 24 uur lang opnieuw geprobeerd na 1, 2, 5, 15, 30 en daarna 60 minuten (of na de vertraging die het hulpmiddel vraagt). Vóór elke aanmaak zoekt HYPHA de referentie in het hulpmiddel: een verzending die na de aanmaak werd afgebroken, neemt het bestaande ticket over in plaats van een tweede te openen. **Test versturen** opent een ticket, schrijft er een notitie in en lost het meteen op.

| Hulpmiddel | Toegang | Wat HYPHA doet |
|---|---|---|
| GLPI | adres van de REST-API (`apirest.php`), applicatietoken, API-token van een gebruiker (Preferences › Remote access keys), bij voorkeur een serviceaccount met het profiel Technician | ticket (incident of aanvraag), opvolgingen, oplossing (status “Opgelost”); onderhoudsvenster als wijziging, aan het einde opgelost. Urgentie volgens de prioriteit van de monitor. Optioneel: entiteit, ITIL-categorie, bron van de aanvraag |
| ServiceNow | adres van de instance, account en wachtwoord of OAuth-client; rol itil | incident, werknotities, instelbare oplossingsstatus en oplossingscode (lege code: een actieve code van de instance); onderhoudsvenster als change request (`change_request`, instelbaar type), notitie aan het einde |
| Jira | adres van de site, API-token (Cloud) of persoonlijk toegangstoken (Data Center), projectsleutel | ticket van het gekozen type (optionele typen voor incidenten en onderhoudsvensters), opmerkingen, transitie naar een afgeronde status |
| iTop | adres, account met het profiel “REST Services User”, organisatie, team en agent | gebruikersverzoek (of incident, instelbare klasse), privélogboek; bij herstel toewijzing aan het team en de agent (iTop lost geen nieuw verzoek op) en daarna oplossing; onderhoudsvenster als normale wijziging, notitie aan het einde, sluiten overgelaten aan het wijzigingsproces |
| Znuny | adres dat eindigt op `/otrs`, agent en wachtwoord, bestaande klantgebruiker, webservice geïmporteerd uit het sjabloon GenericTicketConnectorREST | ticket in de gekozen wachtrij met een intern artikel, daarna interne artikelen, instelbare sluitstatus (“closed successful”); onderhoudsvenster als ticket van het gekozen type. Het opnieuw lezen gaat via een Znuny-sessie: het wachtwoord staat nooit in een adres |
| Redmine | adres, API-sleutel (REST-webservice ingeschakeld), project | issue van de gekozen tracker, notities, gesloten status; onderhoudsvenster als issue met de data van het venster |

GLPI, iTop, Znuny en Redmine accepteren een http-adres voor een hulpmiddel in uw netwerk; ServiceNow en Jira vereisen https. Een hulpmiddel in een privénetwerk wordt alleen bereikt als de omgeving privédoelen toestaat (zelf hosten).

Getest in december 2026 met Jira Cloud, een ontwikkelaarsinstance van ServiceNow (account met alleen de rol itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 en Redmine 6.1.7: telkens test van het kanaal, gemeld incident geopend en daarna opgelost, onderhoudsvenster geopend als wijziging en daarna gesloten, toewijzing gedaan in het hulpmiddel en daarna teruggelezen. Jira: een echt alarm opende binnen 30 seconden een ticket, en een met de hand gesloten ticket werd teruggelezen zonder het alarm te sluiten. ServiceNow: “Solution provided” bestaat niet meer op die instance; als het veld leeg blijft, wordt de oplossingscode gekozen uit de codes die de instance aanvaardt.

## Escalaties

In de opties van een monitor: als een groep na een vertraging (bijvoorbeeld 15 minuten) niet OK en onbevestigd blijft, meldt HYPHA zich bij andere kanalen, met hun eigen bericht. Meerdere stappen kunnen op elkaar volgen.

## Geplande rapporten

**Instellingen › Rapporten** verstuurt per e-mail, volgens het gekozen schema:

- een **overzicht**: beschikbaarheid van hosts, alarmen per prioriteit, luidruchtigste monitoren, duur van problemen, SLO’s, incidenten, hosts die zijn verschenen of verdwenen, openstaande beveiligingsupdates, certificaten die binnen 30 dagen moeten worden vernieuwd;
- de **SLO-status**;
- een **dashboard** weergegeven als waarden en kleine grafieken.

Elk rapport heeft een voorvertoning en een knop om direct te versturen.
