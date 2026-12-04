---
id: fleet
path: /cs/docs/fleet/
title: Flotila agentů a podepsané aktualizace
nav: Flotila a aktualizace
section: Instalace agenta
order: 15
updated: 2026-11-19
description: Sledujte verzi a stav každého agenta, aktualizujte celou flotilu z rozhraní pomocí podepsaných a ověřených binárních souborů.
lead: V rozhraní zvolíte cílovou verzi a každý agent se po ověření podpisu binárního souboru sám aktualizuje.
---
## Stránka Agenti

**Nastavení › Agenti** uvádí všechny agenty: hostitele, verzi (barevně, pokud je zastaralá), systém, poslední kontakt, stav každého sběrače a integrace, schopnosti (akce, soukromé syntetické testy, automatická aktualizace, zařízení SNMP) a poslední chybu.

## Řídicí kanál

Agent se serveru dotazuje každých 30 sekund (`control.interval`). Čte svou cílovou verzi, schválené akce a syntetické testy, které mu byly přiděleny. Server se k agentovi nikdy nepřipojuje: na vašich počítačích se neotevírá žádný port.

## Aktualizace flotily

1. Nastavte `auto_update: true` v konfiguraci příslušných agentů.
2. V **Nastavení › Agenti** vyberte jednoho agenta, několik agentů nebo celou flotilu jednoho systému a zvolte cílovou verzi.
3. Sledujte stav živě: stažení, ověření, instalace a při dalším kontaktu nová verze.

Při každé aktualizaci agent:

1. stáhne `SHA256SUMS` a jeho podpis `SHA256SUMS.sig` z `<url>/install/`;
2. ověří podpis **ed25519** veřejným klíčem zabudovaným v agentovi;
3. stáhne binární soubor pro svou platformu a ověří jeho součet SHA-256;
4. spustí nový binární soubor, aby ověřil jeho verzi a aktuální konfiguraci;
5. nainstaluje jej a poté se restartuje: v Linuxu přes systemd, ve Windows přes odpojený proces.

Chybějící nebo chybný podpis zastaví vše: agent si ponechá svůj binární soubor a nahlásí selhání. Podepsaný `SHA256SUMS` musí uvádět `version.txt`: vydání bez tohoto řádku je odmítnuto. Selhání se po hodině zopakuje, nejvýše třikrát.

Automatické aktualizace se nikdy nevracejí ke starší verzi: cíl nižší než běžící verze je odmítnut („downgrade refused“ ve sloupci Aktualizace). Chcete-li se vrátit, navrhněte a schvalte akci **Aktualizovat agenta** na tuto verzi.

Nastavení cílové verze vyžaduje relaci otevřenou v rozhraní: klíč aplikace je odmítnut (403).

V Linuxu zůstává `/usr` pro agenta jen ke čtení: ověřený binární soubor připraví v `/var/lib/hypha` a při dalším spuštění jednotky se podpis znovu zkontroluje a soubor se nainstaluje.

V kontejneru se agent nikdy neaktualizuje sám: změňte verzi obrazu.

## Antivirus a automatické aktualizace

Před instalací nové verze agent jednou spustí stažený binární soubor (`version`, poté `check-config`). Některé antivirové produkty toto první spuštění neznámého programu zadrží (asi minutu u Norton 360), odmítnou („Přístup byl odepřen“) nebo soubor umístí do karantény.

Agent čeká nejvýše 3 minuty. Po jejich uplynutí, nebo je-li spuštění odmítnuto, si ponechá svůj binární soubor a nahlásí stav **blokováno antivirem** (kód `blocked_by_security_software`) s úplnou zprávou. Stránka Agenti jej ukazuje nahoře se seznamem postižených agentů.

Náprava, jedna z možností:

1. povolte v antiviru složku `C:\ProgramData\Hypha\update\` (v Linuxu `/var/lib/hypha/update/`: připojení `noexec`, SELinux nebo fapolicyd);
2. nebo nový binární soubor jednou spusťte jako správce, aby jej antivirus poznal.

Poté restartujte službu **HyphaAgent**: nový pokus začne při dalším kontaktu, aniž by se čekalo na hodinu. Jinak to agent po hodině zkusí znovu, nejvýše třikrát.

## Vlastní identita každého agenta

Při prvním kontaktu dostane každý agent od serveru tajný klíč, který patří jen jemu. Uchovává jej ve své složce stavu (`/var/lib/hypha/agent_secret`, čitelný jen pro root; ve Windows `C:\ProgramData\Hypha\agent_secret`, jen SYSTEM a Administrators) a předkládá jej s každým požadavkem. Server si ponechává pouze jeho otisk. Jakmile jej agent předložil, server odmítne každý požadavek nesoucí jeho identifikátor bez tohoto tajného klíče: jiný počítač, který má klíč pro příjem dat, se za něj již nemůže vydávat ani přebírat jeho akce. Agent už nezmění organizaci, aniž by předložil svůj tajný klíč.

Přeinstalovaný agent, který ztratil složku stavu, je odmítnut („agent identity refused“ v jeho poslední chybě). Vyberte jej na stránce Agenti a poté **Obnovit identitu** (správce, otevřená relace): při dalším kontaktu obdrží nový tajný klíč.

Agenti verze 0.15 a starší nemají vlastní tajný klíč a fungují dál jako dříve.

## Vlastní hostování

Sada pro vlastní hostování poskytuje podepsané binární soubory a jejich podpis pod `/install/` na vašem serveru: vaši agenti se aktualizují z vašich prostor, aniž by se obraceli na S33D.
