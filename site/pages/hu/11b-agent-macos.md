---
id: agent-macos
path: /hu/docs/agent-macos/
title: Az ügynök telepítése macOS-en
nav: macOS
section: Az ügynök telepítése
order: 11
updated: 2026-12-04
description: Telepítsd a hypha-agent programot macOS-en egyetlen paranccsal, launchd démonként; nézd meg, mit gyűjt, ellenőrizd, frissítsd és távolítsd el.
lead: Ugyanaz az ügynök launchd démonként, Apple chipes és Intel processzoros Macekre.
---
## Követelmények

- Apple chipes (arm64) vagy Intel processzoros (amd64) Mac. Rosetta alatt a szkript ekkor is az arm64-es binárist választja.
- Rendszergazdai fiók (`sudo`).
- Kimenő HTTPS a `hypha.s33d.fr` címhez. Az ügynök nem nyit hálózati portot.
- Egy betöltési kulcs: **Beállítások › API-kulcsok**, vagy a **Kulcs létrehozása és beillesztése** gomb az **Ügynök telepítése** oldalon.

## Telepítés egyetlen paranccsal

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

A szkript letölti a binárist, ellenőrzi az SHA-256 összegét, megírja a `/etc/hypha/hypha.yaml` fájlt (600-as módban), telepíti a `fr.s33d.hypha-agent` démont a `/Library/LaunchDaemons` mappába, majd elindítja. A `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` és `HYPHA_TLS_PIN` ugyanúgy működik, mint [Linuxon](/hu/docs/agent-linux/).

| Útvonal | Tartalom |
|---|---|
| `/usr/local/bin/hypha-agent` | a bináris |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | a konfiguráció |
| `/var/lib/hypha` | állapot és küldési puffer |
| `/var/log/hypha-agent.log` | az ügynök naplója, amelyet 10 MB-nál maga forgat |

A `curl` által letöltött bináris nem kap karanténattribútumot: a Gatekeeper nem állítja meg.

## Ellenőrzés

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Mit gyűjt az ügynök macOS-en

- Rendszermetrikák 15 másodpercenként: CPU, memória, swap, kötetek, I/O, hálózat, terhelés, folyamatok, nyitott leírók. A lemezfoglaltságot a `/System/Volumes/Data` köteten olvassa: a macOS által saját magának csatolt kötetek (lezárt rendszer, VM, Preboot…) kimaradnak.
- A folyamatok és a hálózati kapcsolatok pillanatképe percenként.
- Leltár induláskor, majd 6 óránként: modell, sorozatszám, firmware, chip, memória, NVMe- és SATA-lemezek (`system_profiler`), macOS-verzió, Homebrew formulák és caskok, alkalmazások a `/Applications` mappában.
- Függő frissítések: a lista, amelyet a macOS a saját ellenőrzése után megőriz. Az ügynök soha nem kérdezi le az Apple-t.
- launchd démonok: ha egy `/Library/LaunchDaemons` mappában lévő, harmadik féltől származó démon, amelynek futnia kell (`KeepAlive`), két egymást követő olvasáskor is leállt állapotban van, a `launchd.job` ellenőrzés kritikus lesz. A `checks.launchd_jobs` olyan démonokat ad hozzá, amelyek állapotáról minden olvasáskor jelentés készül. Az Apple démonjait nem figyeli.
- A hálózaton figyelő portok (`defense.listeners` ellenőrzés) és az észlelt szoftverek, mint Linuxon.

Amit az ügynök macOS-en nem lát: az egységes naplót (nincs rendszernapló-gyűjtés, és a hitelesítési hibákat sem számolja), a lemezre várakozást (`iowait`), és azt, hogy frissítés után kell-e újraindítás, mert ezt a macOS nem teszi közzé. Távoli műveletek (szolgáltatás újraindítása) launchd esetén nincsenek.

## Frissítés

- Szkript: futtasd újra a telepítőparancsot; csak egy új verzió indítja újra a démont.
- Automatikus: az `auto_update: true` beállítással az ügynök a **Beállítások › Ügynökök** oldalon megadott célverziót követi, ellenőrzi a bináris aláírását, lecseréli, majd kilép; a launchd elindítja az újat. Lásd a [Géppark és frissítések](/hu/docs/fleet/) oldalt.

## Eltávolítás

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

A démon és a bináris törlődik; a konfiguráció, az állapot és a napló megmarad. Mindent törölni így lehet: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
