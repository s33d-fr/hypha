---
id: faq
kind: page
path: /sk/faq/
title: Často kladené otázky k HYPHA
updated: 2026-11-19
description: "Odpovede na bežné otázky k HYPHA: cena, plány, hostovanie údajov, agent, bezpečnosť, AI, vlastné hostovanie, zrušenie."
lead: Stručné odpovede na otázky, ktoré dostávame najčastejšie. Podrobnosti sú v dokumentácii.
---
## Produkt

### Čo je HYPHA?

HYPHA je monitorovacia platforma od S33D: metriky serverov, záznamy, trasy, sieť, cloudy, výstrahy a stavové stránky na jednom mieste. Povie vám pravdepodobnú príčinu výpadku vrátane dôkazov, vo vašom jazyku, a potom navrhne opravu, ktorú jedným kliknutím schválite.

### Čo dokáže sledovať?

Servery s Linuxom a Windowsom, kontajnery Docker, klastre Kubernetes, databázy (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server…), webové a poštové servery, switche, NAS, tlačiarne a UPS cez SNMP, účty AWS, Azure, Google Cloud, OVHcloud a Scaleway, hypervízory vSphere, Proxmox, Hyper-V a KVM, weby a API pomocou syntetických testov a vaše aplikácie cez OpenTelemetry.

### Nahradí HYPHA naše súčasné nástroje?

HYPHA pokrýva monitorovanie infraštruktúry, záznamy, trasy, syntetické testy, výstrahy, incidenty a stavové stránky. Názvy jej metrík sa riadia konvenciami Datadogu a prijíma OpenTelemetry a StatsD: vaše prístrojové panely a instrumentované aplikácie si rýchlo nájdu cestu.

### V akých jazykoch?

Rozhranie, dokumentácia a vysvetlenia výpadkov existujú v 22 jazykoch.

## Ceny a plány

### Je HYPHA zadarmo?

Áno, dvojakým spôsobom: plán **Libre** (softvér na vašom serveri, bez limitov) a plán **Découverte** (hostovaný spoločnosťou S33D, 5 hostiteľov, bez platobnej karty). Plán **Pro** stojí 2 € bez DPH za hostiteľa a mesiac, alebo 1,50 € pri ročnom pláne. Pozrite [cenník](/sk/pricing/).

### Ako sa počítajú hostitelia?

Podľa skutočnej spotreby, po hodinách, počas mesiaca, nie podľa špičky. Server, ktorý beží desať dní z tridsiatich, sa počíta ako tretina hostiteľa za mesiac. Zariadenie SNMP alebo cloudový zdroj čítaný konektorom stojí v pláne Pro 0,50 € bez DPH mesačne.

### Čo sa stane, keď dosiahnem limit plánu Découverte?

To, čo ho presahuje, sa odmietne a rozhranie vám to povie: šiesty hostiteľ sa neuloží, záznamy nad 500 MB sa odmietajú do polnoci UTC, vysvetlenia sa vracajú prvého dňa mesiaca. Nič sa nikdy neúčtuje, kým neprejdete na platený plán.

### Je tam záväzok?

V mesačnom pláne nie: skončíte, kedy chcete, predplatné beží do konca aktuálneho mesiaca. Ročný plán zaväzuje počet hostiteľov na rok, platený vopred, výmenou za zľavu 25 %.

### Sú ceny s DPH, alebo bez?

Bez. Pripočítava sa francúzska DPH vo výške 20 %; firmy v inej krajine Európskej únie s platným číslom DPH spadajú do režimu prenesenia daňovej povinnosti.

### Existujú zľavy?

Áno: −50 % na Pro pre neziskové organizácie, školstvo a výskum, s dokladmi. Miestne samosprávy platia cenu Pro a môžu platiť francúzskym správnym príkazom na úhradu (mandat administratif).

### Ako platím?

Kartou, na zabezpečenej stránke Stripe. S33D nikdy nevidí vaše bankové údaje. Plán Entreprise prijíma objednávky a francúzske správne príkazy na úhradu (mandat administratif).

## Údaje a bezpečnosť

### Kde sú moje údaje hostované?

Na vlastnej infraštruktúre S33D vo Francúzsku. Vysvetlenia AI sa píšu na serveroch S33D: nič nejde poskytovateľovi AI. Pri vlastnom hostovaní nič neopúšťa váš server.

### Ako dlho sa moje údaje uchovávajú?

Záleží od plánu: v pláne Découverte záznamy a trasy 3 dni, metriky 30 dní; v pláne Pro záznamy a trasy 15 dní (voliteľne 30 alebo 90 dní), metriky až 15 mesiacov v rozlíšení jednej hodiny. Pozrite [zásady ochrany osobných údajov](/sk/privacy/).

### Je agent bezpečný?

Neotvára žiadny port: odosiela údaje cez HTTPS a sám sa pýta servera. Jeho aktualizácie sú podpísané a overované. Konektory používajú účty len na čítanie. Opravy sú predvolene vypnuté a po zapnutí prepúšťajú len pomenované akcie, ktoré povolíte. Pozrite [Bezpečnosť](/sk/docs/security/).

### Môžeme sa vyhnúť odosielaniu citlivých údajov?

Áno. Maskovacie pravidlo `secrets` predvolene odstraňuje zo záznamov tokeny, heslá a kľúče, skôr než sa zapíšu. Ďalšie pravidlá (karty, IBAN, e-maily, telefónne čísla, adresy IP, rodné čísla) sa zapnú jedným kliknutím. Vylučovacie filtre zahadzujú celé riadky a agentovi možno nariadiť, aby niektoré riadky nikdy neodosielal.

### Musíme dať správcovský prístup ku svojim cloudom?

Nie. Každý konektor žiada o najmenšie oprávnenie na čítanie: rola Reader pri Azure, `compute.viewer` pri Google, niekoľko akcií `Describe` pri AWS, požiadavky `GET` pri OVHcloud.

## AI a oprava

### Ako funguje vysvetlenie výpadku?

Pri výstrahe, hostiteľovi, riadku záznamu alebo trase HYPHA zhromaždí záznamy, metriky, kontroly, udalosti a procesy a model S33D potom opíše, čo sa deje, pravdepodobnú príčinu vrátane dôkazov, opravu a ako tomu predísť. Rátajte s 10 až 90 sekundami.

### Koná AI na mojich serveroch sama?

Nie. Navrhne pomenovanú akciu (napríklad reštart služby). Človek ju jedným kliknutím schváli a agent ju vykoná, len ak to konfigurácia hostiteľa dovoľuje.

## Inštalácia

### Ako nainštalujem agenta?

Jedným príkazom v Linuxe alebo Windowse, uvedeným v **Nastavenia › Nainštalovať agenta**. K dispozícii sú aj balíčky `.deb` a `.rpm` a obraz Dockera. Pozrite [Začíname](/sk/docs/getting-started/).

### Spomaľuje agent moje servery?

Cieli na menej než jedno percento jadra a menej než 60 MB pamäte, beží s nízkou prioritou a systemd ho pri zlyhaní obmedzí.

### Môžeme HYPHA hostovať sami?

Áno, pomocou Docker Compose: to je plán Libre, zadarmo a bez limitov. Pozrite [Vlastné hostovanie](/sk/docs/self-hosting/).

## Účet

### Ako skončím?

Vráťte sa k plánu Découverte v **Nastavenia › Plán a fakturácia**: predplatné skončí na konci obdobia. Ak chcete zmazať svoj účet a údaje, napíšte na [contact@s33d.fr](mailto:contact@s33d.fr).

### Na koho sa obrátiť?

Na S33D, na [contact@s33d.fr](mailto:contact@s33d.fr).
