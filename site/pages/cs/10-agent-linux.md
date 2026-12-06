---
id: agent-linux
path: /cs/docs/agent-linux/
title: Instalace agenta v Linuxu
nav: Linux
section: Instalace agenta
order: 10
updated: 2026-11-19
description: "Nainstalujte hypha-agent v Linuxu jedním příkazem nebo z balíčků .deb a .rpm; ověření, aktualizace a odinstalace."
lead: Jediný binární soubor bez závislostí pro amd64 a arm64. Běží jako služba systemd a spotřebuje méně než jedno procento jádra.
---
## Požadavky

- Distribuce se systemd na amd64 nebo arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64bitový Raspberry Pi OS…).
- Odchozí přístup HTTPS na `hypha.s33d.fr`, přímo nebo přes proxy. Agent na hostiteli neotevírá žádný port.
- Klíč pro příjem dat: **Nastavení › Klíče API** nebo tlačítko **Vytvořit klíč a vložit jej** na stránce **Nainstalovat agenta**.

## Instalace jedním příkazem

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skript stáhne binární soubor pro vaši architekturu, ověří jeho součet SHA-256, zapíše `/etc/hypha/hypha.yaml` (režim 600), nainstaluje jednotku `hypha-agent.service` a spustí ji. Nepokládá žádné otázky a lze jej spustit opakovaně: stejná verze službu nerestartuje.

Přijímané proměnné:

| Proměnná | Účel |
|---|---|
| `HYPHA_API_KEY` | klíč pro příjem dat, při první instalaci povinný |
| `HYPHA_URL` | cílový server, výchozí `https://hypha.s33d.fr`; při vlastním hostování vaše adresa |
| `HYPHA_TAGS` | štítky přidané ke všemu, co agent odešle: `env:prod,role:web` nebo `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | název hostitele v HYPHA (ve výchozím stavu název systému) |
| `HYPHA_LANG` | Jazyk místního protokolu a příkazového řádku agenta (`en`, `de`, `ja`…), nastavený při vytvoření souboru; příkaz zobrazený v **Nastavení › Instalovat agenta** používá jazyk rozhraní; výchozí je `fr` |
| `HYPHA_FORCE_CONF` | `1` přepíše `api_key` a `url` v existující konfiguraci |
| `HYPHA_TLS_PIN` | vlastní server s certifikátem podepsaným sám sebou nebo interní autoritou: otisk `sha256//…` jeho veřejného klíče, zobrazený v **Nastavení › Nainstalovat agenta**; stahování jej kontrolují a konfigurace jej uchovává (`tls_pin`) |

`HYPHA_TAGS` a `HYPHA_HOSTNAME` se uplatní jen při vytvoření souboru: existující konfigurace se nikdy nepřepisuje, kromě `api_key` a `url` s `HYPHA_FORCE_CONF=1`.

## Instalace z balíčku

Balíčky `.deb` a `.rpm` jsou zveřejněny vedle binárního souboru na adrese [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Balíček nainstaluje ukázkovou konfiguraci. Nastavte `api_key` v `/etc/hypha/hypha.yaml` a poté:

```bash
sudo systemctl start hypha-agent
```

Agenta nainstalovaného z balíčku aktualizuje správce balíčků; instalační skript jej poté odmítne nahradit.

## Ověření

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Hostitel se objeví v části **Infrastruktura** do minuty. **Nastavení › Agenti** ukazuje jeho verzi, stav každého sběrače a poslední chybu.

## Co agent sbírá ve výchozím stavu

- Systémové metriky každých 15 sekund: CPU, paměť, swap, disky, I/O, síť, zátěž, procesy.
- Žurnál systemd (`journalctl`), navazující od posledního úspěšného odeslání.
- Snímek procesů a síťových spojení každou minutu.
- Kontejnery Docker, pokud existuje `/var/run/docker.sock`.
- Inventář hardwaru a softwaru při spuštění a poté každých 6 hodin.
- Selhané jednotky systemd a zpožděné časovače, čekající aktualizace, hodiny, certifikáty, senzory a disky SMART, pokud jsou nástroje přítomny.
- Zjištěný software: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix a další [integrace](/cs/docs/integrations/).

Vše se nastavuje v `/etc/hypha/hypha.yaml` a `/etc/hypha/conf.d/*.yaml`: viz [referenci konfigurace](/cs/docs/configuration/).

## Oprávnění a zátěž

- Agent běží jako `root`, aby mohl číst všechny záznamy a `/proc` každého procesu.
- Jednotka systemd jej zabezpečuje: `/usr`, `/boot` a `/etc` jsou pro něj jen ke čtení, `/home` jen ke čtení, privátní `/tmp`, žádné zvyšování oprávnění; zapisuje pouze do `/var/lib/hypha`.
- Nízká priorita (`Nice=10`, třída I/O idle) a stropy pro případ vymknutí se kontrole: 25 % jednoho jádra, 256 MB paměti.
- Pokud je server nedostupný, odesílaná data čekají ve vyrovnávací paměti na disku (ve výchozím stavu 256 MB) a poté se odešlou znovu.

## Aktualizace

- Skript: spusťte instalační příkaz znovu; službu restartuje jen nová verze.
- Automaticky: s `auto_update: true` agent sleduje cílovou verzi nastavenou v **Nastavení › Agenti** a kontroluje podpis každého binárního souboru. Viz [Flotila a aktualizace](/cs/docs/fleet/).
- Balíček: `apt upgrade` nebo `dnf upgrade` po stažení nového balíčku.

## Odinstalace

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfigurace (`/etc/hypha`) a stav (`/var/lib/hypha`) zůstanou zachovány. Chcete-li smazat vše: `sudo rm -rf /etc/hypha /var/lib/hypha`. Agent nainstalovaný z balíčku se odebere příkazem `apt remove hypha-agent` nebo `dnf remove hypha-agent`.
