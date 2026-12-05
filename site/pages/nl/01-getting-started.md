---
id: getting-started
path: /nl/docs/getting-started/
title: Aan de slag met HYPHA
nav: Aan de slag
section: Aan de slag
order: 2
updated: 2026-11-19
description: Maak een HYPHA-account, installeer de eerste agent en ontvang het eerste alarm, in tien minuten.
lead: Eén account, één agent en je eerste gegevens komen binnen een minuut binnen. Reken op tien minuten.
---
## 1. Een account maken

1. Open [hypha.s33d.fr](https://hypha.s33d.fr) en kies **Aanmelden**.
2. Meld je aan met je S33D-account of maak er een: e-mailadres, of een Google-, Microsoft-, Apple-, Facebook- of GitHub-account.
3. Bij de eerste aanmelding maakt HYPHA je **omgeving** aan met het abonnement Découverte, gratis en zonder creditcard.

Een nieuwe omgeving wordt geleverd met:

- een meldingskanaal per e-mail naar het adres van je account;
- zes monitoren die aan dat kanaal zijn gekoppeld: host meldt zich niet, schijf bijna vol, geheugen verzadigd, systemd-unit mislukt, Windows-service gestopt, certificaat bijna verlopen (hun namen zijn voorlopig in het Frans; hernoem ze naar wens).

Je wordt gewaarschuwd voor een veelvoorkomende storing zonder iets in te stellen.

> Moeten je gegevens in je eigen gebouwen blijven? Installeer dezelfde software op je server: zie [Zelf hosten](/nl/docs/self-hosting/).

## 2. De agent installeren

Open **Instellingen › Agent installeren**. De pagina geeft de opdracht voor je systeem en kan de ingestiesleutel voor je maken (knop **Een sleutel maken en invoegen**).

Op Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Op Windows, in PowerShell als beheerder:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Details per systeem: [Linux](/nl/docs/agent-linux/), [Windows](/nl/docs/agent-windows/), [macOS](/nl/docs/agent-macos/), [Docker](/nl/docs/agent-docker/), [Kubernetes](/nl/docs/kubernetes/).

## 3. Je gegevens bekijken

Binnen een minuut verschijnt de host onder **Infrastructuur**. Het overzicht toont zijn metrieken; de hostpagina toont zijn processen, logboeken, controles en inventaris.

Zolang er geen agent is verbonden, toont het overzicht drie stappen om je te begeleiden.

## 4. Een alarm ontvangen

De zes standaardmonitoren bewaken de host al. Om verder te gaan:

- **Monitoren › Nieuwe monitor › Vanuit een sjabloon** biedt meer dan 90 sjablonen: CPU, geheugen, schijf vol binnen 48 uur, certificaten, databases, clouds, Kubernetes;
- **Instellingen › Meldingskanalen** voegt Slack, Teams, Telegram, Discord, PagerDuty, een webhook en andere kanalen toe;
- met de knop **Een test verzenden** van elk kanaal controleer je of het zijn bestemming bereikt.

## 5. Je team uitnodigen

Met **Instellingen › Leden** nodig je iemand uit via een e-mailadres, met een rol: lezer, lid, beheerder of eigenaar. De uitnodiging wordt actief bij de eerste aanmelding. Zie [Accounts en rollen](/nl/docs/accounts-and-roles/).

## Volgende stappen

- Koppel de software van de host: [Integraties](/nl/docs/integrations/) en [Databases](/nl/docs/databases/).
- Monitor netwerkapparaten: [SNMP](/nl/docs/snmp/).
- Lees een AWS-, Azure-, Google Cloud-, OVHcloud- of Scaleway-account uit: [Clouds](/nl/docs/cloud/).
- Begrijp een storing en herstel die: [Uitleggen en herstellen](/nl/docs/explain-and-repair/).
