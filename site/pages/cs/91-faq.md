---
id: faq
kind: page
path: /cs/faq/
title: Často kladené dotazy k HYPHA
updated: 2026-11-19
description: "Odpovědi na běžné dotazy k HYPHA: cena, tarify, hostování dat, agent, bezpečnost, AI, vlastní hostování, zrušení."
lead: Stručné odpovědi na otázky, které dostáváme nejčastěji. Podrobnosti jsou v dokumentaci.
---
## Produkt

### Co je HYPHA?

HYPHA je monitorovací platforma od S33D: metriky serverů, záznamy, trasy, síť, cloudy, výstrahy a stavové stránky na jednom místě. Sdělí vám pravděpodobnou příčinu výpadku včetně důkazů, ve vašem jazyce, a poté navrhne opravu, kterou jedním kliknutím schválíte.

### Co dokáže sledovat?

Servery s Linuxem a Windows, kontejnery Docker, clustery Kubernetes, databáze (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), webové a poštovní servery, switche, NAS, tiskárny a UPS přes SNMP, účty AWS, Azure, Google Cloud, OVHcloud a Scaleway, hypervizory vSphere, Proxmox, Hyper-V a KVM, weby a API pomocí syntetických testů a vaše aplikace přes OpenTelemetry.

### Nahradí HYPHA naše současné nástroje?

HYPHA pokrývá monitorování infrastruktury, záznamy, trasy, syntetické testy, výstrahy, incidenty a stavové stránky. Názvy jejích metrik se řídí konvencemi Datadogu a přijímá OpenTelemetry a StatsD: vaše řídicí panely a instrumentované aplikace si rychle najdou cestu.

### V jakých jazycích?

Rozhraní, dokumentace a vysvětlení výpadků existují ve 22 jazycích.

## Ceny a tarify

### Je HYPHA zdarma?

Ano, dvojím způsobem: tarif **Libre** (software na vašem serveru, bez limitů) a tarif **Découverte** (hostovaný společností S33D, 5 hostitelů, bez platební karty). Tarif **Pro** stojí 2 € bez DPH za hostitele a měsíc, nebo 1,50 € při ročním tarifu. Viz [ceník](/cs/pricing/).

### Jak se počítají hostitelé?

Podle skutečné spotřeby, po hodinách, během měsíce, ne podle špičky. Server, který běží deset dní z třiceti, se počítá jako třetina hostitele za měsíc. Zařízení SNMP nebo cloudový zdroj čtený konektorem stojí v tarifu Pro 0,50 € bez DPH měsíčně.

### Co se stane, když dosáhnu limitu tarifu Découverte?

To, co jej přesahuje, se odmítne a rozhraní vám to řekne: šestý hostitel se neuloží, záznamy nad 500 MB se odmítají do půlnoci UTC, vysvětlení se vracejí prvního dne měsíce. Nic se nikdy neúčtuje, aniž byste přešli na placený tarif.

### Je tam závazek?

V měsíčním tarifu ne: skončíte, kdy chcete, předplatné běží do konce aktuálního měsíce. Roční tarif zavazuje počet hostitelů na rok, placený předem, výměnou za slevu 25 %.

### Jsou ceny s DPH, nebo bez?

Bez. Připočítává se francouzská DPH ve výši 20 %; firmy v jiné zemi Evropské unie s platným číslem DPH spadají do režimu přenesení daňové povinnosti.

### Existují slevy?

Ano: −50 % na Pro pro neziskové organizace, školství a výzkum, s doklady. Místní samosprávy platí cenu Pro a mohou platit francouzským správním příkazem k úhradě (mandat administratif).

### Jak platím?

Kartou, na zabezpečené stránce Stripe. S33D nikdy nevidí vaše bankovní údaje. Tarif Entreprise přijímá objednávky a francouzské správní příkazy k úhradě (mandat administratif).

## Data a bezpečnost

### Kde jsou moje data hostována?

Na vlastní infrastruktuře S33D ve Francii. Vysvětlení AI se píší na serverech S33D: nic nejde poskytovateli AI. Při vlastním hostování nic neopouští váš server.

### Jak dlouho se moje data uchovávají?

Záleží na tarifu: v tarifu Découverte záznamy a trasy 3 dny, metriky 30 dní; v tarifu Pro záznamy a trasy 15 dní (volitelně 30 nebo 90 dní), metriky až 15 měsíců v rozlišení jedné hodiny. Viz [zásady ochrany osobních údajů](/cs/privacy/).

### Je agent bezpečný?

Neotevírá žádný port: odesílá data přes HTTPS a sám se ptá serveru. Jeho aktualizace jsou podepsané a ověřované. Konektory používají účty jen pro čtení. Opravy jsou ve výchozím stavu vypnuté a po zapnutí propouštějí jen pojmenované akce, které povolíte. Viz [Bezpečnost](/cs/docs/security/).

### Můžeme se vyhnout odesílání citlivých dat?

Ano. Maskovací pravidlo `secrets` ve výchozím stavu odstraňuje ze záznamů tokeny, hesla a klíče, dříve než se zapíší. Další pravidla (karty, IBAN, e-maily, telefonní čísla, adresy IP, rodná čísla) se zapnou jedním kliknutím. Vylučovací filtry zahazují celé řádky a agentovi lze nařídit, aby některé řádky nikdy neodesílal.

### Musíme dát správcovský přístup ke svým cloudům?

Ne. Každý konektor žádá o nejmenší oprávnění ke čtení: role Reader u Azure, `compute.viewer` u Googlu, několik akcí `Describe` u AWS, požadavky `GET` u OVHcloud.

## AI a oprava

### Jak funguje vysvětlení výpadku?

U výstrahy, hostitele, řádku záznamu nebo trasy HYPHA shromáždí záznamy, metriky, kontroly, události a procesy a model S33D poté popíše, co se děje, pravděpodobnou příčinu včetně důkazů, opravu a jak tomu předejít. Počítejte s 10 až 90 sekundami.

### Jedná AI na mých serverech sama?

Ne. Navrhne pojmenovanou akci (například restart služby). Člověk ji jedním kliknutím schválí a agent ji provede, jen pokud to konfigurace hostitele dovoluje.

## Instalace

### Jak nainstaluji agenta?

Jedním příkazem v Linuxu nebo Windows, uvedeným v **Nastavení › Nainstalovat agenta**. K dispozici jsou také balíčky `.deb` a `.rpm` a obraz Dockeru. Viz [Začínáme](/cs/docs/getting-started/).

### Zpomaluje agent mé servery?

Cílí na méně než jedno procento jádra a méně než 60 MB paměti, běží s nízkou prioritou a systemd jej při selhání omezí.

### Můžeme HYPHA hostovat sami?

Ano, pomocí Docker Compose: to je tarif Libre, zdarma a bez limitů. Viz [Vlastní hostování](/cs/docs/self-hosting/).

## Účet

### Jak skončím?

Vraťte se k tarifu Découverte v **Nastavení › Tarif a fakturace**: předplatné skončí na konci období. Chcete-li smazat svůj účet a data, napište na [contact@s33d.fr](mailto:contact@s33d.fr).

### Na koho se obrátit?

Na S33D, na [contact@s33d.fr](mailto:contact@s33d.fr).
