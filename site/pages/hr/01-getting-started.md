---
id: getting-started
path: /hr/docs/getting-started/
title: Početak rada s HYPHA
nav: Početak rada
section: Početak rada
order: 2
updated: 2026-11-19
description: Otvorite HYPHA račun, instalirajte prvog agenta i primite prvi alarm za deset minuta.
lead: Jedan račun, jedan agent i prvi podaci stižu unutar minute. Računajte s deset minuta.
---
## 1. Otvorite račun

1. Otvorite [hypha.s33d.fr](https://hypha.s33d.fr) i odaberite **Prijava**.
2. Prijavite se svojim S33D računom ili ga otvorite: e-adresom ili Google, Microsoft, Apple, Facebook ili GitHub računom.
3. Pri prvoj prijavi HYPHA stvara vaš **prostor** u paketu Découverte, besplatno i bez kreditne kartice.

Novi prostor dolazi s:

- kanalom obavijesti e-poštom na adresu vašeg računa;
- šest monitora povezanih s tim kanalom: host ne javlja podatke, disk gotovo pun, memorija zasićena, systemd jedinica neuspješna, Windows servis zaustavljen, certifikat uskoro istječe (njihovi su nazivi za sada na francuskom; preimenujte ih po želji).

Upozoreni ste na čest ispad bez ikakvog podešavanja.

> Moraju li vaši podaci ostati u vašim prostorijama? Instalirajte isti softver na svoj poslužitelj: pogledajte [Vlastiti hosting](/hr/docs/self-hosting/).

## 2. Instalirajte agenta

Otvorite **Postavke › Instalirajte agenta**. Stranica daje naredbu za vaš sustav i može umjesto vas stvoriti ključ za unos (gumb **Stvori ključ i umetni ga**).

Na Linuxu:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Na Windowsu, u PowerShellu pokrenutom kao administrator:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Pojedinosti po sustavu: [Linux](/hr/docs/agent-linux/), [Windows](/hr/docs/agent-windows/), [macOS](/hr/docs/agent-macos/), [Docker](/hr/docs/agent-docker/), [Kubernetes](/hr/docs/kubernetes/).

## 3. Pogledajte svoje podatke

Unutar minute host se pojavljuje u odjeljku **Infrastruktura**. Pregled prikazuje njegove metrike; stranica hosta prikazuje njegove procese, dnevnike, provjere i popis.

Dok nijedan agent nije povezan, pregled prikazuje tri koraka koji vas vode.

## 4. Primite alarm

Šest zadanih monitora već nadzire host. Za više:

- **Monitori › Novi monitor › Iz predloška** nudi više od 90 predložaka: CPU, memorija, disk pun unutar 48 sati, certifikati, baze podataka, oblaci, Kubernetes;
- **Postavke › Kanali obavijesti** dodaje Slack, Teams, Telegram, Discord, PagerDuty, webhook i druge kanale;
- gumb **Pošalji test** uz svaki kanal provjerava stiže li poruka na odredište.

## 5. Pozovite svoj tim

**Postavke › Članovi** poziva osobu e-adresom, s ulogom: čitatelj, član, administrator ili vlasnik. Poziv postaje aktivan pri njezinoj prvoj prijavi. Pogledajte [Računi i uloge](/hr/docs/accounts-and-roles/).

## Sljedeći koraci

- Povežite softver hosta: [Integracije](/hr/docs/integrations/) i [Baze podataka](/hr/docs/databases/).
- Nadzirite mrežne uređaje: [SNMP](/hr/docs/snmp/).
- Čitajte AWS, Azure, Google Cloud, OVHcloud ili Scaleway račun: [Oblaci](/hr/docs/cloud/).
- Razumite ispad i popravite ga: [Objašnjenje i popravak](/hr/docs/explain-and-repair/).
