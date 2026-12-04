---
id: terms
kind: page
path: /nl/terms/
title: Verkoopvoorwaarden van HYPHA
updated: 2026-11-19
description: "Algemene verkoopvoorwaarden van de door S33D gehoste dienst HYPHA: abonnementen Découverte, Pro en Entreprise, prijzen, verbruiksgebonden facturering, betaling, opzegging, gegevens, aansprakelijkheid."
lead: Deze voorwaarden regelen het gebruik van de dienst HYPHA die door S33D wordt gehost op hypha.s33d.fr. Versie van 19 november 2026. Deze Nederlandse vertaling wordt ter informatie verstrekt; de Franse versie prevaleert.
---

> Deze vertaling dient ter informatie. Alleen de Franse versie is rechtsgeldig.

## 1. Doel

Deze algemene verkoopvoorwaarden (de “Voorwaarden”) regelen de levering van de monitoringdienst **HYPHA**, die door S33D wordt gehost en beschikbaar is op hypha.s33d.fr (de “Dienst”), in de abonnementen **Découverte**, **Pro** en **Entreprise**. Het aanmaken van een omgeving of het afnemen van een abonnement houdt aanvaarding van de geldende Voorwaarden in.

Het abonnement **Libre** (de software die de klant op zijn eigen servers installeert) is geen dienst van S33D: het wordt beheerst door de softwarelicenties, AGPL v3 voor de server en de interface, Apache 2.0 voor de agent, en niet door deze Voorwaarden.

## 2. Aanbieder

De Dienst wordt geleverd door **S33D**, een Franse SARL met een maatschappelijk kapitaal van € 1.000, ingeschreven in het handels- en vennootschapsregister van Douai onder nummer 131 908 329, btw-nummer in de EU FR16131908329, met maatschappelijke zetel te 6 Résidence Beauséjour, 59310 Faumont, Frankrijk. Contact: [contact@s33d.fr](mailto:contact@s33d.fr). Zie de [juridische kennisgeving](/nl/legal-notice/).

## 3. Klanten

De Dienst richt zich op bedrijven, non-profitorganisaties, onderwijs- en onderzoeksinstellingen, lokale overheden en particulieren. De bepalingen die specifiek voor consumenten gelden (artikelen 10 en 16) zijn alleen van toepassing op een klant die buiten enige beroepsactiviteit handelt.

## 4. Account en omgeving

De toegang verloopt via een S33D-account. De eerste aanmelding maakt een **omgeving** aan in het abonnement Découverte, waarvan de gebruiker de **eigenaar** is. Alleen de eigenaar kiest het abonnement en beheert de facturering; de eigenaar staat in voor de leden die hij uitnodigt. De klant houdt zijn inloggegevens en sleutels vertrouwelijk en trekt elke gecompromitteerde sleutel in.

## 5. Beschrijving van de Dienst

De Dienst verzamelt, bewaart en toont de monitoringgegevens die de klant verstuurt via zijn agents, connectoren en applicaties: metrieken, logboeken, traces, controles, gebeurtenissen, inventaris. Hij evalueert monitoren, verstuurt meldingen, schrijft uitleg en post-mortems met het model voor kunstmatige intelligentie van S33D, en voert, na goedkeuring door de klant, acties op afstand uit die de configuratie van zijn agents toestaat. De inhoud van elk abonnement wordt beschreven op de pagina [Prijzen](/nl/pricing/) die op de datum van afname geldt.

Functies die op de pagina Prijzen als “in voorbereiding” of “binnenkort” zijn aangekondigd (SAML-SSO, SMS-meldingen) zijn pas verschuldigd zodra ze beschikbaar worden gesteld.

## 6. Prijzen

Prijzen worden vermeld in euro **exclusief btw**. Franse btw tegen het toepasselijke tarief (20%) komt erbij. Een zakelijke klant die in een andere lidstaat van de Europese Unie is gevestigd en van wie het btw-nummer is gevalideerd, ontvangt een factuur zonder btw volgens het mechanisme van verlegging.

- **Découverte**: gratis, zonder betaalmethode. Het is beperkt (aantal hosts en apparaten, dagelijks volume aan logboeken en traces, synthetische tests, AI-uitleggen, statuspagina’s, bewaartermijnen) zoals vermeld op de pagina Prijzen. Wat een limiet overschrijdt, wordt geweigerd en gemeld, nooit gefactureerd.
- **Pro**: € 2 excl. btw per host per maand, zonder verbintenis of minimum; € 1,50 excl. btw per host per maand bij een jaarabonnement (€ 18 excl. btw per vastgelegde host per jaar). Netwerkapparaten en cloudresources, het volume aan logboeken en traces boven het inbegrepen volume, verlengde bewaartermijn, synthetische uitvoeringen boven de inbegrepen tests en sms worden gefactureerd zoals vermeld op de pagina Prijzen.
- **Entreprise**: de Pro-prijs, plus een bijdrage van € 250 excl. btw per maand.
- **Kortingen**: non-profitorganisaties, onderwijs- en onderzoeksinstellingen: −50% op Pro-hosts, met bewijsstuk, toegepast door S33D. Lokale overheden: Pro-prijs.

## 7. Berekening van het verbruik

- Een host, apparaat of cloudresource wordt geteld voor elk uur waarin het gegevens verstuurt, over de factureringsperiode, niet op de piek.
- Het volume aan logboeken en traces is het volume dat de Dienst heeft ontvangen en opgeslagen, in decimale gigabytes. Inbegrepen volumes (10 GB logboeken en 5 GB traces per host per maand) worden gebundeld over de omgeving.
- Het verbruik van de periode is op elk moment zichtbaar in **Instellingen › Abonnement en facturering**, met een raming van de factuur. De registraties van de Dienst zijn doorslaggevend.

## 8. Bestelling en betaling

Het afnemen van een abonnement gebeurt in **Instellingen › Abonnement en facturering**. De betaling wordt verwerkt door **Stripe**, per kaart of met de middelen die Stripe op de betaalpagina aanbiedt; S33D heeft nooit toegang tot de bankgegevens van de klant. Het abonnement Entreprise kan worden betaald per inkooporder of via een Frans administratief mandaat (mandat administratif).

- **Maandelijks**: de periode loopt van de 1e tot de laatste dag van de maand (UTC). Het verbruik van de periode wordt aan het einde ervan gefactureerd en afgeschreven van de geregistreerde betaalmethode.
- **Jaarlijks**: het vastgelegde aantal hosts wordt vooraf betaald voor twaalf maanden. Hosts boven de verbintenis worden elke maand tegen de maandprijs gefactureerd.
- Facturen worden door S33D uitgegeven en zijn beschikbaar in het betaalportaal (**Betaling en facturen**).

Mislukt een betaling, dan biedt Stripe haar opnieuw aan. Mislukken alle pogingen, dan keert de omgeving terug naar de limieten van Découverte tot de betaling; verschuldigde bedragen blijven opeisbaar. Elke te late betaling door een zakelijke klant geeft aanleiding tot boetes ter hoogte van driemaal de Franse wettelijke rente en de forfaitaire invorderingsvergoeding van € 40 (artikel L.441-10 van de Franse Code de commerce).

## 9. Duur, wijziging van abonnement en opzegging

- Het maandabonnement is **zonder verbintenis** en wordt elke maand verlengd.
- Het jaarabonnement legt het gekozen aantal hosts voor twaalf maanden vast.
- De overstap van Pro naar Entreprise gaat onmiddellijk in, waarbij de bijdrage naar rato voor de lopende maand wordt gefactureerd; de terugkeer van Entreprise naar Pro geeft een tegoed naar rato.
- De klant zegt op elk moment op met **Terug naar Découverte**. Het abonnement eindigt aan het einde van de lopende periode of aan het einde van de jaarlijkse verbintenis. Het verbruik van de periode blijft verschuldigd; een vooraf betaalde periode wordt niet terugbetaald, behoudens artikel 10.
- Na opzegging gaat de omgeving verder op Découverte, met haar limieten en bewaartermijnen.

## 10. Herroepingsrecht van de consument

Een consument heeft veertien dagen na het afnemen van een betaald abonnement om zonder opgave van redenen te herroepen, door te schrijven naar [contact@s33d.fr](mailto:contact@s33d.fr) (artikelen L.221-18 e.v. van de Franse Code de la consommation). Aangezien de Dienst op verzoek van de klant bij het afnemen van het abonnement begint, betaalt de klant bij herroeping het bedrag dat overeenkomt met de Dienst die is geleverd tot het moment waarop zijn beslissing is meegedeeld (artikel L.221-25). Vooraf betaalde bedragen boven dat bedrag worden binnen veertien dagen terugbetaald.

## 11. Verplichtingen van S33D

S33D zet redelijke middelen in om de beschikbaarheid, beveiliging en vertrouwelijkheid van de Dienst te waarborgen, die het host op zijn eigen infrastructuur in Frankrijk. De Dienst kan voor onderhoud worden onderbroken, waar mogelijk buiten kantooruren. Tenzij anders overeengekomen in het abonnement Entreprise (ondersteuning in het Frans met gegarandeerde reactietijden, onder de met de klant overeengekomen voorwaarden), heeft S33D een inspanningsverplichting.

Uitleg, post-mortems en acties die door kunstmatige intelligentie worden voorgesteld, zijn hulpmiddelen bij beslissingen: ze kunnen onvolledig of onjuist zijn en moeten worden gecontroleerd. Er wordt geen enkele actie uitgevoerd zonder goedkeuring van een gebruiker en de toestemming van de configuratie van de betrokken agent.

## 12. Verplichtingen van de klant

De klant:

- installeert agents en koppelt connectoren alleen op systemen en accounts die hij mag monitoren;
- kiest de gegevens die hij verstuurt en beschikt over de rechten die nodig zijn om ze te verwerken; hij gebruikt de filter- en maskeertools om buiten te houden wat hij niet aan de Dienst wil toevertrouwen;
- gebruikt de Dienst niet om systemen van derden te sonderen of aan te vallen, noch voor enig onrechtmatig gebruik;
- maakt redelijk gebruik van functies die als onbeperkt zijn aangekondigd; een duidelijk abnormaal gebruik (bijvoorbeeld geautomatiseerd voor doeleinden die niets met monitoring te maken hebben) kan worden beperkt nadat de klant is geïnformeerd;
- houdt zijn factuurgegevens juist.

S33D kan een omgeving schorsen waarvan het gebruik de Dienst of derden in gevaar brengt, nadat de eigenaar is geïnformeerd, behalve in noodgevallen.

## 13. Gegevens van de klant

De klant blijft eigenaar van zijn gegevens. S33D gebruikt ze alleen om de Dienst te leveren en verkoopt ze niet en gebruikt ze niet voor andere doeleinden. Voor de persoonsgegevens die in monitoringgegevens zijn opgenomen, treedt S33D op als **verwerker** voor de klant, in de zin van artikel 28 van de AVG:

- het verwerkt deze gegevens alleen op instructie van de klant, tot uitdrukking gebracht door zijn configuratie en gebruik van de Dienst;
- de personen die er toegang toe hebben, zijn gebonden aan vertrouwelijkheid;
- het past de beveiligingsmaatregelen toe die in de [documentatie](/nl/docs/security/) zijn beschreven;
- het schakelt een andere verwerker alleen in onder de voorwaarden van het [privacybeleid](/nl/privacy/), dat hen opsomt;
- het helpt de klant verzoeken van betrokkenen te beantwoorden en aan zijn beveiligingsverplichtingen te voldoen;
- het stelt de klant onverwijld in kennis van elke inbreuk op persoonsgegevens die hem betreft nadat het daarvan kennis heeft gekregen;
- aan het einde van de Dienst worden gegevens gewist wanneer de bewaartermijnen verstrijken; de klant kan eerdere wissing verzoeken;
- het stelt de informatie beschikbaar die nodig is om de naleving van deze verplichtingen aan te tonen.

Het abonnement Entreprise omvat een ondertekende verwerkersovereenkomst (DPA) waarin deze verbintenissen worden uitgewerkt. De verwerking van persoonsgegevens door S33D als verwerkingsverantwoordelijke wordt beschreven in het [privacybeleid](/nl/privacy/).

## 14. Aansprakelijkheid

S33D is niet aansprakelijk voor indirecte schade (verlies van omzet, klanten of gegevens waarvan elders geen back-up bestaat), noch voor de gevolgen van een niet afgegeven alarm of van een door de klant goedgekeurde actie. Jegens een zakelijke klant is de totale aansprakelijkheid van S33D uit hoofde van de Dienst beperkt tot de bedragen die de klant voor de Dienst heeft betaald gedurende de twaalf maanden voorafgaand aan de schadeveroorzakende gebeurtenis. Deze beperkingen gelden niet bij grove schuld of opzet, bij lichamelijk letsel, noch jegens een consument voor zover de wet dat niet toelaat.

## 15. Intellectuele eigendom

De software HYPHA wordt verspreid onder de licenties AGPL v3 (server en interface) en Apache 2.0 (agent). De merken HYPHA en S33D, de teksten en de beelden van de site blijven eigendom van S33D.

## 16. Klachten en bemiddeling

Elke klacht moet eerst worden gericht aan [contact@s33d.fr](mailto:contact@s33d.fr). Overeenkomstig artikel L.612-1 van de Franse Code de la consommation kan een consument de zaak daarna kosteloos voorleggen aan de consumentenbemiddelaar die door S33D is aangewezen, van wie de gegevens staan in de verkoopvoorwaarden van [www.s33d.fr](https://www.s33d.fr/cgv), binnen een jaar na zijn schriftelijke klacht.

## 17. Wijziging van de Voorwaarden en prijzen

S33D kan de Voorwaarden en prijzen wijzigen. Elke ongunstige wijziging wordt minstens dertig dagen voordat ze ingaat per e-mail aan de eigenaar van de omgeving aangekondigd; de klant kan vóór die datum opzeggen zonder andere kosten dan het reeds gemaakte verbruik. Lopende jaarlijkse verbintenissen behouden hun prijs tot ze eindigen.

## 18. Overmacht

Geen van beide partijen is aansprakelijk voor een tekortkoming die wordt veroorzaakt door overmacht in de zin van artikel 1218 van de Franse Code civil.

## 19. Toepasselijk recht en bevoegde rechter

De Voorwaarden worden beheerst door Frans recht. Bij gebreke van een minnelijke schikking, en in voorkomend geval na voorlegging aan de bemiddelaar, valt elk geschil met een zakelijke klant onder de exclusieve bevoegdheid van de **handelsrechtbank van Douai** (Tribunal de commerce de Douai). Een consument kan de zaak voorleggen aan de rechtbank van zijn woonplaats of aan de bij wet bepaalde rechtbank.
