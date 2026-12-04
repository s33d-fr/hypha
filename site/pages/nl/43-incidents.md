---
id: incidents
path: /nl/docs/incidents/
title: Incidenten en post-mortems
nav: Incidenten
section: Alarmeren en handelen
order: 43
updated: 2026-11-19
description: Meld en volg een incident in HYPHA, houd de tijdlijn bij, informeer het publiek en laat daarna de AI van S33D de post-mortem opstellen.
lead: Melden, volgen, oplossen, leren. De tijdlijn vult zichzelf en de AI schrijft het eerste concept van de post-mortem.
---
## Een incident melden

- Vanuit het overzicht Problemen: **Een incident openen** op een alarm. De titel, de ernst (overgenomen van de prioriteit) en de link naar de monitor worden ingevuld, en de tijdlijn begint met de geschiedenis van de groep.
- Vanaf de pagina **Incidenten**: titel, ernst van 1 tot 5, commandant, impact voor klanten.

Elk incident krijgt een nummer binnen de omgeving.

## Volgen

- **Status** en **ernst** kunnen worden gewijzigd; elke wijziging komt in de tijdlijn.
- **Tijdlijn**: notities van het team, openbare updates en, zolang het incident open is, elke statuswijziging van de gekoppelde monitoren.
- **Links** naar monitoren, hosts, services.
- **Grafieken** van de gekoppelde monitoren over de duur van het incident.
- **Meldingen**: aanmaken en statuswijzigingen gaan naar de incidentkanalen van de omgeving.

## Het publiek informeren

Koppel het incident aan een of meer [statuspagina’s](/nl/docs/status-pages/): zijn titel, status en openbare updates verschijnen daar, zonder enige interne gegevens.

## De post-mortem

Tabblad **Post-mortem**, knop **Opstellen met AI**. HYPHA verzamelt de tijdlijn, de gekoppelde alarmen en de foutlogboeken van de betrokken hosts tijdens het incident, waarna het model van S33D in Markdown schrijft:

- samenvatting, impact, tijdlijn;
- hoofdoorzaak;
- wat werkte, wat niet;
- acties, als tabel: actie, eigenaar, vervaldatum.

De tekst blijft bewerkbaar. Het opstellen wordt vastgelegd in de tijdlijn. Het aantal AI-concepten hangt af van het abonnement: zie [prijzen](/nl/pricing/).
