---
id: billing
path: /sk/docs/plans-and-billing/
title: Plány, limity a fakturácia
nav: Plány a fakturácia
section: Správa
order: 51
updated: 2026-11-19
description: Výber a zmena plánu HYPHA, limity plánu Découverte, fakturácia plánu Pro podľa spotreby, ročný záväzok, DPH, faktúry a návrat k plánu Découverte.
lead: Stránka Nastavenia › Plán a fakturácia ukazuje váš plán, limity, spotrebu a odhad za obdobie. Ceny sú na stránke Cenník.
---
{{video:7-formule-et-consommation}}

## Plány prehľadne

| Plán | Pre koho | Cena bez DPH |
|---|---|---|
| Libre | vlastné hostovanie, bez obmedzenia | 0 € |
| Découverte | hostovaná služba, na vyskúšanie alebo pre malú flotilu | 0 €, bez platobnej karty |
| Pro | hostovaná služba, podľa spotreby | 2 € za hostiteľa a mesiac, 1,50 € pri ročnom pláne |
| Entreprise | Pro s garantovanou podporou a zmluvou o GDPR | Pro + 250 € mesačne |

Každý plán je opísaný na stránke [Cenník](/sk/pricing/) a zmluvné pravidlá vo [všeobecných obchodných podmienkach](/sk/terms/).

## Stránka Plán a fakturácia

**Nastavenia › Plán a fakturácia** ukazuje:

- váš plán, stav predplatného, aktuálne obdobie, uplatnenú DPH, zvolené uchovávanie;
- **Limity a spotreba**: hostitelia a zariadenia aktívne v poslednej hodine, dnes prijaté záznamy a trasy, testy spúšťané zo S33D, stavové stránky, vysvetlenia tohto mesiaca;
- **hostitelia odmietnutí** limitom za posledných 24 hodín;
- **odhad za aktuálne obdobie**, vypočítaný rovnako ako faktúra, a pri pláne Découverte to, koľko by Pro stálo tento mesiac pri vašej spotrebe.

Plán volí a fakturáciu spravuje len **vlastník** priestoru.

## Keď je dosiahnutý limit plánu Découverte

HYPHA nikdy neúčtuje potichu: dosiahnutý limit odmietne to, čo ho presahuje, oznámi to a nič nefakturuje.

| Limit | Čo sa stane |
|---|---|
| 5 aktívnych hostiteľov | hostitelia, ktorí už sú prítomní, si miesto ponechajú; jeden ďalší hostiteľ je odmietnutý a jeho údaje sa neukladajú. Hostiteľ, ktorý hodinu mlčí, miesto uvoľní. |
| 10 zariadení alebo cloudových zdrojov | rovnaké pravidlo |
| 500 MB záznamov a trás denne | odosielanie je odmietané do polnoci UTC; odmietnuté riadky sa počítajú |
| 10 testov spúšťaných zo S33D, najviac každých 5 minút | vytvorenie ďalšieho testu je odmietnuté; test spúšťaný vašimi agentmi obmedzený nie je |
| 30 vysvetlení AI mesačne | znova dostupné od 1. dňa mesiaca |
| 1 stavová stránka | vytvorenie ďalšej stránky je odmietnuté |

Banner v rozhraní a správa vrátená agentovi hovoria, ktorý limit je dosiahnutý. Agent potom odmietnuté odoslanie zahodí, bez toho aby ho ukladal, aby nezaplnil svoju vyrovnávaciu pamäť.

Uchovávanie v pláne Découverte: záznamy a trasy viditeľné 3 dni, metriky 1 deň v plnom rozlíšení a 30 dní v rozlíšení 5 minút.

## Ochranné stropy služby

Okrem limitov plánu má priestor v pláne Découverte denné stropy (deň UTC), ktoré chránia zdieľanú službu: sú nastavené aspoň desaťkrát nad najväčším nameraným priestorom a bežné používanie sa k nim ani nepriblíži. Plány Pro a Entreprise, platené za hostiteľa, ich nemajú, rovnako ako interný plán S33D a vlastné hostovanie.

| Signál | Strop za deň |
|---|---|
| Body metrík | 450 miliónov |
| Výsledky kontrol | 30 miliónov |
| Udalosti | 1 milión |
| Riadky procesov | 30 miliónov |
| Riadky sieťových spojení | 50 miliónov |
| Riadky kontajnerov | 20 miliónov |
| Balíčky inventára | 5 miliónov |
| Databázové dopyty (DBM) | 2 milióny |
| Udalosti RUM | 20 miliónov na priestor, 5 miliónov na aplikáciu |
| Aktívne rady metrík (videné za 24 h) | 200 000 |

Dosiahnutý strop odmieta odosielanie daného signálu do polnoci UTC (odpoveď 402, ktorú agent zahodí), počíta ho, zapíše do priestoru udalosť a zobrazí banner v **Nastavenia › Plán a fakturácia**. Na strope radov sa odmietajú len nové rady: známe rady pokračujú. Bez ohľadu na plán je aj každý kľúč na príjem údajov obmedzený na 6 000 požiadaviek za minútu a za proces služby (odpoveď 429, ktorú agent neskôr odošle znova). Ak vám strop bráni v bežnom používaní, napíšte na [contact@s33d.fr](mailto:contact@s33d.fr).

## Prechod na Pro

1. **Nastavenia › Plán a fakturácia › Zvoliť Pro**.
2. Zvoľte mesačnú fakturáciu (bez záväzku) alebo ročnú fakturáciu (počet hostiteľov so záväzkom, platený vopred).
3. Zadajte e-mail na fakturáciu, krajinu a pri firme názov spoločnosti a číslo DPH EÚ.
4. Platba prebieha na zabezpečenej stránke Stripe. Plán sa zapne, hneď ako Stripe platbu potvrdí.

## Ako sa účtuje Pro

- **Hostitelia podľa skutočnej spotreby**, počítaní po hodinách, nie podľa špičky: hostiteľ prítomný pol mesiaca sa počíta ako pol hostiteľa za mesiac.
- **Sieťové zariadenia a cloudové zdroje**: 0,50 € bez DPH za kus a mesiac, tiež počítané po hodinách.
- **Záznamy a trasy**: 10 GB záznamov a 5 GB trás v cene na hostiteľa a mesiac, zdieľané naprieč priestorom; nad to 0,10 € bez DPH za prijatý GB.
- **Predĺžené uchovávanie** (voľba): 30 dní (+0,05 € bez DPH za prijatý GB) alebo 90 dní (+0,15 € bez DPH za prijatý GB), pre záznamy a trasy prijaté odo dňa voľby.
- **Testy spúšťané zo S33D**: 50 testov v cene; nad to 1 € bez DPH za 10 000 spustení.
- Mesačné obdobie trvá od 1. do posledného dňa mesiaca. Spotreba sa odosiela do Stripe každú hodinu; mesačná faktúra prevezme súčet.
- **Ročný**: hostitelia so záväzkom sa platia vopred (18 € bez DPH za hostiteľa a rok); hodiny nad záväzok sa riadia mesačnou cenou.

## DPH a faktúry

- Ceny sú bez DPH. Francúzska DPH vo výške 20 %.
- Firma v inej krajine Európskej únie s platným číslom DPH (overeným službou Stripe cez VIES): prenesenie daňovej povinnosti, uvedené v dolnej časti faktúry.
- Faktúry a spôsob platby: tlačidlo **Platba a faktúry**, ktoré otvorí portál Stripe.
- HYPHA nikdy nevidí vaše bankové údaje.

## Zľavy

- Neziskové organizácie, školstvo, výskum: −50 % na hostiteľov Pro, na žiadosť u S33D s dokladmi; S33D zľavu uplatní na váš priestor.
- Miestne samosprávy: cena Pro, možná platba francúzskym správnym príkazom (mandat administratif).

## Zmena alebo ukončenie

- **Prechod na Entreprise**: pripočíta sa mesačný poplatok 250 € bez DPH, pomerne za aktuálny mesiac. **Späť na Pro** ho odoberie s pomerným dobropisom.
- **Späť na Découverte**: predplatné skončí na konci aktuálneho obdobia (alebo ročného záväzku). Spotreba obdobia sa stále fakturuje, potom platia limity plánu Découverte.
