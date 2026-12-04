---
id: billing
path: /nl/docs/plans-and-billing/
title: Abonnementen, limieten en facturering
nav: Abonnementen en facturering
section: Beheren
order: 51
updated: 2026-11-19
description: Kies en wijzig een HYPHA-abonnement, begrijp de limieten van Découverte, de verbruiksgebonden facturering van Pro, de jaarlijkse verbintenis, btw, facturen en de terugkeer naar Découverte.
lead: De pagina Instellingen › Abonnement en facturering toont je abonnement, je limieten, je verbruik en de raming voor de periode. De prijzen staan op de pagina Prijzen.
---
{{video:7-formule-et-consommation}}

## Abonnementen in één oogopslag

| Abonnement | Voor | Prijs excl. btw |
|---|---|---|
| Libre | zelf hosten, zonder limiet | € 0 |
| Découverte | gehoste dienst, om te proberen of voor een klein serverpark | € 0, geen creditcard |
| Pro | gehoste dienst, op basis van verbruik | € 2 per host per maand, € 1,50 bij een jaarabonnement |
| Entreprise | Pro met gegarandeerde ondersteuning en een AVG-contract | Pro + € 250 per maand |

Elk abonnement wordt toegelicht op de pagina [Prijzen](/nl/pricing/), en de contractuele regels staan in de [verkoopvoorwaarden](/nl/terms/).

## De pagina Abonnement en facturering

**Instellingen › Abonnement en facturering** toont:

- je abonnement, de status van het abonnement, de lopende periode, de toegepaste btw, de gekozen bewaartermijn;
- **Limieten en verbruik**: hosts en apparaten die in het laatste uur actief waren, vandaag ontvangen logboeken en traces, vanuit S33D uitgevoerde tests, statuspagina’s, de uitleggen van deze maand;
- de **hosts die in de afgelopen 24 uur door een limiet zijn geweigerd**;
- de **raming voor de lopende periode**, berekend zoals de factuur, en bij Découverte wat Pro deze maand met jouw verbruik zou kosten.

Alleen de **eigenaar** van de omgeving kiest het abonnement en beheert de facturering.

## Wanneer een limiet van Découverte is bereikt

HYPHA rekent nooit stilzwijgend af: een bereikte limiet weigert wat erboven uitkomt, meldt dat en factureert niets.

| Limiet | Wat er gebeurt |
|---|---|
| 5 actieve hosts | hosts die er al zijn houden hun plaats; nog een host wordt geweigerd en zijn gegevens worden niet opgeslagen. Een host die een uur stil is, geeft zijn plaats vrij. |
| 10 apparaten of cloudresources | zelfde regel |
| 500 MB logboeken en traces per dag | verzendingen worden geweigerd tot middernacht UTC; geweigerde regels worden geteld |
| 10 vanuit S33D uitgevoerde tests, hoogstens elke 5 minuten | nog een test aanmaken wordt geweigerd; een test die door je agents wordt uitgevoerd, is niet beperkt |
| 30 AI-uitleggen per maand | weer beschikbaar op de 1e van de maand |
| 1 statuspagina | nog een pagina aanmaken wordt geweigerd |

Een banner in de interface en het bericht dat de agent terugkrijgt, zeggen welke limiet is bereikt. De agent laat de geweigerde verzending dan vallen zonder haar op te slaan, om zijn buffer niet te vullen.

Bewaartermijn bij Découverte: logboeken en traces 3 dagen zichtbaar, metrieken 1 dag in volledige resolutie en 30 dagen in resolutie van 5 minuten.

## Beschermingsplafonds van de dienst

Bovenop de limieten van het abonnement heeft een omgeving met het abonnement Découverte dagelijkse plafonds (UTC-dag) die de gedeelde dienst beschermen: ze liggen minstens tien keer boven de grootste gemeten omgeving, en normaal gebruik komt er niet in de buurt. De abonnementen Pro en Entreprise, die per host worden betaald, hebben ze niet, evenmin als het interne abonnement van S33D en zelf hosten.

| Signaal | Plafond per dag |
|---|---|
| Metriekpunten | 450 miljoen |
| Controleresultaten | 30 miljoen |
| Gebeurtenissen | 1 miljoen |
| Procesrijen | 30 miljoen |
| Rijen netwerkverbindingen | 50 miljoen |
| Containerrijen | 20 miljoen |
| Inventarispakketten | 5 miljoen |
| Databasequeries (DBM) | 2 miljoen |
| RUM-gebeurtenissen | 20 miljoen per omgeving, 5 miljoen per applicatie |
| Actieve metriekreeksen (gezien in 24 u) | 200.000 |

Een bereikt plafond weigert de verzendingen van dat signaal tot middernacht UTC (antwoord 402, dat de agent laat vallen), telt ze, schrijft een gebeurtenis in de omgeving en toont een banner in **Instellingen › Abonnement en facturering**. Bij het plafond voor reeksen worden alleen nieuwe reeksen geweigerd: bekende reeksen gaan door. Ongeacht het abonnement is elke ingestiesleutel ook beperkt tot 6.000 verzoeken per minuut en per serviceproces (antwoord 429, dat de agent later opnieuw verstuurt). Schrijf naar [contact@s33d.fr](mailto:contact@s33d.fr) als een plafond normaal gebruik in de weg zit.

## Overstappen naar Pro

1. **Instellingen › Abonnement en facturering › Pro kiezen**.
2. Kies maandelijkse facturering (geen verbintenis) of jaarlijkse facturering (een aantal vastgelegde hosts, vooraf betaald).
3. Vul het factuur-e-mailadres in, het land en, voor een bedrijf, de bedrijfsnaam en het Europese btw-nummer.
4. De betaling verloopt op de beveiligde pagina van Stripe. Het abonnement gaat in zodra Stripe de betaling bevestigt.

## Hoe Pro wordt gefactureerd

- **Hosts naar werkelijk gebruik**, per uur geteld, niet op de piek: een host die de halve maand aanwezig is, telt als een halve hostmaand.
- **Netwerkapparaten en cloudresources**: € 0,50 excl. btw per stuk per maand, ook per uur geteld.
- **Logboeken en traces**: 10 GB logboeken en 5 GB traces inbegrepen per host per maand, gebundeld over de omgeving; daarboven € 0,10 excl. btw per ontvangen GB.
- **Verlengde bewaartermijn** (optie): 30 dagen (+ € 0,05 excl. btw per ontvangen GB) of 90 dagen (+ € 0,15 excl. btw per ontvangen GB), voor logboeken en traces die vanaf de dag van de keuze zijn ontvangen.
- **Vanuit S33D uitgevoerde tests**: 50 tests inbegrepen; daarboven € 1 excl. btw per 10.000 uitvoeringen.
- De maandperiode loopt van de 1e tot de laatste dag van de maand. Het verbruik gaat elk uur naar Stripe; de factuur van de maand neemt het totaal over.
- **Jaarlijks**: vastgelegde hosts worden vooraf betaald (€ 18 excl. btw per host per jaar); uren boven de verbintenis volgen de maandprijs.

## Btw en facturen

- Prijzen zijn exclusief btw. Franse btw van 20%.
- Een bedrijf in een ander land van de Europese Unie met een geldig btw-nummer (door Stripe gecontroleerd via VIES): btw verlegd, vermeld onderaan de factuur.
- Facturen en betaalmethode: de knop **Betaling en facturen**, die het portaal van Stripe opent.
- HYPHA ziet nooit je bankgegevens.

## Kortingen

- Non-profitorganisaties, onderwijs, onderzoek: −50% op Pro-hosts, op aanvraag bij S33D met bewijsstuk; S33D past de korting toe op je omgeving.
- Lokale overheden: Pro-prijs, betaling via een Frans administratief mandaat (mandat administratif) mogelijk.

## Wijzigen of stoppen

- **Overstappen naar Entreprise**: de maandelijkse bijdrage van € 250 excl. btw komt erbij, naar rato voor de lopende maand. **Terug naar Pro** haalt haar weg met een tegoed naar rato.
- **Terug naar Découverte**: het abonnement eindigt aan het einde van de lopende periode (of van de jaarlijkse verbintenis). Het verbruik van de periode wordt nog gefactureerd, daarna gelden de limieten van Découverte.
