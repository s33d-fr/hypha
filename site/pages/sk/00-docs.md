---
id: docs
path: /sk/docs/
title: Dokumentácia HYPHA
nav: Prehľad
section: Začíname
order: 1
updated: 2026-11-20
description: "Dokumentácia k HYPHA, monitorovacej platforme od S33D: inštalácia agenta, pripojenie integrácií, sledovanie metrík, záznamov a trás, výstrahy a opravy."
lead: HYPHA sleduje servery, aplikácie, siete a cloudy. Príčinu výpadku vám oznámi vo vašom jazyku a navrhne opravu, ktorú jedným kliknutím schválite.
---
## Kde začať

<div class="cards">
<a class="card" href="/sk/docs/getting-started/"><b>Začíname</b><span>Vytvorte si účet, nainštalujte prvého agenta a získajte prvú výstrahu.</span></a>
<a class="card" href="/sk/docs/videos/"><b>Videá</b><span>Sedem krátkych ukážok natočených v skutočnom rozhraní.</span></a>
<a class="card" href="/sk/docs/agent-linux/"><b>Inštalácia agenta</b><span>Linux, Windows, Docker a Kubernetes.</span></a>
<a class="card" href="/sk/docs/integrations/"><b>Integrácie</b><span>Databázy, pošta, webové servery, SNMP, cloudy a hypervízory.</span></a>
<a class="card" href="/sk/docs/monitors/"><b>Monitory</b><span>Prahové hodnoty, anomálie, predpovede a viac ako 90 hotových šablón.</span></a>
<a class="card" href="/sk/docs/explain-and-repair/"><b>Vysvetlenie a oprava</b><span>Príčina výpadku, jej dôkazy a potom akcia schválená jedným kliknutím.</span></a>
<a class="card" href="/sk/docs/api/"><b>API</b><span>Kľúče, príjem údajov, OpenTelemetry, automatizácia.</span></a>
<a class="card" href="/sk/docs/self-hosting/"><b>Vlastné hostovanie</b><span>Ten istý softvér na vašom serveri, vaše údaje zostávajú u vás.</span></a>
</div>

## Čo HYPHA vie

- **Infraštruktúra**: hostitelia s Linuxom a Windowsom, procesy, sieť, kontajnery, inventár hardvéru a softvéru, certifikáty.
- **Záznamy**: zber, fulltextové vyhľadávanie, fasety, vzory, vylučovacie filtre, maskovanie citlivých údajov.
- **Trasy**: OpenTelemetry, mapa služieb, sledovanie chýb, monitorovanie skutočných používateľov (RUM).
- **Siete a cloudy**: zariadenia SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Výstrahy**: monitory, pohľad Problémy, dvanásť typov kanálov vrátane push oznámení do telefónu, výpadky, eskalácie, incidenty, SLO, stavové stránky.
- **Vysvetlenie a oprava**: AI od S33D opíše pravdepodobnú príčinu vrátane dôkazov; pomenovanú akciu schválite jedným kliknutím a agent ju vykoná.

## Dva spôsoby použitia

| | Hostovaná služba | Vlastné hostovanie |
|---|---|---|
| Kde sú údaje | na vlastnej infraštruktúre S33D vo Francúzsku | na vašom serveri |
| Plány | Découverte (zadarmo), Pro, Entreprise | Libre (zadarmo) |
| Začiatok | účet S33D a potom agent | `docker compose up -d` a potom agent |

Plány a ceny nájdete na stránke [Cenník](/sk/pricing/). Server je vydaný pod licenciou AGPL v3, agent pod licenciou Apache 2.0.

## Slovník HYPHA

- **Priestor**: vaša organizácia v HYPHA. Členovia, kľúče, monitory a údaje patria do priestoru.
- **Agent**: program `hypha-agent` inštalovaný na každom počítači. Odosiela metriky, záznamy a kontroly a dopytuje sa zariadení a API, ktoré mu zadáte.
- **Hostiteľ**: sledovaný počítač. Zariadenie SNMP alebo cloudový zdroj sa tiež zobrazí ako hostiteľ.
- **Monitor**: pravidlo, ktoré vyhodnocuje údaje a mení stav (OK, upozornenie, výstraha, bez údajov).
- **Skupina**: jeden riadok monitora, napríklad `host:web-02` pri monitore zoskupenom podľa hostiteľa.
