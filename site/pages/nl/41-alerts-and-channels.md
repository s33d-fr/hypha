---
id: alerts
path: /nl/docs/alerts-and-channels/
title: Alarmen, het overzicht Problemen en meldingskanalen
nav: Alarmen en kanalen
section: Alarmeren en handelen
order: 41
updated: 2026-11-21
description: "Het overzicht Problemen van HYPHA, bevestiging, prioriteiten, escalaties en de dertien meldingskanalen: e-mail, pushmeldingen, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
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
| GLPI | adres van de REST-API, applicatietoken en het API-token van een gebruiker: ticket geopend bij alarm, opgelost bij herstel (zie hieronder) |

Elke verzending heeft 10 seconden om te slagen en twee nieuwe pogingen. De geheimen van een kanaal (tokens, sleutels, headers) worden nooit meer getoond.

SMS-meldingen, gepland voor de abonnementen Pro en Entreprise (€ 0,10 excl. btw per stuk), zijn nog niet geopend.

### GLPI-kanaal

Een alarm opent een ticket in [GLPI](https://glpi-project.org) via zijn REST-API (`apirest.php`); het herstel lost het op.

- **Alarm** (ALERT, WARN, geen gegevens): er wordt een ticket geopend, met als titel de monitor en groep gevolgd door een stabiele referentie (`[HYPHA-1a2b3c4d5e]`); de urgentie volgt de prioriteit van de monitor (P1 zeer hoog tot P5 zeer laag). Zolang dat ticket niet is opgelost, voegen herinneringen, escalaties en verslechtering er een **opvolging** aan toe in plaats van een ander ticket te openen.
- **Herstel**: een opvolging “hersteld” en daarna een **oplossing**: het ticket wordt “Opgelost” (sluiten blijft bij GLPI en zijn goedkeuringsregel).
- **Een test sturen**: een ticket dat wordt geopend en meteen opgelost.

Instellingen: het adres (`https://your-glpi/apirest.php`, of het adres van GLPI, automatisch aangevuld), het **applicatietoken** (Setup › General › API: de REST-API inschakelen en daarna een API-client met zijn token) en het **API-token van een gebruiker** (Preferences › Remote access keys), bij voorkeur een serviceaccount met het profiel Technician (mag tickets aanmaken en opvolgingen en oplossingen toevoegen). Optioneel: type (incident of verzoek), entiteit, ITIL-categorie, bron van het verzoek (numerieke ID’s van GLPI). De API wordt alleen met tokens benaderd: geen aanmeldnaam of wachtwoord. Voor elke verzending wordt een sessie geopend en daarna gesloten. Een GLPI in een privénetwerk wordt alleen bereikt als de omgeving privédoelen toestaat (zelf hosten).

Getest tegen GLPI 12.0.2 (officiële image, MariaDB 11.4): ticket geopend met urgentie “zeer hoog” voor een P1-monitor, opvolging toegevoegd door de herinnering, opvolging en oplossing bij herstel (status “Opgelost”), kanaaltest, geweigerd token (de fout `ERROR_GLPI_LOGIN_USER_TOKEN` getoond zoals ze is).

## Escalaties

In de opties van een monitor: als een groep na een vertraging (bijvoorbeeld 15 minuten) niet OK en onbevestigd blijft, meldt HYPHA zich bij andere kanalen, met hun eigen bericht. Meerdere stappen kunnen op elkaar volgen.

## Geplande rapporten

**Instellingen › Rapporten** verstuurt per e-mail, volgens het gekozen schema:

- een **overzicht**: beschikbaarheid van hosts, alarmen per prioriteit, luidruchtigste monitoren, duur van problemen, SLO’s, incidenten, hosts die zijn verschenen of verdwenen, openstaande beveiligingsupdates, certificaten die binnen 30 dagen moeten worden vernieuwd;
- de **SLO-status**;
- een **dashboard** weergegeven als waarden en kleine grafieken.

Elk rapport heeft een voorvertoning en een knop om direct te versturen.
