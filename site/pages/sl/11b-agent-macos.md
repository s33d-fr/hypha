---
id: agent-macos
path: /sl/docs/agent-macos/
title: Namestitev agenta v macOS
nav: macOS
section: Namestitev agenta
order: 11
updated: 2026-12-04
description: Namestite hypha-agent v macOS z enim ukazom kot demona launchd; kaj zbira, preverjanje, posodobitev in odstranitev.
lead: Isti agent kot demon launchd, za računalnike Mac s čipom Apple in s procesorjem Intel.
---
## Zahteve

- Mac s čipom Apple (arm64) ali Intel (amd64). Pod Rosetto skripta vseeno izbere izvedljivo datoteko za arm64.
- Skrbniški račun (`sudo`).
- Odhodni HTTPS do `hypha.s33d.fr`. Agent ne odpre nobenih omrežnih vrat.
- Ključ za zajem: **Nastavitve › Ključi API** ali gumb **Ustvari ključ in ga vstavi** na strani **Namestite agenta**.

## Namestitev z enim ukazom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skripta prenese izvedljivo datoteko, preveri njeno vsoto SHA-256, zapiše `/etc/hypha/hypha.yaml` (način 600), namesti demona `fr.s33d.hypha-agent` v `/Library/LaunchDaemons` in ga nato zažene. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` in `HYPHA_TLS_PIN` delujejo kot v [Linuxu](/sl/docs/agent-linux/).

| Pot | Vsebina |
|---|---|
| `/usr/local/bin/hypha-agent` | izvedljiva datoteka |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfiguracija |
| `/var/lib/hypha` | stanje in medpomnilnik za pošiljanje |
| `/var/log/hypha-agent.log` | dnevnik agenta, ki ga agent sam rotira pri 10 MB |

Izvedljiva datoteka, prenesena s `curl`, nima atributa karantene: Gatekeeper je ne ustavi.

## Preverjanje

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Kaj agent zbira v macOS

- Sistemske metrike vsakih 15 sekund: CPU, pomnilnik, swap, nosilci, V/I, omrežje, obremenitev, procesi, odprti deskriptorji. Zasedenost diska se bere na `/System/Volumes/Data`: nosilci, ki jih macOS priklopi zase (zapečateni sistem, VM, Preboot…), so izpuščeni.
- Posnetek procesov in omrežnih povezav vsako minuto.
- Popis ob zagonu, nato vsakih 6 ur: model, serijska številka, vdelana programska oprema, čip, pomnilnik, diski NVMe in SATA (`system_profiler`), različica macOS, formule in caski Homebrew, aplikacije v `/Applications`.
- Čakajoče posodobitve: seznam, ki ga macOS hrani po lastnem preverjanju. Agent nikoli ne poizveduje pri Applu.
- Demoni launchd: demon tretje osebe v `/Library/LaunchDaemons`, ki mora ves čas teči (`KeepAlive`) in je pri dveh zaporednih branjih najden ustavljen, postavi preverjanje `launchd.job` v kritično stanje. `checks.launchd_jobs` doda demone, katerih stanje se sporoča ob vsakem branju. Demoni Apple niso nadzorovani.
- Vrata, ki poslušajo v omrežju (preverjanje `defense.listeners`), in zaznana programska oprema, kot v Linuxu.

Česa agent v macOS ne vidi: poenotenega dnevnika (ni zbiranja sistemskih dnevnikov ne štetja neuspešnih overitev), čakanja na disk (`iowait`) in potrebe po ponovnem zagonu po posodobitvi, ki je macOS ne objavlja. Oddaljenih dejanj (ponovni zagon storitve) za launchd ni.

## Posodobitev

- Skripta: znova zaženite namestitveni ukaz; demona ponovno zažene le nova različica.
- Samodejno: z `auto_update: true` agent sledi ciljni različici, določeni v **Nastavitve › Agenti**, preveri podpis izvedljive datoteke, jo zamenja in se ustavi; launchd zažene novo. Glejte [Flota in posodobitve](/sl/docs/fleet/).

## Odstranitev

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Demon in izvedljiva datoteka sta odstranjena; konfiguracija, stanje in dnevnik ostanejo. Za izbris vsega: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
