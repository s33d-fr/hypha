---
id: agent-macos
path: /sk/docs/agent-macos/
title: Inštalácia agenta v macOS
nav: macOS
section: Inštalácia agenta
order: 11
updated: 2026-12-04
description: Nainštalujte hypha-agent v macOS jedným príkazom ako démona launchd; čo zbiera, overenie, aktualizácia a odinštalovanie.
lead: Ten istý agent ako démon launchd, pre Macy s čipom Apple aj s procesorom Intel.
---
## Požiadavky

- Mac s čipom Apple (arm64) alebo Intel (amd64). Pod Rosettou skript aj tak vyberie binárny súbor arm64.
- Účet správcu (`sudo`).
- Odchádzajúce HTTPS na `hypha.s33d.fr`. Agent neotvára žiadny sieťový port.
- Kľúč na príjem údajov: **Nastavenia › Kľúče API** alebo tlačidlo **Vytvoriť kľúč a vložiť ho** na stránke **Nainštalovať agenta**.

## Inštalácia jedným príkazom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skript stiahne binárny súbor, overí jeho súčet SHA-256, zapíše `/etc/hypha/hypha.yaml` (režim 600), nainštaluje démona `fr.s33d.hypha-agent` do `/Library/LaunchDaemons` a potom ho spustí. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` a `HYPHA_TLS_PIN` fungujú rovnako ako v [Linuxe](/sk/docs/agent-linux/).

| Cesta | Obsah |
|---|---|
| `/usr/local/bin/hypha-agent` | binárny súbor |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfigurácia |
| `/var/lib/hypha` | stav a vyrovnávacia pamäť na odosielanie |
| `/var/log/hypha-agent.log` | záznam agenta, ktorý agent sám rotuje pri 10 MB |

Binárny súbor stiahnutý cez `curl` nemá atribút karantény: Gatekeeper ho nezastaví.

## Overenie

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Čo agent zbiera v macOS

- Systémové metriky každých 15 sekúnd: CPU, pamäť, swap, zväzky, I/O, sieť, záťaž, procesy, otvorené deskriptory. Obsadenosť disku sa číta na `/System/Volumes/Data`: zväzky, ktoré si macOS pripája sám pre seba (zapečatený systém, VM, Preboot…), sa vynechávajú.
- Snímka procesov a sieťových spojení každú minútu.
- Inventár pri spustení a potom každých 6 hodín: model, sériové číslo, firmvér, čip, pamäť, disky NVMe a SATA (`system_profiler`), verzia macOS, formuly a casky Homebrew, aplikácie v `/Applications`.
- Čakajúce aktualizácie: zoznam, ktorý si macOS uchováva po vlastnom overení. Agent sa nikdy nepýta Apple.
- Démony launchd: démon tretej strany v `/Library/LaunchDaemons`, ktorý musí stále bežať (`KeepAlive`) a pri dvoch čítaniach po sebe sa nájde zastavený, prepne kontrolu `launchd.job` do kritického stavu. `checks.launchd_jobs` pridáva démony, ktorých stav sa hlási pri každom čítaní. Démony Apple sa nesledujú.
- Porty počúvajúce v sieti (kontrola `defense.listeners`) a zistený softvér, rovnako ako v Linuxe.

Čo agent v macOS nevidí: zjednotený záznam (žiadny zber systémových záznamov, žiadne počítanie zlyhaní overenia), čakanie na disk (`iowait`) a potrebu reštartu po aktualizácii, ktorú macOS nezverejňuje. Vzdialené akcie (reštart služby) pre launchd neexistujú.

## Aktualizácia

- Skript: spustite inštalačný príkaz znova; démona reštartuje len nová verzia.
- Automaticky: s `auto_update: true` agent sleduje cieľovú verziu nastavenú v **Nastavenia › Agenti**, overí podpis binárneho súboru, nahradí ho a ukončí sa; launchd spustí nový. Pozrite [Flotila a aktualizácie](/sk/docs/fleet/).

## Odinštalovanie

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Démon a binárny súbor sa odstránia; konfigurácia, stav a záznam zostanú. Ak chcete zmazať všetko: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
