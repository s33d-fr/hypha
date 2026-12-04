---
id: fleet
path: /nb/docs/fleet/
title: Agentserverpark og signerte oppdateringer
nav: Serverpark og oppdateringer
section: Installer agenten
order: 15
updated: 2026-11-19
description: Følg versjonen og tilstanden til hver agent, og oppdater en hel serverpark fra grensesnittet, med signerte og verifiserte binærfiler.
lead: Velg en målversjon i grensesnittet, så oppdaterer hver agent seg selv etter å ha kontrollert binærfilens signatur.
---
## Agenter-siden

**Innstillinger › Agenter** viser alle agenter: vert, versjon (farget når den ligger etter), system, siste kontakt, tilstanden til hver innsamler og integrasjon, funksjoner (handlinger, private syntetiske tester, automatisk oppdatering, SNMP-enheter) og siste feil.

## Kontrollkanalen

Agenten spør serveren hvert 30. sekund (`control.interval`). Den leser målversjonen sin, godkjente handlinger og de syntetiske testene som er tildelt den. Serveren kobler seg aldri til agenten: ingen port åpnes på maskinene dine.

## Oppdater en serverpark

1. Sett `auto_update: true` i konfigurasjonen til de aktuelle agentene.
2. Velg i **Innstillinger › Agenter** én agent, flere, eller hele serverparken for et system, og velg deretter målversjonen.
3. Følg tilstanden direkte: nedlasting, verifisering, installasjon, og deretter den nye versjonen ved neste kontakt.

Ved hver oppdatering gjør agenten følgende:

1. laster ned `SHA256SUMS` og signaturen `SHA256SUMS.sig` fra `<url>/install/`;
2. kontrollerer **ed25519**-signaturen med den offentlige nøkkelen som er innebygd i agenten;
3. laster ned binærfilen for plattformen sin og kontrollerer SHA-256-summen;
4. kjører den nye binærfilen for å kontrollere versjonen og den gjeldende konfigurasjonen;
5. installerer den og starter deretter på nytt: på Linux via systemd, på Windows via en frakoblet prosess.

En manglende eller feil signatur stanser alt: agenten beholder binærfilen sin og rapporterer feilen. Den signerte `SHA256SUMS` må inneholde `version.txt`: en utgivelse uten den linjen nektes. En feil forsøkes på nytt en time senere, høyst tre ganger.

Automatiske oppdateringer går aldri tilbake til en eldre versjon: et mål lavere enn versjonen som kjører, nektes («downgrade refused» i kolonnen Oppdatering). For å gå tilbake må du foreslå og godkjenne handlingen **Oppdater agenten** mot den versjonen.

Å sette en målversjon krever en økt åpnet i grensesnittet: en applikasjonsnøkkel nektes (403).

På Linux forblir `/usr` skrivebeskyttet for agenten: den forbereder den verifiserte binærfilen under `/var/lib/hypha`, og neste oppstart av enheten kontrollerer signaturen på nytt og installerer den.

I en container oppdaterer agenten seg aldri selv: bytt avbildningens versjon.

## Antivirus og automatiske oppdateringer

Før en ny versjon installeres, kjører agenten den nedlastede binærfilen én gang (`version`, deretter `check-config`). Noen antivirusprodukter holder tilbake denne første kjøringen av en ukjent kjørbar fil (omtrent et minutt for Norton 360), nekter den («Access denied») eller setter filen i karantene.

Agenten venter høyst 3 minutter. Utover det, eller hvis kjøringen nektes, beholder den binærfilen sin og rapporterer tilstanden **blokkert av antivirus** (kode `blocked_by_security_software`), med hele meldingen. Agenter-siden viser den øverst, med listen over berørte agenter.

Utbedring, enten:

1. tillat mappen `C:\ProgramData\Hypha\update\` i antivirusprogrammet (på Linux `/var/lib/hypha/update/`: `noexec`-montering, SELinux eller fapolicyd);
2. eller kjør den nye binærfilen én gang som administrator, slik at antivirusprogrammet lærer den å kjenne.

Start deretter tjenesten **HyphaAgent** på nytt: et nytt forsøk starter ved neste kontakt, uten å vente på timen. Ellers prøver agenten på nytt en time senere, høyst tre ganger.

## Hver agents egen identitet

Ved første kontakt får hver agent en hemmelighet fra serveren som tilhører den alene. Den beholder den i tilstandsmappen sin (`/var/lib/hypha/agent_secret`, kun lesbar for root; på Windows `C:\ProgramData\Hypha\agent_secret`, kun SYSTEM og Administrators) og viser den fram ved hver forespørsel. Serveren beholder bare fingeravtrykket. Når agenten har vist den fram, nekter serveren alle forespørsler som bærer identifikatoren uten denne hemmeligheten: en annen maskin som har innsamlingsnøkkelen, kan ikke lenger utgi seg for å være den eller ta over handlingene dens. En agent bytter ikke lenger organisasjon uten å vise fram hemmeligheten sin.

En ominstallert agent som har mistet tilstandsmappen, nektes («agent identity refused» i siste feil). Velg den på Agenter-siden, og deretter **Tilbakestill identitet** (administrator, åpen økt): den får en ny hemmelighet ved neste kontakt.

Agenter i versjon 0.15 og eldre har ingen egen hemmelighet og fortsetter å fungere som før.

## Egendrift

Egendriftspakken serverer de signerte binærfilene og signaturen deres under `/install/` på serveren din: agentene dine oppdaterer seg fra egne lokaler, uten å nå S33D.
