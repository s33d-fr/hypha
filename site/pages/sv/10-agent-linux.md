---
id: agent-linux
path: /sv/docs/agent-linux/
title: Installera agenten på Linux
nav: Linux
section: Installera agenten
order: 10
updated: 2026-11-19
description: Installera hypha-agent på Linux med ett enda kommando eller från paketen .deb och .rpm; kontrollera, uppdatera och avinstallera den.
lead: En enda binärfil utan beroenden, för amd64 och arm64. Den körs som en systemd-tjänst och använder mindre än en procent av en kärna.
---
## Krav

- En distribution med systemd, på amd64 eller arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bitars Raspberry Pi OS…).
- Utgående HTTPS-åtkomst till `hypha.s33d.fr`, direkt eller via en proxy. Agenten öppnar ingen port på värden.
- En inmatningsnyckel: **Inställningar › API-nycklar**, eller knappen **Skapa en nyckel och lägg in den** på sidan **Installera agenten**.

## Installera med ett kommando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skriptet laddar ned binärfilen för din arkitektur, kontrollerar dess SHA-256-summa, skriver `/etc/hypha/hypha.yaml` (läge 600), installerar enheten `hypha-agent.service` och startar den. Det ställer inga frågor och kan köras igen: samma version startar inte om tjänsten.

Variabler som accepteras:

| Variabel | Syfte |
|---|---|
| `HYPHA_API_KEY` | inmatningsnyckel, krävs vid första installationen |
| `HYPHA_URL` | målserver, som standard `https://hypha.s33d.fr`; din egen adress vid egen drift |
| `HYPHA_TAGS` | taggar som läggs till på allt agenten skickar: `env:prod,role:web` eller `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | värdnamn i HYPHA (systemets namn som standard) |
| `HYPHA_LANG` | Språk för den lokala loggen och agentens kommandorad (`en`, `de`, `ja`…), skrivs vid filskapandet; kommandot som visas i **Inställningar › Installera agenten** använder gränssnittspråket; `fr` som standard |
| `HYPHA_FORCE_CONF` | `1` skriver om `api_key` och `url` i en befintlig konfiguration |
| `HYPHA_TLS_PIN` | egendriftad server med ett självsignerat certifikat eller ett certifikat från en intern utfärdare: fingeravtrycket `sha256//…` av dess publika nyckel, som visas i **Inställningar › Installera agenten**; nedladdningarna kontrollerar det och konfigurationen behåller det (`tls_pin`) |

`HYPHA_TAGS` och `HYPHA_HOSTNAME` gäller bara när filen skapas: en befintlig konfiguration skrivs aldrig om, utom `api_key` och `url` med `HYPHA_FORCE_CONF=1`.

## Installera från ett paket

Paketen `.deb` och `.rpm` publiceras bredvid binärfilen, under [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Paketet installerar exempelkonfigurationen. Ange `api_key` i `/etc/hypha/hypha.yaml` och kör sedan:

```bash
sudo systemctl start hypha-agent
```

En agent som installerats från ett paket uppdateras av pakethanteraren; installationsskriptet vägrar då att ersätta den.

## Kontrollera

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Värden visas under **Infrastruktur** inom en minut. **Inställningar › Agenter** visar dess version, tillståndet för varje insamlare och det senaste felet.

## Vad agenten samlar in som standard

- Systemmätvärden var 15:e sekund: CPU, minne, swap, diskar, I/O, nätverk, belastning, processer.
- Systemd-journalen (`journalctl`), som återupptas efter den senaste lyckade sändningen.
- En ögonblicksbild av processer och nätverksanslutningar varje minut.
- Docker-containrar om `/var/run/docker.sock` finns.
- Inventering av maskin- och programvara vid start och sedan var 6:e timme.
- Misslyckade systemd-enheter och försenade timers, väntande uppdateringar, klocka, certifikat, sensorer och SMART-diskar när verktygen finns.
- Upptäckt programvara: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix och de andra [integrationerna](/sv/docs/integrations/).

Allt ställs in i `/etc/hypha/hypha.yaml` och `/etc/hypha/conf.d/*.yaml`: se [konfigurationsreferensen](/sv/docs/configuration/).

## Behörigheter och resursavtryck

- Agenten körs som `root` för att läsa varje logg och varje process `/proc`.
- Systemd-enheten härdar den: `/usr`, `/boot` och `/etc` är skrivskyddade för den, `/home` skrivskyddad, en privat `/tmp`, ingen behörighetseskalering; den skriver bara under `/var/lib/hypha`.
- Låg prioritet (`Nice=10`, I/O-klassen idle) och tak ifall den skenar: 25 % av en kärna, 256 MB minne.
- Om servern inte kan nås väntar sändningarna i en buffert på disk (256 MB som standard) och skickas sedan igen.

## Uppdatera

- Skript: kör installationskommandot igen; bara en ny version startar om tjänsten.
- Automatiskt: med `auto_update: true` följer agenten målversionen som anges i **Inställningar › Agenter** och kontrollerar signaturen på varje binärfil. Se [Serverpark och uppdateringar](/sv/docs/fleet/).
- Paket: `apt upgrade` eller `dnf upgrade` efter att du har laddat ned det nya paketet.

## Avinstallera

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfigurationen (`/etc/hypha`) och tillståndet (`/var/lib/hypha`) behålls. För att radera allt: `sudo rm -rf /etc/hypha /var/lib/hypha`. En agent som installerats från ett paket tas bort med `apt remove hypha-agent` eller `dnf remove hypha-agent`.
