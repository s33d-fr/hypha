---
id: agent-linux
path: /sk/docs/agent-linux/
title: Inštalácia agenta v Linuxe
nav: Linux
section: Inštalácia agenta
order: 10
updated: 2026-11-19
description: "Nainštalujte hypha-agent v Linuxe jedným príkazom alebo z balíčkov .deb a .rpm; overenie, aktualizácia a odinštalovanie."
lead: Jediný binárny súbor bez závislostí pre amd64 a arm64. Beží ako služba systemd a spotrebuje menej ako jedno percento jadra.
---
## Požiadavky

- Distribúcia so systemd na amd64 alebo arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bitový Raspberry Pi OS…).
- Odchádzajúci prístup HTTPS na `hypha.s33d.fr`, priamo alebo cez proxy. Agent na hostiteľovi neotvára žiadny port.
- Kľúč na príjem údajov: **Nastavenia › Kľúče API** alebo tlačidlo **Vytvoriť kľúč a vložiť ho** na stránke **Nainštalovať agenta**.

## Inštalácia jedným príkazom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skript stiahne binárny súbor pre vašu architektúru, overí jeho súčet SHA-256, zapíše `/etc/hypha/hypha.yaml` (režim 600), nainštaluje jednotku `hypha-agent.service` a spustí ju. Nekladie žiadne otázky a dá sa spustiť opakovane: rovnaká verzia službu nereštartuje.

Prijímané premenné:

| Premenná | Účel |
|---|---|
| `HYPHA_API_KEY` | kľúč na príjem údajov, pri prvej inštalácii povinný |
| `HYPHA_URL` | cieľový server, predvolene `https://hypha.s33d.fr`; pri vlastnom hostovaní vaša adresa |
| `HYPHA_TAGS` | štítky pridané ku všetkému, čo agent odošle: `env:prod,role:web` alebo `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | názov hostiteľa v HYPHA (predvolene názov systému) |
| `HYPHA_LANG` | Jazyk miestneho denníka a príkazového riadka agenta (`en`, `de`, `ja`…), nastavený pri vytvorení súboru; príkaz zobrazený v **Nastavenia › Inštalovať agenta** používa jazyk rozhrania; predvolene `fr` |
| `HYPHA_FORCE_CONF` | `1` prepíše `api_key` a `url` v existujúcej konfigurácii |
| `HYPHA_TLS_PIN` | vlastný server s certifikátom podpísaným samým sebou alebo internou autoritou: odtlačok `sha256//…` jeho verejného kľúča, zobrazený v **Nastavenia › Nainštalovať agenta**; sťahovania ho kontrolujú a konfigurácia ho uchováva (`tls_pin`) |

`HYPHA_TAGS` a `HYPHA_HOSTNAME` sa uplatnia len pri vytvorení súboru: existujúca konfigurácia sa nikdy neprepisuje, okrem `api_key` a `url` s `HYPHA_FORCE_CONF=1`.

## Inštalácia z balíčka

Balíčky `.deb` a `.rpm` sú zverejnené vedľa binárneho súboru na adrese [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Balíček nainštaluje ukážkovú konfiguráciu. Nastavte `api_key` v `/etc/hypha/hypha.yaml` a potom:

```bash
sudo systemctl start hypha-agent
```

Agenta nainštalovaného z balíčka aktualizuje správca balíčkov; inštalačný skript ho potom odmietne nahradiť.

## Overenie

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Hostiteľ sa objaví v časti **Infraštruktúra** do minúty. **Nastavenia › Agenti** ukazuje jeho verziu, stav každého zberača a poslednú chybu.

## Čo agent zbiera predvolene

- Systémové metriky každých 15 sekúnd: CPU, pamäť, swap, disky, I/O, sieť, záťaž, procesy.
- Žurnál systemd (`journalctl`), nadväzujúci od posledného úspešného odoslania.
- Snímka procesov a sieťových spojení každú minútu.
- Kontajnery Docker, ak existuje `/var/run/docker.sock`.
- Inventár hardvéru a softvéru pri spustení a potom každých 6 hodín.
- Zlyhané jednotky systemd a oneskorené časovače, čakajúce aktualizácie, hodiny, certifikáty, senzory a disky SMART, ak sú nástroje prítomné.
- Zistený softvér: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix a ďalšie [integrácie](/sk/docs/integrations/).

Všetko sa nastavuje v `/etc/hypha/hypha.yaml` a `/etc/hypha/conf.d/*.yaml`: pozrite [referenciu konfigurácie](/sk/docs/configuration/).

## Oprávnenia a záťaž

- Agent beží ako `root`, aby mohol čítať všetky záznamy a `/proc` každého procesu.
- Jednotka systemd ho zabezpečuje: `/usr`, `/boot` a `/etc` sú pre neho len na čítanie, `/home` len na čítanie, súkromný `/tmp`, žiadne zvyšovanie oprávnení; zapisuje iba do `/var/lib/hypha`.
- Nízka priorita (`Nice=10`, trieda I/O idle) a stropy pre prípad vymknutia sa spod kontroly: 25 % jedného jadra, 256 MB pamäte.
- Ak je server nedostupný, odosielané údaje čakajú vo vyrovnávacej pamäti na disku (predvolene 256 MB) a potom sa odošlú znova.

## Aktualizácia

- Skript: spustite inštalačný príkaz znova; službu reštartuje len nová verzia.
- Automaticky: s `auto_update: true` agent sleduje cieľovú verziu nastavenú v **Nastavenia › Agenti** a kontroluje podpis každého binárneho súboru. Pozrite [Flotila a aktualizácie](/sk/docs/fleet/).
- Balíček: `apt upgrade` alebo `dnf upgrade` po stiahnutí nového balíčka.

## Odinštalovanie

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfigurácia (`/etc/hypha`) a stav (`/var/lib/hypha`) zostanú zachované. Ak chcete zmazať všetko: `sudo rm -rf /etc/hypha /var/lib/hypha`. Agent nainštalovaný z balíčka sa odstráni príkazom `apt remove hypha-agent` alebo `dnf remove hypha-agent`.
