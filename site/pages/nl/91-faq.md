---
id: faq
kind: page
path: /nl/faq/
title: Veelgestelde vragen over HYPHA
updated: 2026-11-19
description: "Antwoorden op veelgestelde vragen over HYPHA: prijs, abonnementen, hosting van gegevens, agent, beveiliging, AI, zelf hosten, opzegging."
lead: Korte antwoorden op de vragen die ons het vaakst worden gesteld. De documentatie bevat de details.
---
## Het product

### Wat is HYPHA?

HYPHA is het monitoringplatform van S33D: servermetrieken, logboeken, traces, netwerk, clouds, alarmen en statuspagina’s op één plek. Het vertelt je de waarschijnlijke oorzaak van een storing met het bewijs erbij, in jouw taal, en stelt daarna het herstel voor, dat je met één klik goedkeurt.

### Wat kan het bewaken?

Linux- en Windows-servers, Docker-containers, Kubernetes-clusters, databases (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), web- en mailservers, switches, NAS, printers en UPS via SNMP, accounts bij AWS, Azure, Google Cloud, OVHcloud en Scaleway, hypervisors van vSphere, Proxmox, Hyper-V en KVM, sites en API’s via synthetische tests, en je applicaties via OpenTelemetry.

### Vervangt HYPHA onze huidige tools?

HYPHA dekt infrastructuurmonitoring, logboeken, traces, synthetische tests, alarmen, incidenten en statuspagina’s. De namen van de metrieken volgen de conventies van Datadog, en HYPHA ontvangt OpenTelemetry en StatsD: je dashboards en geïnstrumenteerde applicaties vinden snel hun weg.

### In welke talen?

De interface, de documentatie en de uitleg bij storingen bestaan in 22 talen.

## Prijzen en abonnementen

### Is HYPHA gratis?

Ja, op twee manieren: het abonnement **Libre** (de software op je server, zonder limieten) en het abonnement **Découverte** (gehost door S33D, 5 hosts, geen creditcard). Het abonnement **Pro** kost € 2 excl. btw per host per maand, of € 1,50 bij een jaarabonnement. Zie [prijzen](/nl/pricing/).

### Hoe worden hosts geteld?

Op werkelijk gebruik, per uur, over de maand, niet op de piek. Een server die tien van de dertig dagen draait, telt als een derde hostmaand. Een SNMP-apparaat of een cloudresource die door een connector wordt gelezen, kost bij Pro € 0,50 excl. btw per maand.

### Wat gebeurt er als ik een limiet van Découverte bereik?

Wat erboven uitkomt, wordt geweigerd en de interface laat het je weten: een zesde host wordt niet opgeslagen, logboeken boven 500 MB worden tot middernacht UTC geweigerd, uitleggen komen terug op de 1e van de maand. Er wordt nooit iets gefactureerd zonder over te stappen op een betaald abonnement.

### Is er een verbintenis?

Niet bij het maandabonnement: je stopt wanneer je wilt, het abonnement loopt door tot het einde van de lopende maand. Het jaarabonnement legt een aantal hosts voor een jaar vast, vooraf betaald, in ruil voor 25% korting.

### Zijn prijzen met of zonder btw?

Zonder. Franse btw van 20% komt erbij; voor een bedrijf in een ander land van de Europese Unie met een geldig btw-nummer geldt btw verlegd.

### Zijn er kortingen?

Ja: −50% op Pro voor non-profitorganisaties, onderwijs en onderzoek, met bewijsstuk. Lokale overheden betalen de Pro-prijs en kunnen betalen via een Frans administratief mandaat (mandat administratif).

### Hoe betaal ik?

Per kaart, op de beveiligde pagina van Stripe. S33D ziet nooit je bankgegevens. Het abonnement Entreprise accepteert inkooporders en Franse administratieve mandaten (mandat administratif).

## Gegevens en beveiliging

### Waar worden mijn gegevens gehost?

Op de eigen infrastructuur van S33D, in Frankrijk. AI-uitleg wordt geschreven op de servers van S33D: er gaat niets naar een AI-aanbieder. Bij zelf hosten verlaat niets je server.

### Hoe lang worden mijn gegevens bewaard?

Dat hangt af van het abonnement: bij Découverte logboeken en traces 3 dagen, metrieken 30 dagen; bij Pro logboeken en traces 15 dagen (30 of 90 dagen als optie), metrieken tot 15 maanden in resolutie van één uur. Zie het [privacybeleid](/nl/privacy/).

### Is de agent veilig?

Hij opent geen poort: hij stuurt zijn gegevens via HTTPS en vraagt zelf bij de server om instructies. Zijn updates zijn ondertekend en worden gecontroleerd. Connectoren gebruiken accounts met alleen-leestoegang. Herstelacties staan standaard uit en laten, als ze aan staan, alleen benoemde acties door die jij toestaat. Zie [Beveiliging](/nl/docs/security/).

### Kunnen we voorkomen dat gevoelige gegevens worden verstuurd?

Ja. De maskeerregel `secrets` verwijdert standaard tokens, wachtwoorden en sleutels uit logboeken, voordat ze worden weggeschreven. Andere regels (kaarten, IBAN’s, e-mailadressen, telefoonnummers, IP-adressen, burgerservicenummers) zet je met één klik aan. Uitsluitingsfilters laten hele regels vallen, en de agent kan worden verteld sommige regels nooit te versturen.

### Moeten we beheerderstoegang tot onze clouds geven?

Nee. Elke connector vraagt de kleinste leesmachtiging: de rol Reader bij Azure, `compute.viewer` bij Google, enkele `Describe`-acties bij AWS, `GET`-verzoeken bij OVHcloud.

## AI en herstel

### Hoe werkt de uitleg bij een storing?

Bij een alarm, een host, een logregel of een trace verzamelt HYPHA logboeken, metrieken, controles, gebeurtenissen en processen, waarna het model van S33D beschrijft wat er gebeurt, de waarschijnlijke oorzaak met het bewijs, de oplossing en hoe je het voorkomt. Reken op 10 tot 90 seconden.

### Handelt de AI zelf op mijn servers?

Nee. Ze stelt een benoemde actie voor (bijvoorbeeld een service herstarten). Een mens keurt die met één klik goed, en de agent voert ze alleen uit als de configuratie van de host dat toestaat.

## Installatie

### Hoe installeer ik de agent?

Met één opdracht op Linux of Windows, te vinden in **Instellingen › Agent installeren**. Er zijn ook `.deb`- en `.rpm`-pakketten en een Docker-image. Zie [Aan de slag](/nl/docs/getting-started/).

### Vertraagt de agent mijn servers?

Hij mikt op minder dan één procent van een core en minder dan 60 MB geheugen, draait met lage prioriteit, en systemd begrenst hem als hij op hol slaat.

### Kunnen we HYPHA zelf hosten?

Ja, met Docker Compose: dat is het abonnement Libre, gratis en zonder limieten. Zie [Zelf hosten](/nl/docs/self-hosting/).

## Account

### Hoe stop ik?

Ga terug naar Découverte via **Instellingen › Abonnement en facturering**: het abonnement eindigt aan het einde van de periode. Om je account en je gegevens te verwijderen, schrijf je naar [contact@s33d.fr](mailto:contact@s33d.fr).

### Met wie neem ik contact op?

S33D, via [contact@s33d.fr](mailto:contact@s33d.fr).
