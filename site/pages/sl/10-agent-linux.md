---
id: agent-linux
path: /sl/docs/agent-linux/
title: Namestitev agenta v Linuxu
nav: Linux
section: Namestitev agenta
order: 10
updated: 2026-11-19
description: Namestite hypha-agent v Linuxu z enim ukazom ali iz paketov .deb in .rpm; preverjanje, posodobitev in odstranitev.
lead: En sam izvedljivi program brez odvisnosti, za amd64 in arm64. Teče kot storitev systemd in porabi manj kot odstotek enega jedra.
---
## Zahteve

- Distribucija s systemd, na amd64 ali arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bitni Raspberry Pi OS …).
- Odhodni dostop HTTPS do `hypha.s33d.fr`, neposredno ali prek posredniškega strežnika. Agent na gostitelju ne odpre nobenih vrat.
- Ključ za zajem: **Nastavitve › Ključi API** ali gumb **Ustvari ključ in ga vstavi** na strani **Namestite agenta**.

## Namestitev z enim ukazom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skripta prenese izvedljivo datoteko za vašo arhitekturo, preveri njeno vsoto SHA-256, zapiše `/etc/hypha/hypha.yaml` (način 600), namesti enoto `hypha-agent.service` in jo zažene. Ne postavlja vprašanj in jo lahko zaženete znova: ista različica storitve ne zažene ponovno.

Sprejete spremenljivke:

| Spremenljivka | Namen |
|---|---|
| `HYPHA_API_KEY` | ključ za zajem, obvezen ob prvi namestitvi |
| `HYPHA_URL` | ciljni strežnik, privzeto `https://hypha.s33d.fr`; vaš lasten naslov pri lastnem gostovanju |
| `HYPHA_TAGS` | oznake, dodane vsemu, kar agent pošlje: `env:prod,role:web` ali `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | ime gostitelja v HYPHA (privzeto sistemsko ime) |
| `HYPHA_LANG` | Jezik lokalnega dnevnika in ukazne vrstice agenta (`en`, `de`, `ja`…), določen ob ustvarjanju datoteke; ukaz, prikazan v **Nastavitve › Namestitev agenta**, uporablja jezik vmesnika; privzeto `fr` |
| `HYPHA_FORCE_CONF` | `1` prepiše `api_key` in `url` v obstoječi konfiguraciji |
| `HYPHA_TLS_PIN` | lastni strežnik s samopodpisanim potrdilom ali potrdilom notranjega overitelja: prstni odtis `sha256//…` njegovega javnega ključa, prikazan v **Nastavitve › Namestite agenta**; prenosi ga preverjajo, konfiguracija pa ga ohrani (`tls_pin`) |

`HYPHA_TAGS` in `HYPHA_HOSTNAME` veljata le ob ustvarjanju datoteke: obstoječa konfiguracija se nikoli ne prepiše, razen `api_key` in `url` z `HYPHA_FORCE_CONF=1`.

## Namestitev iz paketa

Paketa `.deb` in `.rpm` sta objavljena ob izvedljivi datoteki, pod [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Paket namesti vzorčno konfiguracijo. Nastavite `api_key` v `/etc/hypha/hypha.yaml`, nato:

```bash
sudo systemctl start hypha-agent
```

Agenta, nameščenega iz paketa, posodablja upravitelj paketov; namestitvena skripta ga nato noče nadomestiti.

## Preverjanje

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Gostitelj se v minuti pojavi v razdelku **Infrastruktura**. **Nastavitve › Agenti** prikaže njegovo različico, stanje vsakega zbiralnika in zadnjo napako.

## Kaj agent privzeto zbira

- Sistemske metrike vsakih 15 sekund: CPU, pomnilnik, swap, diski, V/I, omrežje, obremenitev, procesi.
- Dnevnik systemd (`journalctl`), nadaljevan od zadnjega uspešnega pošiljanja.
- Posnetek procesov in omrežnih povezav vsako minuto.
- Vsebniki Docker, če obstaja `/var/run/docker.sock`.
- Popis strojne in programske opreme ob zagonu, nato vsakih 6 ur.
- Enote systemd v okvari in zamujeni časovniki, čakajoče posodobitve, ura, potrdila, senzorji in diski SMART, kadar so orodja prisotna.
- Zaznana programska oprema: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix in druge [integracije](/sl/docs/integrations/).

Vse se nastavi v `/etc/hypha/hypha.yaml` in `/etc/hypha/conf.d/*.yaml`: glejte [referenco konfiguracije](/sl/docs/configuration/).

## Pravice in poraba

- Agent teče kot `root`, da prebere vse dnevnike in `/proc` vsakega procesa.
- Enota systemd ga utrdi: `/usr`, `/boot` in `/etc` so zanj samo za branje, `/home` samo za branje, zasebni `/tmp`, brez stopnjevanja pravic; piše le pod `/var/lib/hypha`.
- Nizka prioriteta (`Nice=10`, razred V/I v mirovanju) in omejitve za primer divjanja: 25 % enega jedra, 256 MB pomnilnika.
- Če strežnik ni dosegljiv, pošiljke čakajo v medpomnilniku na disku (privzeto 256 MB), nato se pošljejo znova.

## Posodobitev

- Skripta: znova zaženite namestitveni ukaz; storitev ponovno zažene le nova različica.
- Samodejno: z `auto_update: true` agent sledi ciljni različici, določeni v **Nastavitve › Agenti**, in preveri podpis vsake izvedljive datoteke. Glejte [Flota in posodobitve](/sl/docs/fleet/).
- Paket: `apt upgrade` ali `dnf upgrade` po prenosu novega paketa.

## Odstranitev

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfiguracija (`/etc/hypha`) in stanje (`/var/lib/hypha`) ostaneta. Za izbris vsega: `sudo rm -rf /etc/hypha /var/lib/hypha`. Agenta, nameščenega iz paketa, odstranite z `apt remove hypha-agent` ali `dnf remove hypha-agent`.
