---
id: fleet
path: /nl/docs/fleet/
title: Agentserverpark en ondertekende updates
nav: Serverpark en updates
section: De agent installeren
order: 15
updated: 2026-11-19
description: Volg de versie en de status van elke agent en werk een heel serverpark bij vanuit de interface, met ondertekende en gecontroleerde binaire bestanden.
lead: Kies een doelversie in de interface en elke agent werkt zichzelf bij nadat hij de handtekening van het binaire bestand heeft gecontroleerd.
---
## De pagina Agents

**Instellingen › Agents** toont elke agent: host, versie (gekleurd als hij achterloopt), systeem, laatste contact, status van elke collector en integratie, mogelijkheden (acties, privé synthetische tests, automatische update, SNMP-apparaten) en laatste fout.

## Het controlekanaal

De agent bevraagt de server elke 30 seconden (`control.interval`). Hij leest zijn doelversie, de goedgekeurde acties en de synthetische tests die aan hem zijn toegewezen. De server maakt nooit verbinding met de agent: op je machines wordt geen poort geopend.

## Een serverpark bijwerken

1. Zet `auto_update: true` in de configuratie van de betreffende agents.
2. Selecteer in **Instellingen › Agents** één agent, meerdere of het hele serverpark van een systeem en kies dan de doelversie.
3. Volg de status live: download, controle, installatie, daarna de nieuwe versie bij het volgende contact.

Bij elke update doet de agent het volgende:

1. hij downloadt `SHA256SUMS` en zijn handtekening `SHA256SUMS.sig` van `<url>/install/`;
2. hij controleert de **ed25519**-handtekening met de publieke sleutel die in de agent is ingebouwd;
3. hij downloadt het binaire bestand voor zijn platform en controleert de SHA-256-som;
4. hij voert het nieuwe binaire bestand uit om de versie en de huidige configuratie te controleren;
5. hij installeert het en herstart dan: op Linux via systemd, op Windows via een losgekoppeld proces.

Een ontbrekende of onjuiste handtekening stopt alles: de agent behoudt zijn binaire bestand en meldt de mislukking. De ondertekende `SHA256SUMS` moet `version.txt` vermelden: een release zonder die regel wordt geweigerd. Een mislukking wordt een uur later opnieuw geprobeerd, ten hoogste drie keer.

Automatische updates gaan nooit terug naar een oudere versie: een doel dat lager is dan de draaiende versie wordt geweigerd (“downgrade refused” in de kolom Update). Om terug te gaan stel je de actie **De agent bijwerken** naar die versie voor en keur je die goed.

Een doelversie instellen vereist een sessie die in de interface is geopend: een applicatiesleutel wordt geweigerd (403).

Op Linux blijft `/usr` voor de agent alleen-lezen: hij bereidt het gecontroleerde binaire bestand voor onder `/var/lib/hypha` en de volgende start van de unit controleert de handtekening opnieuw en installeert het.

In een container werkt de agent zichzelf nooit bij: wijzig de versie van het image.

## Antivirus en automatische updates

Vóór het installeren van een nieuwe versie voert de agent het gedownloade binaire bestand eenmaal uit (`version`, daarna `check-config`). Sommige antivirusproducten houden die eerste start van een onbekend uitvoerbaar bestand tegen (ongeveer een minuut bij Norton 360), weigeren die (“Toegang geweigerd”) of plaatsen het bestand in quarantaine.

De agent wacht maximaal 3 minuten. Daarna, of als de start wordt geweigerd, behoudt hij zijn binaire bestand en meldt hij de status **geblokkeerd door antivirus** (code `blocked_by_security_software`), met het volledige bericht. De pagina Agents toont die bovenaan, met de lijst van de getroffen agents.

Oplossing, een van beide:

1. sta de map `C:\ProgramData\Hypha\update\` toe in de antivirus (op Linux `/var/lib/hypha/update/`: koppeling met `noexec`, SELinux of fapolicyd);
2. of voer het nieuwe binaire bestand eenmaal uit als beheerder, zodat de antivirus het leert kennen.

Herstart daarna de service **HyphaAgent**: bij het volgende contact begint een nieuwe poging, zonder het uur af te wachten. Anders probeert de agent het een uur later opnieuw, ten hoogste drie keer.

## De eigen identiteit van elke agent

Bij zijn eerste contact krijgt elke agent van de server een geheim dat alleen van hem is. Hij bewaart het in zijn statusmap (`/var/lib/hypha/agent_secret`, alleen leesbaar voor root; op Windows `C:\ProgramData\Hypha\agent_secret`, alleen SYSTEM en Administrators) en toont het bij elk verzoek. De server bewaart alleen de vingerafdruk ervan. Zodra de agent het heeft getoond, weigert de server elk verzoek met zijn identificatie zonder dat geheim: een andere machine die de ingestiesleutel heeft, kan zich niet meer als hem voordoen of zijn acties overnemen. Een agent verandert niet meer van organisatie zonder zijn geheim te tonen.

Een opnieuw geïnstalleerde agent die zijn statusmap kwijt is, wordt geweigerd (“agent identity refused” in zijn laatste fout). Selecteer hem op de pagina Agents en kies dan **Identiteit opnieuw instellen** (beheerder, geopende sessie): bij het volgende contact krijgt hij een nieuw geheim.

Agents 0.15 en ouder hebben geen eigen geheim en blijven werken zoals voorheen.

## Zelf hosten

De kit voor zelf hosten levert de ondertekende binaire bestanden en hun handtekening onder `/install/` op je server: je agents werken zichzelf bij vanuit je eigen gebouwen, zonder S33D te bereiken.
