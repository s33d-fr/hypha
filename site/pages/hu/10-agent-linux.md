---
id: agent-linux
path: /hu/docs/agent-linux/
title: Az ügynök telepítése Linuxon
nav: Linux
section: Az ügynök telepítése
order: 10
updated: 2026-11-19
description: Telepítsd a hypha-agent programot Linuxon egyetlen paranccsal vagy .deb és .rpm csomagokból; ellenőrizd, frissítsd és távolítsd el.
lead: Egyetlen, függőségek nélküli bináris amd64 és arm64 architektúrára. systemd-szolgáltatásként fut, és egy mag kevesebb mint egy százalékát használja.
---
## Követelmények

- systemd-s disztribúció amd64 vagy arm64 architektúrán (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64 bites Raspberry Pi OS…).
- Kimenő HTTPS-hozzáférés a `hypha.s33d.fr` címhez, közvetlenül vagy proxyn keresztül. Az ügynök nem nyit portot a gazdagépen.
- Egy betöltési kulcs: **Beállítások › API-kulcsok**, vagy a **Kulcs létrehozása és beillesztése** gomb az **Ügynök telepítése** oldalon.

## Telepítés egyetlen paranccsal

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

A szkript letölti a te architektúrádhoz való binárist, ellenőrzi az SHA-256 összegét, megírja a `/etc/hypha/hypha.yaml` fájlt (600-as módban), telepíti a `hypha-agent.service` egységet, és elindítja. Nem tesz fel kérdést, és újra futtatható: ugyanaz a verzió nem indítja újra a szolgáltatást.

Elfogadott változók:

| Változó | Szerep |
|---|---|
| `HYPHA_API_KEY` | betöltési kulcs, az első telepítéskor kötelező |
| `HYPHA_URL` | célszerver, alapértelmezés szerint `https://hypha.s33d.fr`; saját üzemeltetésnél a saját címed |
| `HYPHA_TAGS` | az ügynök által küldött mindenhez hozzáadott címkék: `env:prod,role:web` vagy `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | a gazdagép neve a HYPHA-ban (alapértelmezés szerint a rendszer neve) |
| `HYPHA_LANG` | A helyi napló és az ügynök parancssorának nyelve (`en`, `de`, `ja`…), a fájl létrehozakor beállítva; a **Beállítások › Ügynök telepítése** menüpontban megjelenített parancs a felület nyelvét használja; alapértelmezés szerint `fr` |
| `HYPHA_FORCE_CONF` | az `1` érték felülírja az `api_key` és az `url` értékét egy meglévő konfigurációban |
| `HYPHA_TLS_PIN` | saját üzemeltetésű szerver önaláírt vagy belső hitelesítésszolgáltatótól származó tanúsítvánnyal: a nyilvános kulcs `sha256//…` ujjlenyomata, amelyet a **Beállítások › Ügynök telepítése** oldal mutat; a letöltések ellenőrzik, a konfiguráció pedig megőrzi (`tls_pin`) |

A `HYPHA_TAGS` és a `HYPHA_HOSTNAME` csak a fájl létrehozásakor érvényes: egy meglévő konfigurációt soha nem ír felül a rendszer, kivéve az `api_key` és az `url` értékét a `HYPHA_FORCE_CONF=1` beállítással.

## Telepítés csomagból

A `.deb` és `.rpm` csomagok a bináris mellett jelennek meg, a [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS) címen:

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

A csomag a mintakonfigurációt telepíti. Állítsd be az `api_key` értékét a `/etc/hypha/hypha.yaml` fájlban, majd:

```bash
sudo systemctl start hypha-agent
```

A csomagból telepített ügynököt a csomagkezelő frissíti; a telepítőszkript ilyenkor nem hajlandó lecserélni.

## Ellenőrzés

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

A gazdagép egy percen belül megjelenik az **Infrastruktúra** oldalon. A **Beállítások › Ügynökök** oldal megmutatja a verzióját, az egyes gyűjtők állapotát és az utolsó hibát.

## Mit gyűjt az ügynök alapértelmezés szerint

- Rendszermetrikák 15 másodpercenként: CPU, memória, swap, lemezek, I/O, hálózat, terhelés, folyamatok.
- A systemd-napló (`journalctl`), az utolsó sikeres küldés utáni ponttól folytatva.
- A folyamatok és a hálózati kapcsolatok pillanatképe percenként.
- Docker-konténerek, ha létezik a `/var/run/docker.sock`.
- Hardver- és szoftverleltár induláskor, majd 6 óránként.
- Hibás systemd-egységek és késő időzítők, függőben lévő frissítések, óra, tanúsítványok, szenzorok és SMART-lemezek, ha az eszközök jelen vannak.
- Felismert szoftverek: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix és a többi [integráció](/hu/docs/integrations/).

Minden a `/etc/hypha/hypha.yaml` és az `/etc/hypha/conf.d/*.yaml` fájlokban állítható: lásd a [konfigurációs referenciát](/hu/docs/configuration/).

## Jogosultságok és erőforrás-igény

- Az ügynök `root` felhasználóként fut, hogy minden naplót és minden folyamat `/proc` könyvtárát olvasni tudja.
- A systemd-egység megerősíti: a `/usr`, a `/boot` és az `/etc` csak olvasható számára, a `/home` csak olvasható, a `/tmp` privát, nincs jogosultság-emelés; csak a `/var/lib/hypha` alá ír.
- Alacsony prioritás (`Nice=10`, üresjárati I/O-osztály) és korlátok elszabadulás esetére: egy mag 25%-a, 256 MB memória.
- Ha a szerver nem érhető el, a küldések lemezpufferben várakoznak (alapértelmezés szerint 256 MB), majd újra elmennek.

## Frissítés

- Szkript: futtasd újra a telepítőparancsot; csak egy új verzió indítja újra a szolgáltatást.
- Automatikus: az `auto_update: true` beállítással az ügynök a **Beállítások › Ügynökök** oldalon megadott célverziót követi, és minden binárisnál ellenőrzi az aláírást. Lásd a [Géppark és frissítések](/hu/docs/fleet/) oldalt.
- Csomag: `apt upgrade` vagy `dnf upgrade` az új csomag letöltése után.

## Eltávolítás

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

A konfiguráció (`/etc/hypha`) és az állapot (`/var/lib/hypha`) megmarad. Mindent törölni így lehet: `sudo rm -rf /etc/hypha /var/lib/hypha`. A csomagból telepített ügynököt az `apt remove hypha-agent` vagy a `dnf remove hypha-agent` paranccsal távolíthatod el.
