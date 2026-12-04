---
id: billing
path: /cs/docs/plans-and-billing/
title: Tarify, limity a fakturace
nav: Tarify a fakturace
section: Správa
order: 51
updated: 2026-11-19
description: Výběr a změna tarifu HYPHA, limity tarifu Découverte, fakturace tarifu Pro podle spotřeby, roční závazek, DPH, faktury a návrat k tarifu Découverte.
lead: Stránka Nastavení › Tarif a fakturace ukazuje váš tarif, limity, spotřebu a odhad za období. Ceny jsou na stránce Ceník.
---
{{video:7-formule-et-consommation}}

## Tarify přehledně

| Tarif | Pro koho | Cena bez DPH |
|---|---|---|
| Libre | vlastní hostování, bez omezení | 0 € |
| Découverte | hostovaná služba, k vyzkoušení nebo pro malou flotilu | 0 €, bez platební karty |
| Pro | hostovaná služba, podle spotřeby | 2 € za hostitele a měsíc, 1,50 € při ročním tarifu |
| Entreprise | Pro s garantovanou podporou a smlouvou o GDPR | Pro + 250 € měsíčně |

Každý tarif je popsán na stránce [Ceník](/cs/pricing/) a smluvní pravidla ve [všeobecných obchodních podmínkách](/cs/terms/).

## Stránka Tarif a fakturace

**Nastavení › Tarif a fakturace** ukazuje:

- váš tarif, stav předplatného, aktuální období, uplatněnou DPH, zvolené uchovávání;
- **Limity a spotřeba**: hostitelé a zařízení aktivní v poslední hodině, dnes přijaté záznamy a trasy, testy spouštěné ze S33D, stavové stránky, vysvětlení tohoto měsíce;
- **hostitelé odmítnutí** limitem za posledních 24 hodin;
- **odhad za aktuální období**, vypočtený stejně jako faktura, a u tarifu Découverte to, kolik by Pro stálo tento měsíc při vaší spotřebě.

Tarif volí a fakturaci spravuje jen **vlastník** prostoru.

## Když je dosažen limit tarifu Découverte

HYPHA nikdy neúčtuje potichu: dosažený limit odmítne to, co jej přesahuje, oznámí to a nic nefakturuje.

| Limit | Co se stane |
|---|---|
| 5 aktivních hostitelů | hostitelé, kteří už jsou přítomni, si místo ponechají; jeden další hostitel je odmítnut a jeho data se neukládají. Hostitel, který hodinu mlčí, místo uvolní. |
| 10 zařízení nebo cloudových zdrojů | stejné pravidlo |
| 500 MB záznamů a tras denně | odesílání je odmítáno do půlnoci UTC; odmítnuté řádky se počítají |
| 10 testů spouštěných ze S33D, nejvýše každých 5 minut | vytvoření dalšího testu je odmítnuto; test spouštěný vašimi agenty omezen není |
| 30 vysvětlení AI měsíčně | znovu dostupná od 1. dne měsíce |
| 1 stavová stránka | vytvoření další stránky je odmítnuto |

Banner v rozhraní a zpráva vrácená agentovi říkají, který limit je dosažen. Agent pak odmítnuté odeslání zahodí, aniž by je ukládal, aby nezaplnil svou vyrovnávací paměť.

Uchovávání v tarifu Découverte: záznamy a trasy viditelné 3 dny, metriky 1 den v plném rozlišení a 30 dní v rozlišení 5 minut.

## Ochranné stropy služby

Kromě limitů tarifu má prostor v tarifu Découverte denní stropy (den UTC), které chrání sdílenou službu: jsou nastaveny alespoň desetkrát nad největším naměřeným prostorem a běžné používání se k nim ani nepřiblíží. Tarify Pro a Entreprise, placené za hostitele, je nemají, stejně jako interní tarif S33D a vlastní hostování.

| Signál | Strop za den |
|---|---|
| Body metrik | 450 milionů |
| Výsledky kontrol | 30 milionů |
| Události | 1 milion |
| Řádky procesů | 30 milionů |
| Řádky síťových spojení | 50 milionů |
| Řádky kontejnerů | 20 milionů |
| Balíčky inventáře | 5 milionů |
| Databázové dotazy (DBM) | 2 miliony |
| Události RUM | 20 milionů na prostor, 5 milionů na aplikaci |
| Aktivní řady metrik (viděné za 24 h) | 200 000 |

Dosažený strop odmítá odesílání daného signálu do půlnoci UTC (odpověď 402, kterou agent zahodí), počítá je, zapíše do prostoru událost a zobrazí banner v **Nastavení › Tarif a fakturace**. Na stropu řad se odmítají jen nové řady: známé řady pokračují. Bez ohledu na tarif je také každý klíč pro příjem dat omezen na 6 000 požadavků za minutu a za proces služby (odpověď 429, kterou agent později odešle znovu). Pokud vám strop brání v běžném používání, napište na [contact@s33d.fr](mailto:contact@s33d.fr).

## Přechod na Pro

1. **Nastavení › Tarif a fakturace › Zvolit Pro**.
2. Zvolte měsíční fakturaci (bez závazku) nebo roční fakturaci (počet hostitelů se závazkem, placený předem).
3. Zadejte e-mail pro fakturaci, zemi a u firmy název společnosti a číslo DPH EU.
4. Platba probíhá na zabezpečené stránce Stripe. Tarif se zapne, jakmile Stripe platbu potvrdí.

## Jak se účtuje Pro

- **Hostitelé podle skutečné spotřeby**, počítaní po hodinách, ne podle špičky: hostitel přítomný půl měsíce se počítá jako půl hostitele za měsíc.
- **Síťová zařízení a cloudové zdroje**: 0,50 € bez DPH za kus a měsíc, také počítané po hodinách.
- **Záznamy a trasy**: 10 GB záznamů a 5 GB tras v ceně na hostitele a měsíc, sdruženo napříč prostorem; nad to 0,10 € bez DPH za přijatý GB.
- **Prodloužené uchovávání** (volba): 30 dní (+0,05 € bez DPH za přijatý GB) nebo 90 dní (+0,15 € bez DPH za přijatý GB), pro záznamy a trasy přijaté ode dne volby.
- **Testy spouštěné ze S33D**: 50 testů v ceně; nad to 1 € bez DPH za 10 000 spuštění.
- Měsíční období trvá od 1. do posledního dne měsíce. Spotřeba se odesílá do Stripe každou hodinu; měsíční faktura převezme součet.
- **Roční**: hostitelé se závazkem se platí předem (18 € bez DPH za hostitele a rok); hodiny nad závazek se řídí měsíční cenou.

## DPH a faktury

- Ceny jsou bez DPH. Francouzská DPH ve výši 20 %.
- Firma v jiné zemi Evropské unie s platným číslem DPH (ověřeným službou Stripe přes VIES): režim přenesení daňové povinnosti, uvedený ve spodní části faktury.
- Faktury a platební metoda: tlačítko **Platba a faktury**, které otevře portál Stripe.
- HYPHA nikdy nevidí vaše bankovní údaje.

## Slevy

- Neziskové organizace, školství, výzkum: −50 % na hostitele Pro, na žádost u S33D s doklady; S33D slevu uplatní na váš prostor.
- Místní samosprávy: cena Pro, možná platba francouzským správním příkazem (mandat administratif).

## Změna nebo ukončení

- **Přechod na Entreprise**: přičte se měsíční poplatek 250 € bez DPH, poměrně za aktuální měsíc. **Zpět na Pro** jej odebere s poměrným dobropisem.
- **Zpět na Découverte**: předplatné skončí na konci aktuálního období (nebo ročního závazku). Spotřeba období se stále fakturuje, poté platí limity tarifu Découverte.
