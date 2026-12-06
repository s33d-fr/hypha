---
id: agent-macos
path: /cs/docs/agent-macos/
title: Instalace agenta v macOS
nav: macOS
section: Instalace agenta
order: 11
updated: 2026-12-04
description: Nainstalujte hypha-agent v macOS jedním příkazem jako démona launchd; co sbírá, ověření, aktualizace a odinstalace.
lead: Tentýž agent jako démon launchd, pro Macy s čipem Apple i s procesorem Intel.
---
## Požadavky

- Mac s čipem Apple (arm64) nebo Intel (amd64). Pod Rosettou skript přesto vybere binární soubor arm64.
- Účet správce (`sudo`).
- Odchozí HTTPS na `hypha.s33d.fr`. Agent neotevírá žádný síťový port.
- Klíč pro příjem dat: **Nastavení › Klíče API** nebo tlačítko **Vytvořit klíč a vložit jej** na stránce **Nainstalovat agenta**.

## Instalace jedním příkazem

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skript stáhne binární soubor, ověří jeho součet SHA-256, zapíše `/etc/hypha/hypha.yaml` (režim 600), nainstaluje démona `fr.s33d.hypha-agent` do `/Library/LaunchDaemons` a poté ho spustí. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` a `HYPHA_TLS_PIN` fungují stejně jako v [Linuxu](/cs/docs/agent-linux/).

| Cesta | Obsah |
|---|---|
| `/usr/local/bin/hypha-agent` | binární soubor |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfigurace |
| `/var/lib/hypha` | stav a vyrovnávací paměť pro odesílání |
| `/var/log/hypha-agent.log` | záznam agenta, který agent sám rotuje při 10 MB |

Binární soubor stažený přes `curl` nemá atribut karantény: Gatekeeper ho nezastaví.

## Ověření

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Co agent sbírá v macOS

- Systémové metriky každých 15 sekund: CPU, paměť, swap, svazky, I/O, síť, zátěž, procesy, otevřené deskriptory. Obsazení disku se čte na `/System/Volumes/Data`: svazky, které si macOS připojuje sám pro sebe (zapečetěný systém, VM, Preboot…), se vynechávají.
- Snímek procesů a síťových spojení každou minutu.
- Inventář při spuštění a poté každých 6 hodin: model, sériové číslo, firmware, čip, paměť, disky NVMe a SATA (`system_profiler`), verze macOS, formule a casky Homebrew, aplikace v `/Applications`.
- Čekající aktualizace: seznam, který si macOS uchovává po vlastním ověření. Agent se nikdy nedotazuje Apple.
- Démoni launchd: démon třetí strany v `/Library/LaunchDaemons`, který musí stále běžet (`KeepAlive`) a při dvou čteních po sobě je nalezen zastavený, přepne kontrolu `launchd.job` do kritického stavu. `checks.launchd_jobs` přidává démony, jejichž stav se hlásí při každém čtení. Démoni Apple se nesledují.
- Porty naslouchající v síti (kontrola `defense.listeners`) a zjištěný software, stejně jako v Linuxu.

Co agent v macOS nevidí: sjednocený záznam (žádný sběr systémových záznamů, žádné počítání selhání ověření), čekání na disk (`iowait`) a potřebu restartu po aktualizaci, kterou macOS nezveřejňuje. Vzdálené akce (restart služby) pro launchd neexistují.

## Aktualizace

- Skript: spusťte instalační příkaz znovu; démona restartuje jen nová verze.
- Automaticky: s `auto_update: true` agent sleduje cílovou verzi nastavenou v **Nastavení › Agenti**, ověří podpis binárního souboru, nahradí ho a ukončí se; launchd spustí nový. Viz [Flotila a aktualizace](/cs/docs/fleet/).

## Odinstalace

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Démon a binární soubor se odstraní; konfigurace, stav a záznam zůstanou. Chcete-li smazat vše: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
