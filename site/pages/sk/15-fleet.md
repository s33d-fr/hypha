---
id: fleet
path: /sk/docs/fleet/
title: Flotila agentov a podpísané aktualizácie
nav: Flotila a aktualizácie
section: Inštalácia agenta
order: 15
updated: 2026-11-19
description: Sledujte verziu a stav každého agenta, aktualizujte celú flotilu z rozhrania pomocou podpísaných a overených binárnych súborov.
lead: V rozhraní zvolíte cieľovú verziu a každý agent sa po overení podpisu binárneho súboru sám aktualizuje.
---
## Stránka Agenti

**Nastavenia › Agenti** uvádza všetkých agentov: hostiteľa, verziu (farebne, ak je zastaraná), systém, posledný kontakt, stav každého zberača a integrácie, schopnosti (akcie, súkromné syntetické testy, automatická aktualizácia, zariadenia SNMP) a poslednú chybu.

## Riadiaci kanál

Agent sa servera dopytuje každých 30 sekúnd (`control.interval`). Číta svoju cieľovú verziu, schválené akcie a syntetické testy, ktoré mu boli pridelené. Server sa k agentovi nikdy nepripája: na vašich počítačoch sa neotvára žiadny port.

## Aktualizácia flotily

1. Nastavte `auto_update: true` v konfigurácii príslušných agentov.
2. V **Nastavenia › Agenti** vyberte jedného agenta, niekoľko agentov alebo celú flotilu jedného systému a zvoľte cieľovú verziu.
3. Sledujte stav naživo: stiahnutie, overenie, inštalácia a pri ďalšom kontakte nová verzia.

Pri každej aktualizácii agent:

1. stiahne `SHA256SUMS` a jeho podpis `SHA256SUMS.sig` z `<url>/install/`;
2. overí podpis **ed25519** verejným kľúčom zabudovaným v agentovi;
3. stiahne binárny súbor pre svoju platformu a overí jeho súčet SHA-256;
4. spustí nový binárny súbor, aby overil jeho verziu a aktuálnu konfiguráciu;
5. nainštaluje ho a potom sa reštartuje: v Linuxe cez systemd, vo Windowse cez odpojený proces.

Chýbajúci alebo chybný podpis zastaví všetko: agent si ponechá svoj binárny súbor a nahlási zlyhanie. Podpísaný `SHA256SUMS` musí uvádzať `version.txt`: vydanie bez tohto riadka je odmietnuté. Zlyhanie sa po hodine zopakuje, najviac trikrát.

Automatické aktualizácie sa nikdy nevracajú k staršej verzii: cieľ nižší ako bežiaca verzia je odmietnutý („downgrade refused“ v stĺpci Aktualizácia). Ak sa chcete vrátiť, navrhnite a schváľte akciu **Aktualizovať agenta** na túto verziu.

Nastavenie cieľovej verzie vyžaduje reláciu otvorenú v rozhraní: kľúč aplikácie je odmietnutý (403).

V Linuxe zostáva `/usr` pre agenta len na čítanie: overený binárny súbor pripraví v `/var/lib/hypha` a pri ďalšom spustení jednotky sa podpis znova skontroluje a súbor sa nainštaluje.

V kontajneri sa agent nikdy neaktualizuje sám: zmeňte verziu obrazu.

## Antivírus a automatické aktualizácie

Pred inštaláciou novej verzie agent raz spustí stiahnutý binárny súbor (`version`, potom `check-config`). Niektoré antivírusové produkty toto prvé spustenie neznámeho programu zadržia (asi minútu pri Norton 360), odmietnu („Prístup bol odmietnutý“) alebo súbor umiestnia do karantény.

Agent čaká najviac 3 minúty. Po ich uplynutí, alebo ak je spustenie odmietnuté, si ponechá svoj binárny súbor a nahlási stav **blokované antivírusom** (kód `blocked_by_security_software`) s úplnou správou. Stránka Agenti ho ukazuje hore so zoznamom postihnutých agentov.

Náprava, jedna z možností:

1. povoľte v antivíruse priečinok `C:\ProgramData\Hypha\update\` (v Linuxe `/var/lib/hypha/update/`: pripojenie `noexec`, SELinux alebo fapolicyd);
2. alebo nový binárny súbor raz spustite ako správca, aby ho antivírus spoznal.

Potom reštartujte službu **HyphaAgent**: nový pokus sa začne pri ďalšom kontakte, bez čakania na hodinu. Inak to agent po hodine skúsi znova, najviac trikrát.

## Vlastná identita každého agenta

Pri prvom kontakte dostane každý agent od servera tajný kľúč, ktorý patrí iba jemu. Uchováva ho vo svojom priečinku stavu (`/var/lib/hypha/agent_secret`, čitateľný len pre root; vo Windowse `C:\ProgramData\Hypha\agent_secret`, len SYSTEM a Administrators) a predkladá ho s každou požiadavkou. Server si ponecháva iba jeho odtlačok. Hneď ako ho agent predložil, server odmietne každú požiadavku nesúcu jeho identifikátor bez tohto tajného kľúča: iný počítač, ktorý má kľúč na príjem údajov, sa za neho už nemôže vydávať ani preberať jeho akcie. Agent už nezmení organizáciu, bez toho aby predložil svoj tajný kľúč.

Preinštalovaný agent, ktorý stratil priečinok stavu, je odmietnutý („agent identity refused“ v jeho poslednej chybe). Vyberte ho na stránke Agenti a potom **Obnoviť identitu** (správca, otvorená relácia): pri ďalšom kontakte dostane nový tajný kľúč.

Agenti verzie 0.15 a starší nemajú vlastný tajný kľúč a fungujú ďalej ako predtým.

## Vlastné hostovanie

Sada na vlastné hostovanie poskytuje podpísané binárne súbory a ich podpis pod `/install/` na vašom serveri: vaši agenti sa aktualizujú z vašich priestorov, bez toho aby sa obracali na S33D.
