---
id: privacy
kind: page
path: /nl/privacy/
title: Privacybeleid van HYPHA
updated: 2026-12-19
description: "Hoe S33D persoonsgegevens verwerkt in de dienst HYPHA: account- en factureringsgegevens, monitoringgegevens van klanten, bewaartermijnen, verwerkers, hosting in Frankrijk, rechten van betrokkenen."
lead: HYPHA wordt door S33D gehost op de eigen infrastructuur, in Frankrijk. Deze pagina zegt welke gegevens we verwerken, waarom, hoe lang, met wie en hoe je je rechten uitoefent. Versie van 17 december 2026. Deze Nederlandse vertaling wordt ter informatie verstrekt; de Franse versie prevaleert.
---

> Deze vertaling dient ter informatie. Alleen de Franse versie is rechtsgeldig.

## 1. Wie je gegevens verwerkt

**S33D**, een Franse SARL met een maatschappelijk kapitaal van € 1.000, handels- en vennootschapsregister van Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Frankrijk. Contact voor elke vraag over je gegevens: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D treedt in twee hoedanigheden op:

| Gegevens | Rol van S33D |
|---|---|
| Accounts, leden, facturering, ondersteuning, beveiliging en meting van de site en de interface | **verwerkingsverantwoordelijke** |
| Monitoringgegevens die klanten versturen (metrieken, logboeken, traces, inventaris, gebeurtenissen) | **verwerker** voor de klant, die de verwerkingsverantwoordelijke is |

Bij zelf hosten (abonnement Libre) ontvangt S33D geen gegevens: alles blijft op de server van de klant.

## 2. Gegevens waarvoor S33D de verwerkingsverantwoordelijke is

| Gegevens | Doel | Rechtsgrond | Bewaartermijn |
|---|---|---|---|
| Account: identificatiecode, e-mailadres, naam, datum van de laatste aanmelding | toegang aanmaken en beveiligen, koppelen aan omgevingen | uitvoering van de overeenkomst | zolang het account bestaat; wissing op verzoek, of binnen 25 uur nadat je je S33D-account hebt verwijderd |
| Omgevingen: lidmaatschap, rol, uitnodigingen | rechten binnen een omgeving beheren | uitvoering van de overeenkomst | zolang de omgeving bestaat; je lidmaatschap verdwijnt met je account |
| Sessie: cookie `__Host-hypha_session`, IP-adres en browser van de sessie | je aangemeld houden | uitvoering van de overeenkomst | 7 dagen |
| Sessie van de iOS- en Android-apps: aanmeldtoken bewaard in de sleutelhanger (iOS) of de versleutelde opslag (Android) van het apparaat, IP-adres en appversie | de app aangemeld houden | uitvoering van de overeenkomst | 90 dagen, verlengd zolang de app wordt gebruikt; gewist bij afmelden |
| Meldingen op het apparaat: apparaattoken (app) of abonnementsadres (browser), sleutels voor de versleuteling van meldingen, taal | de waarschuwingen sturen die je hebt gekozen | uitvoering van de overeenkomst | zolang meldingen ingeschakeld blijven; gewist zodra Apple, Google of de maker van de browser meldt dat het apparaat verdwenen is |
| Auditlogboek: auteur, actie, object, datum, IP-adres, browser | beveiliging, bewijs van wijzigingen | gerechtvaardigd belang | 13 maanden; bij het verwijderen van je account verliezen je regels je naam, IP-adres en browser |
| Facturering: bedrijfsnaam, factuur-e-mailadres, land, btw-nummer, abonnement, verbruik, facturen | betaalde abonnementen factureren | uitvoering van de overeenkomst, wettelijke verplichting | 10 jaar voor boekhoudkundige stukken |
| Contact met de ondersteuning | verzoeken beantwoorden | uitvoering van de overeenkomst, gerechtvaardigd belang | 3 jaar na het laatste contact |
| Technische serverlogboeken: IP-adres, datum, opgevraagde pagina, browser | beveiliging en goede werking van de dienst | gerechtvaardigd belang, wettelijke verplichting | hoogstens 1 jaar |
| Meting van de interface: paginaweergaven, laadtijden, JavaScript-fouten, zonder adresparameters | traagheid en fouten in de interface verhelpen | gerechtvaardigd belang | 30 dagen |
| Meting van de iOS- en Android-app, na je toestemming: geopende schermen, gebaren, fouten en crashes, aanroepen naar hypha.s33d.fr (adres zonder parameters, status, duur), je accountnummer, model van het apparaat en systeemversie | problemen in de app oplossen | toestemming, op elk moment in te trekken in de Instellingen van de app | 30 dagen |

Het S33D-account dient om je aan te melden bij meerdere S33D-diensten. Kies je ervoor je aan te melden met Google, Microsoft, Apple, Facebook of GitHub, dan ontvangt S33D van die aanbieder alleen je identificatiecode, geverifieerde e-mailadres en naam; het heeft nooit toegang tot je wachtwoord.

S33D verkoopt geen gegevens en gebruikt ze niet voor reclame.

## 3. Monitoringgegevens

De gegevens die de klant naar de Dienst verstuurt, kunnen persoonsgegevens bevatten: gebruikersnamen of IP-adressen in logboeken, e-mailadressen, machinenamen, attributen van traces, adressen van pagina’s die zijn bekeken door de bezoekers van een site die met RUM wordt gevolgd. Voor deze gegevens geldt:

- de **klant is de verwerkingsverantwoordelijke**: hij kiest wat hij verstuurt, informeert de betrokken personen en beantwoordt hun verzoeken;
- **S33D is de verwerker**: het verwerkt deze gegevens alleen om de Dienst te leveren, volgens de configuratie van de klant, op grond van artikel 13 van de [verkoopvoorwaarden](/nl/terms/); het abonnement Entreprise omvat een ondertekende verwerkersovereenkomst;
- uitleg en post-mortems worden geschreven door het AI-model van S33D, op zijn eigen servers in Frankrijk. Gegevens die naar het model gaan, gaan naar geen enkele AI-aanbieder en worden niet gebruikt om een model te trainen;
- de klant heeft tools om te beperken wat hij verstuurt: maskering bij aankomst (regel `secrets` standaard aan; kaarten, IBAN’s, e-mailadressen, telefoonnummers, openbare IP-adressen, burgerservicenummers naar keuze), uitsluitingsfilters, regels die de agent vóór elke verzending laat vallen.

### Bewaartermijnen

De weergavetermijn hangt af van het abonnement; gegevens worden daarna gewist wanneer de reguliere opschoning van de database draait, vermeld in de laatste kolom.

| Gegevens | Découverte | Pro en Entreprise | Uiterlijk gewist |
|---|---|---|---|
| Logboeken en traces | 3 dagen | 15 dagen; 30 of 90 dagen met de optie verlengde bewaartermijn | 16 dagen na ontvangst; met de optie 31 of 91 dagen |
| Metrieken in volledige resolutie | 1 dag | 15 dagen | 16 dagen |
| Metrieken per 5 minuten | 30 dagen | 92 dagen | 93 dagen |
| Metrieken per uur | niet getoond | 15 maanden | 16 maanden |
| Databasequeries (DBM) | 15 dagen | 15 dagen | 16 dagen |
| RUM-gebeurtenissen van bewaakte sites | 30 dagen | 30 dagen | 31 dagen |
| Gebruikerssessies van bewaakte sites en applicaties | 30 dagen na het laatste bezoek | 30 dagen na het laatste bezoek | 31 dagen na het laatste bezoek |
| Processen, netwerkverbindingen, containers | 3 dagen | 3 dagen | 4 dagen |
| Controleresultaten | 30 dagen | 30 dagen | 31 dagen |
| Resultaten van synthetische tests | 92 dagen | 92 dagen | 93 dagen |
| Gebeurtenissen en statuswijzigingen van alarmen | 13 maanden | 13 maanden | 14 maanden |
| Hardware- en software-inventaris | laatste rapport van elke host | laatste rapport van elke host | wanneer de host of de omgeving wordt verwijderd |

De instellingen van een omgeving (monitoren, dashboards, kanalen, incidenten) worden bewaard zolang de omgeving bestaat. Op verzoek van de eigenaar worden de omgeving en haar gegevens gewist zonder deze termijnen af te wachten, behoudens facturatiegegevens.

Als je je S33D-account verwijdert, wist HYPHA onder normale omstandigheden binnen 25 uur je account en elke omgeving waarvan je het enige lid was, met de bijbehorende gegevens. Een gedeelde omgeving blijft van de andere leden: als je de enige eigenaar was, wordt de langstzittende beheerder eigenaar; de API-sleutels die je hebt aangemaakt worden verwijderd en je adres wordt in de incidenten en het auditlogboek vervangen door een neutrale vermelding. De meldingskanalen blijven zoals de omgeving ze heeft ingesteld. Factureringsstukken worden 10 jaar bewaard, zonder bedrijfsnaam, factuur-e-mailadres of btw-nummer.

## 4. Ontvangers en verwerkers

Gegevens zijn alleen toegankelijk voor het personeel van S33D dat ze nodig heeft voor de Dienst, en voor de leden van een omgeving volgens hun rol. S33D maakt gebruik van de volgende verwerkers:

| Verwerker | Rol | Gegevens | Locatie |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | betaling en facturering van betaalde abonnementen | factuuridentiteit, e-mailadres, land, btw-nummer, betaalmethode (ingevoerd bij Stripe), bedragen | Ierland; mogelijke doorgiften naar de Verenigde Staten, gedekt door de modelcontractbepalingen van de Europese Commissie |
| OVH SAS | hosting van de twee mailrelayservers van S33D | e-mails met meldingen en rapporten (adres van de ontvanger, inhoud van het alarm) | Frankrijk |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) en de maker van de browser (Google, Mozilla, Apple, Microsoft) | aflevering van meldingen op iPhone, iPad, Android-telefoon of browser | apparaattoken en een end-to-end versleutelde melding die zij niet kunnen lezen; op iPhone en iPad verschijnt een algemene tekst (‘Nieuwe melding. Open HYPHA om hem te lezen.’) als het apparaat de melding niet kan ontsleutelen | Verenigde Staten; doorgiften gedekt door de modelcontractbepalingen van de Europese Commissie |

Geen enkele andere verwerker ontvangt gegevens van de Dienst: geen tool voor publieksmeting, geen advertentienetwerk, geen AI-aanbieder. SMS-meldingen, die als binnenkort beschikbaar zijn aangekondigd, leiden tot een bijwerking van deze lijst voordat ze open gaan.

De meldingskanalen die de klant configureert (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooks) en zijn ticketsystemen (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) ontvangen alarmen en, als de klant dat wil, zijn gemelde incidenten en onderhoudsvensters, op instructie van de klant; het zijn de eigen aanbieders van de klant. HYPHA leest in die ticketsystemen ook de status en de toegewezen persoon terug van de tickets die het heeft geopend. Evenzo lezen cloudconnectoren de accounts die de klant aanwijst, vanuit zijn eigen agents.

S33D kan gegevens verstrekken aan autoriteiten die daarom verzoeken binnen een wettelijk kader.

## 5. Hosting en doorgiften

De Dienst en haar gegevens worden gehost op de eigen infrastructuur van S33D, in Frankrijk. De enige mogelijke doorgiften buiten de Europese Unie zijn die van Stripe, hierboven beschreven, en die welke de klant in gang zet door een meldingskanaal buiten de Unie te kiezen.

## 6. Beveiliging

S33D versleutelt de uitwisselingen (HTTPS), bewaart alleen de vingerafdruk van API-sleutels, legt elke wijziging vast in het auditlogboek, scheidt gegevens per omgeving en past de maatregelen toe die op de pagina [Beveiliging](/nl/docs/security/) zijn beschreven. Geen enkele maatregel neemt elk risico weg: S33D stelt de klant onverwijld in kennis van elke inbreuk op persoonsgegevens die hem betreft.

## 7. Cookies en opslag in de browser

| Naam | Type | Doel | Duur |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` op een zelf gehoste server zonder HTTPS) | cookie, noodzakelijk | aanmelden bij de interface | 7 dagen |
| `__Host-hypha_oidc` (`hypha_oidc` zonder HTTPS) | cookie, noodzakelijk | het aanmelden met het S33D-account beschermen | 10 minuten |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokale opslag | gekozen taal, thema, menu en verversing | tot je ze wist |
| `hypha_rum_sid` | sessieopslag | meting van de prestaties van de interface | 30 minuten inactiviteit, en het sluiten van het tabblad |
| `hypha_sid` | cookie, publieksmeting (na je toestemming) | de pagina’s van de interface die je bekijkt koppelen aan de verzoeken die de server ontvangt | 30 minuten inactiviteit |

Geen reclame- of socialenetwerkcookie. De betaalpagina van Stripe plaatst eigen cookies, die onder het beleid van Stripe vallen.

Het RUM-script dat de klant op zijn eigen sites plaatst, plaatst een cookie `hypha_sid`: een willekeurig gekozen sessie-identificatiecode, gewist na 30 minuten inactiviteit, die de toegangslogboeken van de server van de klant terugvinden (de optie `data-cookie="false"` schakelt hem uit). Het registreert de bekeken pagina’s, klikken (naam van het element, nooit een ingevoerde waarde) en netwerkaanroepen (adres zonder parameters, status, duur), en verwijdert standaard adresparameters. De SDK’s voor Android en iOS registreren dezelfde gegevens in de applicaties van de klant. Sessies die uit toegangslogboeken worden gereconstrueerd, bewaren nooit de waarde van een cookie: alleen een vingerafdruk die wordt berekend met een geheim dat eigen is aan de omgeving. De klant informeert zijn bezoekers over deze meting en vraagt hun toestemming waar de wet dat vereist. Als de klant de toegangslogboeken van zijn servers verstuurt, telt de pagina met bezoekcijfers ook de bezoeken aan zijn sites en hun herkomst: een vingerafdruk van het adres en de browser, berekend met hetzelfde geheim, dient daarvoor ten hoogste vier dagen, daarna blijven alleen dagcijfers over. Zo telt S33D ook de bezoeken aan hypha.s33d.fr.

## 8. Je rechten

Je hebt recht op inzage, rectificatie, wissing, beperking, overdraagbaarheid en bezwaar, en het recht om aanwijzingen te geven over het lot van je gegevens na je overlijden. Schrijf naar [contact@s33d.fr](mailto:contact@s33d.fr); we antwoorden binnen een maand. Een identiteitsbewijs kan worden gevraagd als er twijfel bestaat over je identiteit.

Neem voor monitoringgegevens eerst contact op met de klant die HYPHA gebruikt: hij is de verwerkingsverantwoordelijke. S33D stuurt elk verzoek dat het ontvangt door naar de klant.

Je kunt een klacht indienen bij de CNIL, de Franse gegevensbeschermingsautoriteit (3 place de Fontenoy, TSA 80715, 75334 Parijs Cedex 07, [cnil.fr](https://www.cnil.fr)), of bij de autoriteit van je eigen land.

### Je account verwijderen

Je HYPHA-account is je S33D-account. Zo verwijder je het, in een browser of in de HYPHA-app (Instellingen, ‘Mijn account verwijderen’):

1. open [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) en meld je aan;
2. bevestig de verwijdering.

Binnen 25 uur wist HYPHA je account, je browser- en appsessies, je apparaten die voor meldingen zijn geregistreerd, je API-sleutels en elke omgeving waarvan je het enige lid was, met de gegevens ervan. Wat blijft: de factuurstukken, 10 jaar, zonder bedrijfsnaam, factuur-e-mail of btw-nummer, en de regels van het auditlogboek, hoogstens 13 maanden, zonder je naam, IP-adres of browser. Wil je een deel van je gegevens wissen zonder het account te verwijderen, schrijf dan naar [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Wijzigingen

Dit beleid kan wijzigen, met name bij nieuwe functies. De datum van de versie staat bovenaan de pagina; belangrijke wijzigingen worden per e-mail aan de eigenaren van omgevingen aangekondigd.
