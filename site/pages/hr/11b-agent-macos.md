---
id: agent-macos
path: /hr/docs/agent-macos/
title: Instalacija agenta na macOS-u
nav: macOS
section: Instalacija agenta
order: 11
updated: 2026-12-04
description: Instalirajte hypha-agent na macOS-u jednom naredbom, kao launchd daemon; što prikuplja, provjera, ažuriranje i uklanjanje.
lead: Isti agent, kao launchd daemon, za Mac računala s Apple čipom i s Intelovim procesorom.
---
## Zahtjevi

- Mac s Apple čipom (arm64) ili Intelovim procesorom (amd64). Pod Rosettom skripta ipak bira izvršnu datoteku za arm64.
- Administratorski račun (`sudo`).
- Odlazni HTTPS prema `hypha.s33d.fr`. Agent ne otvara nijedan mrežni port.
- Ključ za unos: **Postavke › API ključevi** ili gumb **Stvori ključ i umetni ga** na stranici **Instalirajte agenta**.

## Instalacija jednom naredbom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skripta preuzima izvršnu datoteku, provjerava njezin SHA-256 zbroj, zapisuje `/etc/hypha/hypha.yaml` (način 600), instalira daemon `fr.s33d.hypha-agent` u `/Library/LaunchDaemons`, a zatim ga pokreće. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` i `HYPHA_TLS_PIN` rade kao na [Linuxu](/hr/docs/agent-linux/).

| Putanja | Sadržaj |
|---|---|
| `/usr/local/bin/hypha-agent` | izvršna datoteka |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfiguracija |
| `/var/lib/hypha` | stanje i međuspremnik za slanje |
| `/var/log/hypha-agent.log` | dnevnik agenta, koji ga sam rotira pri 10 MB |

Izvršna datoteka preuzeta s `curl` nema atribut karantene: Gatekeeper je ne zaustavlja.

## Provjera

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Što agent prikuplja na macOS-u

- Sistemske metrike svakih 15 sekundi: CPU, memorija, swap, volumeni, I/O, mreža, opterećenje, procesi, otvoreni deskriptori. Zauzeće diska čita se na `/System/Volumes/Data`: volumeni koje macOS montira za sebe (zapečaćeni sustav, VM, Preboot…) izostavljaju se.
- Snimka procesa i mrežnih veza svake minute.
- Popis pri pokretanju, zatim svakih 6 sati: model, serijski broj, firmver, čip, memorija, NVMe i SATA diskovi (`system_profiler`), verzija macOS-a, Homebrew formule i caskovi, aplikacije u `/Applications`.
- Ažuriranja na čekanju: popis koji macOS čuva nakon vlastite provjere. Agent nikad ne šalje upite Appleu.
- launchd daemoni: daemon treće strane u `/Library/LaunchDaemons` koji mora stalno raditi (`KeepAlive`), a pri dva uzastopna čitanja nađe se zaustavljen, stavlja provjeru `launchd.job` u kritično stanje. `checks.launchd_jobs` dodaje daemone čije se stanje javlja pri svakom čitanju. Appleovi daemoni ne nadziru se.
- Portovi koji osluškuju na mreži (provjera `defense.listeners`) i otkriveni softver, kao na Linuxu.

Što agent ne vidi na macOS-u: objedinjeni dnevnik (nema prikupljanja dnevnika sustava ni brojanja neuspjelih autentifikacija), čekanje na disk (`iowait`) i potrebu za ponovnim pokretanjem nakon ažuriranja, koju macOS ne objavljuje. Radnje na daljinu (ponovno pokretanje servisa) ne postoje za launchd.

## Ažuriranje

- Skripta: ponovno pokrenite instalacijsku naredbu; daemon ponovno pokreće samo nova verzija.
- Automatski: s `auto_update: true` agent prati ciljnu verziju zadanu u **Postavke › Agenti**, provjerava potpis izvršne datoteke, zamjenjuje je i izlazi; launchd pokreće novu. Pogledajte [Flota i ažuriranja](/hr/docs/fleet/).

## Uklanjanje

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Daemon i izvršna datoteka uklanjaju se; konfiguracija, stanje i dnevnik ostaju. Za brisanje svega: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
