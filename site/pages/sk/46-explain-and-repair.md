---
id: explain
path: /sk/docs/explain-and-repair/
title: Vysvetlenie výpadku a oprava jedným kliknutím
nav: Vysvetlenie a oprava
section: Výstrahy a akcie
order: 46
updated: 2026-11-19
description: "Ako HYPHA vysvetlí výpadok vrátane dôkazov, vo vašom jazyku, pomocou AI modelu od S33D, a potom navrhne pomenovanú akciu, ktorú jedným kliknutím schválite a agent ju vykoná."
lead: "HYPHA vám povie, čo sa deje, aká je pravdepodobná príčina a jej dôkazy a ako to opraviť. Ak je oprava známa akcia, navrhne ju: človek ju schváli, agent ju vykoná."
---
{{video:4-alerte-expliquee}}

## Vysvetlenie

Tlačidlo **Vysvetliť** je pri výstrahe (pohľad Problémy, prehľad, monitory), na stránke hostiteľa, v detaile riadka záznamu, pri trase a pri chybe aplikácie.

HYPHA potom v rámci priestoru zhromaždí pre dotknutý objekt tieto údaje:

- hostiteľ: systém, jadrá, pamäť, štítky, posledný kontakt;
- monitor: dopyt, prahové hodnoty, stav, hodnota a jeho desať posledných zmien;
- kontroly hostiteľa, ktoré nie sú v poriadku (nie OK);
- jeho záznamy za posledných 30 minút, najprv chyby, opakované správy zoskupené;
- jeho udalosti za posledných 24 hodín;
- jeho metriky za posledných 30 minút v zhustenej podobe (CPU, pamäť, záťaž, disky, swap, sieť);
- jeho najnáročnejšie procesy;
- pri trase chybové spany a kritická cesta.

Model odpovedá v štyroch častiach: **Čo sa deje**, **Pravdepodobná príčina** (s dôkazmi: riadok záznamu, nameraná hodnota), **Oprava** (príkazy pre systém hostiteľa), **Ako tomu predísť**. Nesmie si nič vymýšľať; ak dôkazy nestačia, povie to a uvedie, čo overiť. Panel zobrazuje aj použitý model, trvanie a prečítaný kontext.

### Kde model beží

- **Hostovaná služba**: na GPU serveroch S33D vo Francúzsku. Údaje odoslané modelu nejdú žiadnej tretej strane.
- **Vlastné hostovanie**: na vašom vlastnom serveri s modelom typu Ollama (`HYPHA_LLM_URL`). Bez servera s modelom sa tlačidlo nezobrazí.

Obmedzenie: 60 vysvetlení za hodinu na priestor; mesačný počet závisí od plánu (pozrite [cenník](/sk/pricing/)).

## Oprava jedným kliknutím

HYPHA znova prečíta časť **Oprava**. Ak v nej nájde akciu, ktorú pozná (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), ponúkne ju ako tlačidlo, napríklad reštart služby shop-worker.service na hostiteľovi web-01, a to za dvoch podmienok: agent hostiteľa túto akciu prijíma a jednotka alebo služba na hostiteľovi existuje.

1. Kliknutie otvorí potvrdenie: akcia, hostiteľ, dôvod.
2. Ak ste správca, akcia sa vytvorí a schváli v jednom kroku. Inak čaká na schválenie správcom v **Nastavenia › Akcie**. Ak vaša organizácia vyžaduje schválenie niekým iným než autorom, akcia vždy čaká na druhého správcu.
3. Agent ju prevezme svojím riadiacim kanálom, overí, že je povolená, vykoná ju a vráti návratový kód a výstup.
4. Sledovanie prebieha naživo: čaká, odoslané, prebieha, úspešne dokončené alebo zlyhalo. Agent okamžite odošle stav jednotky.

Neschválená akcia vyprší po jednej hodine; schválená akcia, ktorú agent neprevzal, vyprší po 10 minútach. Všetko ide do [protokolu auditu](/sk/docs/accounts-and-roles/#audit-log).

## Schválenie a podpis

- **Človek, nie kľúč.** Schválenie alebo zamietnutie akcie vyžaduje reláciu otvorenú v rozhraní: kľúč aplikácie, aj vytvorený správcom, je odmietnutý.
- **Štyri oči.** **Nastavenia › Akcie › Vyžadovať schválenie niekým iným než autorom**: predvolene vypnuté (jediný správca opravuje jedným kliknutím); po zapnutí autor akcie nemôže akciu schváliť.
- **Podpis.** Každá schválená akcia je podpísaná schvaľovacím kľúčom vašej organizácie. Agent overí podpis kľúčom, ktorý má pripnutý, a potom vykoná len to, čo je podpísané: nepodpísaná akcia, chybný podpis alebo akcia určená inému agentovi je odmietnutá s uvedením dôvodu.

Kľúč pripnite v konfigurácii každého agenta (odporúča sa): `signing_key: "<public key in base64>"` v bloku `actions`. Zobrazuje sa pripravený na skopírovanie v **Nastavenia › Akcie**.

Bez `signing_key` agent pripne prvý kľúč, ktorý server oznámi, a uloží ho do svojho priečinka stavu (`actions_signing_key.json`). Agent s pripnutým kľúčom odmietne každú akciu, ktorú tento kľúč nepodpísal. Pri vlastnom hostovaní podpisovanie vyžaduje `HYPHA_SECRET`: bez neho akcie odchádzajú nepodpísané, ako predtým.

## Čo agent prijíma

Akcie sú predvolene **vypnuté**. Na každom hostiteľovi rozhodujete vy:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Žiadny voľný príkaz: len pomenované akcie (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Akciu mimo zoznamu, zakázanú službu alebo vypršanú akciu agent odmietne s uvedením dôvodu.
- Vlastnej služby agenta sa nikdy nedotkne.
- Skript je určený svojím názvom; jeho cesta pochádza z konfigurácie agenta, nikdy zo servera. Spúšťa sa bez argumentov a jeho výstup je obmedzený na 64 KiB.
- Skript sa spustí, len ak ho nikto okrem správcu nemôže nahradiť: v Linuxe je vo vlastníctve používateľa root a ani súbor, ani žiadny priečinok až po `/` nesmie byť zapisovateľný skupinou alebo všetkými; vo Windowse sú súbor aj jeho priečinky zapisovateľné len pre SYSTEM, Administrators alebo TrustedInstaller.
- Vo Windowse `deny_services` predvolene zakazuje aj `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` a `WinRM` a pravidlá sa uplatňujú na skutočný názov služby, aj keď je požadovaná podľa zobrazovaného názvu.
- V kontajneri nie sú akcie nad službami hostiteľa k dispozícii.

Akciu možno tiež navrhnúť ručne, prostredníctvom formulára návrhu (akcia, jednotka alebo skript, dôvod) alebo pomocou [API](/sk/docs/api/). História a čakajúce akcie sú v **Nastavenia › Akcie**.
