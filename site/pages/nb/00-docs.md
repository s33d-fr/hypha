---
id: docs
path: /nb/docs/
title: HYPHA-dokumentasjon
nav: Oversikt
section: Kom i gang
order: 1
updated: 2026-11-20
description: Dokumentasjon for HYPHA, overvåkingsplattformen fra S33D: installer agenten, koble til integrasjoner, følg metrikker, logger og sporinger, varsle og utbedre.
lead: HYPHA overvåker servere, applikasjoner, nettverk og skyer. Den forteller deg årsaken til et avbrudd på ditt eget språk og foreslår deretter utbedringen, som du godkjenner med ett klikk.
---
## Hvor du bør starte

<div class="cards">
<a class="card" href="/nb/docs/getting-started/"><b>Kom i gang</b><span>Opprett en konto, installer den første agenten og motta det første alarmvarselet.</span></a>
<a class="card" href="/nb/docs/videos/"><b>Videoer</b><span>Sju korte demoer spilt inn i det ekte grensesnittet.</span></a>
<a class="card" href="/nb/docs/agent-linux/"><b>Installer agenten</b><span>Linux, Windows, Docker og Kubernetes.</span></a>
<a class="card" href="/nb/docs/integrations/"><b>Integrasjoner</b><span>Databaser, e-post, webservere, SNMP, skyer og hypervisorer.</span></a>
<a class="card" href="/nb/docs/monitors/"><b>Overvåkere</b><span>Terskler, avvik, prognoser og mer enn 90 ferdige maler.</span></a>
<a class="card" href="/nb/docs/explain-and-repair/"><b>Forklar og utbedre</b><span>Årsaken til et avbrudd, bevisene for den, så handlingen godkjent med ett klikk.</span></a>
<a class="card" href="/nb/docs/api/"><b>API</b><span>Nøkler, datainnsamling, OpenTelemetry, automatisering.</span></a>
<a class="card" href="/nb/docs/self-hosting/"><b>Egendrift</b><span>Den samme programvaren på din egen server, dataene blir hos deg.</span></a>
</div>

## Hva HYPHA gjør

- **Infrastruktur**: Linux- og Windows-verter, prosesser, nettverk, containere, maskinvare- og programvareinventar, sertifikater.
- **Logger**: innsamling, fulltekstsøk, fasetter, mønstre, ekskluderingsfiltre, maskering av sensitive data.
- **Sporinger**: OpenTelemetry, tjenestekart, feilsporing, overvåking av ekte brukere (RUM).
- **Nettverk og skyer**: SNMP-enheter, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarmer**: overvåkere, Problems-visning, tolv kanaltyper inkludert pushvarsler til telefonen din, nedetider, eskaleringer, incidenter, SLO-er, statussider.
- **Forklar og utbedre**: S33Ds KI beskriver den sannsynlige årsaken med bevisene, en navngitt handling godkjennes med ett klikk, og agenten kjører den.

## To måter å bruke den på

| | Driftet tjeneste | Egendriftet |
|---|---|---|
| Hvor dataene ligger | på S33Ds egen infrastruktur, i Frankrike | på din server |
| Abonnementer | Découverte (gratis), Pro, Entreprise | Libre (gratis) |
| Oppstart | en S33D-konto, deretter agenten | `docker compose up -d`, deretter agenten |

Abonnementer og priser står på siden [Priser](/nb/pricing/). Serveren er utgitt under AGPL v3-lisensen, agenten under Apache 2.0-lisensen.

## HYPHA-vokabular

- **Arbeidsområde**: organisasjonen din i HYPHA. Medlemmer, nøkler, overvåkere og data tilhører et arbeidsområde.
- **Agent**: programmet `hypha-agent`, installert på hver maskin. Den sender metrikker, logger og kontroller, og spør enhetene og API-ene du gir den tilgang til.
- **Vert**: en overvåket maskin. En SNMP-enhet eller en skyressurs vises også som en vert.
- **Overvåker**: en regel som vurderer data og endrer tilstand (OK, advarsel, alarm, ingen data).
- **Gruppe**: én linje i en overvåker, for eksempel `host:web-02` for en overvåker gruppert etter vert.
