---
id: docs
path: /nl/docs/
title: HYPHA-documentatie
nav: Overzicht
section: Aan de slag
order: 1
updated: 2026-11-20
description: "Documentatie van HYPHA, het monitoringplatform van S33D: de agent installeren, integraties koppelen, metrieken, logboeken en traces volgen, alarmeren en herstellen."
lead: HYPHA bewaakt servers, applicaties, netwerken en clouds. Het noemt je de oorzaak van een storing in je eigen taal en stelt daarna het herstel voor, dat je met één klik goedkeurt.
---
## Waar begin je?

<div class="cards">
<a class="card" href="/nl/docs/getting-started/"><b>Aan de slag</b><span>Maak een account, installeer de eerste agent en ontvang het eerste alarm.</span></a>
<a class="card" href="/nl/docs/videos/"><b>Video’s</b><span>Zeven korte demo’s, opgenomen in de echte interface.</span></a>
<a class="card" href="/nl/docs/agent-linux/"><b>De agent installeren</b><span>Linux, Windows, Docker en Kubernetes.</span></a>
<a class="card" href="/nl/docs/integrations/"><b>Integraties</b><span>Databases, mail, webservers, SNMP, clouds en hypervisors.</span></a>
<a class="card" href="/nl/docs/monitors/"><b>Monitoren</b><span>Drempels, afwijkingen, voorspellingen en meer dan 90 kant-en-klare sjablonen.</span></a>
<a class="card" href="/nl/docs/explain-and-repair/"><b>Uitleggen en herstellen</b><span>De oorzaak van een storing, het bewijs ervan en daarna de actie die je met één klik goedkeurt.</span></a>
<a class="card" href="/nl/docs/api/"><b>API</b><span>Sleutels, gegevensinvoer, OpenTelemetry, automatisering.</span></a>
<a class="card" href="/nl/docs/self-hosting/"><b>Zelf hosten</b><span>Dezelfde software op je eigen server, je gegevens blijven bij jou.</span></a>
</div>

## Wat HYPHA doet

- **Infrastructuur**: Linux- en Windows-hosts, processen, netwerk, containers, hardware- en software-inventaris, certificaten.
- **Logboeken**: verzameling, zoeken in de volledige tekst, facetten, patronen, uitsluitingsfilters, maskering van gevoelige gegevens.
- **Traces**: OpenTelemetry, servicekaart, foutopsporing, real user monitoring (RUM).
- **Netwerk en clouds**: SNMP-apparaten, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarmen**: monitoren, het overzicht Problemen, twaalf soorten kanalen waaronder pushmeldingen op je telefoon, downtimes, escalaties, incidenten, SLO’s, statuspagina’s.
- **Uitleggen en herstellen**: de AI van S33D beschrijft de waarschijnlijke oorzaak met het bewijs; je keurt een benoemde actie met één klik goed en de agent voert die uit.

## Twee manieren om het te gebruiken

| | Gehoste dienst | Zelf gehost |
|---|---|---|
| Waar de gegevens staan | op de eigen infrastructuur van S33D, in Frankrijk | op je server |
| Abonnementen | Découverte (gratis), Pro, Entreprise | Libre (gratis) |
| Beginnen | een S33D-account, daarna de agent | `docker compose up -d`, daarna de agent |

Abonnementen en prijzen staan op de pagina [Prijzen](/nl/pricing/). De server is uitgebracht onder de AGPL v3-licentie, de agent onder de Apache 2.0-licentie.

## HYPHA-woordenlijst

- **Omgeving**: je organisatie in HYPHA. Leden, sleutels, monitoren en gegevens horen bij een omgeving.
- **Agent**: het programma `hypha-agent`, geïnstalleerd op elke machine. Het stuurt metrieken, logboeken en controles en bevraagt de apparaten en API’s die je het opgeeft.
- **Host**: een bewaakte machine. Een SNMP-apparaat of een cloudresource verschijnt ook als host.
- **Monitor**: een regel die gegevens beoordeelt en van status verandert (OK, waarschuwing, alarm, geen gegevens).
- **Groep**: één regel van een monitor, bijvoorbeeld `host:web-02` voor een monitor die per host is gegroepeerd.
