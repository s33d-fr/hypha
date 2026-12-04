---
id: docs
path: /cs/docs/
title: Dokumentace HYPHA
nav: Přehled
section: Začínáme
order: 1
updated: 2026-11-20
description: "Dokumentace k HYPHA, monitorovací platformě od S33D: instalace agenta, připojení integrací, sledování metrik, záznamů a tras, výstrahy a opravy."
lead: HYPHA sleduje servery, aplikace, sítě a cloudy. Příčinu výpadku vám sdělí ve vašem jazyce a navrhne opravu, kterou jedním kliknutím schválíte.
---
## Kde začít

<div class="cards">
<a class="card" href="/cs/docs/getting-started/"><b>Začínáme</b><span>Vytvořte si účet, nainstalujte prvního agenta a získejte první výstrahu.</span></a>
<a class="card" href="/cs/docs/videos/"><b>Videa</b><span>Sedm krátkých ukázek natočených ve skutečném rozhraní.</span></a>
<a class="card" href="/cs/docs/agent-linux/"><b>Instalace agenta</b><span>Linux, Windows, Docker a Kubernetes.</span></a>
<a class="card" href="/cs/docs/integrations/"><b>Integrace</b><span>Databáze, pošta, webové servery, SNMP, cloudy a hypervizory.</span></a>
<a class="card" href="/cs/docs/monitors/"><b>Monitory</b><span>Prahové hodnoty, anomálie, předpovědi a více než 90 hotových šablon.</span></a>
<a class="card" href="/cs/docs/explain-and-repair/"><b>Vysvětlení a oprava</b><span>Příčina výpadku, její důkazy a poté akce schválená jedním kliknutím.</span></a>
<a class="card" href="/cs/docs/api/"><b>API</b><span>Klíče, příjem dat, OpenTelemetry, automatizace.</span></a>
<a class="card" href="/cs/docs/self-hosting/"><b>Vlastní hostování</b><span>Stejný software na vašem serveru, vaše data zůstávají u vás.</span></a>
</div>

## Co HYPHA umí

- **Infrastruktura**: hostitelé s Linuxem a Windows, procesy, síť, kontejnery, inventář hardwaru a softwaru, certifikáty.
- **Záznamy**: sběr, fulltextové vyhledávání, fasety, vzory, vylučovací filtry, maskování citlivých údajů.
- **Trasy**: OpenTelemetry, mapa služeb, sledování chyb, monitorování skutečných uživatelů (RUM).
- **Sítě a cloudy**: zařízení SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Výstrahy**: monitory, pohled Problémy, dvanáct typů kanálů včetně push oznámení do telefonu, výpadky, eskalace, incidenty, SLO, stavové stránky.
- **Vysvětlení a oprava**: AI od S33D popíše pravděpodobnou příčinu včetně důkazů; pojmenovanou akci schválíte jedním kliknutím a agent ji provede.

## Dva způsoby použití

| | Hostovaná služba | Vlastní hostování |
|---|---|---|
| Kde jsou data | na vlastní infrastruktuře S33D ve Francii | na vašem serveru |
| Tarify | Découverte (zdarma), Pro, Entreprise | Libre (zdarma) |
| Zahájení | účet S33D a poté agent | `docker compose up -d` a poté agent |

Tarify a ceny najdete na stránce [Ceník](/cs/pricing/). Server je vydán pod licencí AGPL v3, agent pod licencí Apache 2.0.

## Slovník HYPHA

- **Prostor**: vaše organizace v HYPHA. Členové, klíče, monitory a data patří do prostoru.
- **Agent**: program `hypha-agent` instalovaný na každém počítači. Odesílá metriky, záznamy a kontroly a dotazuje se zařízení a API, která mu zadáte.
- **Hostitel**: sledovaný počítač. Zařízení SNMP nebo cloudový zdroj se také zobrazí jako hostitel.
- **Monitor**: pravidlo, které vyhodnocuje data a mění stav (OK, upozornění, výstraha, bez dat).
- **Skupina**: jeden řádek monitoru, například `host:web-02` u monitoru seskupeného podle hostitele.
