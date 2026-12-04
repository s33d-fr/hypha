---
id: docs
path: /sv/docs/
title: Dokumentation för HYPHA
nav: Översikt
section: Kom igång
order: 1
updated: 2026-11-20
description: "Dokumentation för HYPHA, S33D:s övervakningsplattform: installera agenten, anslut integrationer, följ mätvärden, loggar och spårningar, larma och åtgärda."
lead: HYPHA övervakar servrar, applikationer, nätverk och moln. Den berättar orsaken till ett avbrott på ditt eget språk och föreslår sedan åtgärden, som du godkänner med ett klick.
---
## Var ska du börja?

<div class="cards">
<a class="card" href="/sv/docs/getting-started/"><b>Kom igång</b><span>Skapa ett konto, installera den första agenten och få det första larmet.</span></a>
<a class="card" href="/sv/docs/videos/"><b>Videor</b><span>Sju korta demonstrationer inspelade i det riktiga gränssnittet.</span></a>
<a class="card" href="/sv/docs/agent-linux/"><b>Installera agenten</b><span>Linux, Windows, Docker och Kubernetes.</span></a>
<a class="card" href="/sv/docs/integrations/"><b>Integrationer</b><span>Databaser, e-post, webbservrar, SNMP, moln och hypervisorer.</span></a>
<a class="card" href="/sv/docs/monitors/"><b>Övervakare</b><span>Tröskelvärden, avvikelser, prognoser och mer än 90 färdiga mallar.</span></a>
<a class="card" href="/sv/docs/explain-and-repair/"><b>Förklara och åtgärda</b><span>Orsaken till ett avbrott, belägget för den och sedan åtgärden som du godkänner med ett klick.</span></a>
<a class="card" href="/sv/docs/api/"><b>API</b><span>Nycklar, datainmatning, OpenTelemetry, automatisering.</span></a>
<a class="card" href="/sv/docs/self-hosting/"><b>Egen drift</b><span>Samma programvara på din egen server, dina data stannar hos dig.</span></a>
</div>

## Vad HYPHA gör

- **Infrastruktur**: Linux- och Windows-värdar, processer, nätverk, containrar, inventering av maskin- och programvara, certifikat.
- **Loggar**: insamling, fulltextsökning, fasetter, mönster, exkluderingsfilter, maskering av känsliga uppgifter.
- **Spårningar**: OpenTelemetry, tjänstekarta, felspårning, real user monitoring (RUM).
- **Nätverk och moln**: SNMP-enheter, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Larm**: övervakare, vyn Problem, tolv typer av kanaler inklusive pushnotiser till din telefon, driftstopp, eskaleringar, incidenter, SLO, statussidor.
- **Förklara och åtgärda**: S33D:s AI beskriver den sannolika orsaken med belägg; du godkänner en namngiven åtgärd med ett klick och agenten kör den.

## Två sätt att använda den

| | Hostad tjänst | Egendriftad |
|---|---|---|
| Var data finns | på S33D:s egen infrastruktur, i Frankrike | på din server |
| Planer | Découverte (gratis), Pro, Entreprise | Libre (gratis) |
| Komma igång | ett S33D-konto, sedan agenten | `docker compose up -d`, sedan agenten |

Planer och priser finns på sidan [Priser](/sv/pricing/). Servern ges ut under licensen AGPL v3, agenten under licensen Apache 2.0.

## Ordlista för HYPHA

- **Miljö**: din organisation i HYPHA. Medlemmar, nycklar, övervakare och data tillhör en miljö.
- **Agent**: programmet `hypha-agent`, installerat på varje maskin. Det skickar mätvärden, loggar och kontroller och frågar de enheter och API:er du anger.
- **Värd**: en övervakad maskin. En SNMP-enhet eller en molnresurs visas också som värd.
- **Övervakare**: en regel som utvärderar data och byter tillstånd (OK, varning, larm, inga data).
- **Grupp**: en rad i en övervakare, till exempel `host:web-02` för en övervakare grupperad per värd.
