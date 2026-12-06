---
id: agent-linux
path: /ro/docs/agent-linux/
title: Instalarea agentului pe Linux
nav: Linux
section: Instalarea agentului
order: 10
updated: 2026-11-19
description: Instalează hypha-agent pe Linux cu o singură comandă sau din pachete .deb și .rpm; verifică-l, actualizează-l și dezinstalează-l.
lead: Un singur binar fără dependențe, pentru amd64 și arm64. Rulează ca serviciu systemd și folosește mai puțin de un procent dintr-un nucleu.
---
## Cerințe

- O distribuție cu systemd, pe amd64 sau arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, Raspberry Pi OS pe 64 de biți…).
- Acces HTTPS de ieșire către `hypha.s33d.fr`, direct sau printr-un proxy. Agentul nu deschide niciun port pe gazdă.
- O cheie de ingestie: **Setări › Chei API** sau butonul **Creează o cheie și inserează-o** de pe pagina **Instalează agentul**.

## Instalare cu o singură comandă

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Scriptul descarcă binarul pentru arhitectura ta, îi verifică suma SHA-256, scrie `/etc/hypha/hypha.yaml` (mod 600), instalează unitatea `hypha-agent.service` și o pornește. Nu pune nicio întrebare și poate fi rulat din nou: aceeași versiune nu repornește serviciul.

Variabile acceptate:

| Variabilă | Rol |
|---|---|
| `HYPHA_API_KEY` | cheie de ingestie, obligatorie la prima instalare |
| `HYPHA_URL` | serverul țintă, implicit `https://hypha.s33d.fr`; adresa ta, dacă îl găzduiești singur |
| `HYPHA_TAGS` | etichete adăugate la tot ce trimite agentul: `env:prod,role:web` sau `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | numele gazdei în HYPHA (implicit numele sistemului) |
| `HYPHA_LANG` | limba jurnalului local și a liniei de comandă a agentului (`en`, `de`, `ja`…), setată la crearea fișierului; comanda afișată în **Setări › Instalare agent** folosește limba interfeței; `fr` în mod prestabilit |
| `HYPHA_FORCE_CONF` | `1` rescrie `api_key` și `url` într-o configurație existentă |
| `HYPHA_TLS_PIN` | server autogăzduit cu certificat autosemnat sau emis de o autoritate internă: amprenta `sha256//…` a cheii sale publice, afișată în **Setări › Instalează agentul**; descărcările o verifică, iar configurația o păstrează (`tls_pin`) |

`HYPHA_TAGS` și `HYPHA_HOSTNAME` se aplică doar la crearea fișierului: o configurație existentă nu este niciodată rescrisă, cu excepția `api_key` și `url` cu `HYPHA_FORCE_CONF=1`.

## Instalare din pachet

Pachetele `.deb` și `.rpm` sunt publicate lângă binar, la [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Pachetul instalează configurația-model. Setează `api_key` în `/etc/hypha/hypha.yaml`, apoi:

```bash
sudo systemctl start hypha-agent
```

Un agent instalat dintr-un pachet este actualizat de managerul de pachete; scriptul de instalare refuză atunci să-l înlocuiască.

## Verificare

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Gazda apare în **Infrastructură** în mai puțin de un minut. **Setări › Agenți** arată versiunea ei, starea fiecărui colector și ultima eroare.

## Ce colectează agentul implicit

- Metrici de sistem la fiecare 15 secunde: CPU, memorie, swap, discuri, I/O, rețea, încărcare, procese.
- Jurnalul systemd (`journalctl`), reluat de la ultima trimitere reușită.
- Un instantaneu al proceselor și al conexiunilor de rețea în fiecare minut.
- Containere Docker, dacă există `/var/run/docker.sock`.
- Inventar hardware și software la pornire, apoi la fiecare 6 ore.
- Unități systemd eșuate și temporizatoare întârziate, actualizări în așteptare, ceas, certificate, senzori și discuri SMART, când uneltele sunt prezente.
- Software detectat: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix și celelalte [integrări](/ro/docs/integrations/).

Totul se setează în `/etc/hypha/hypha.yaml` și în `/etc/hypha/conf.d/*.yaml`: vezi [referința de configurare](/ro/docs/configuration/).

## Privilegii și amprentă

- Agentul rulează ca `root`, ca să citească toate jurnalele și `/proc` al fiecărui proces.
- Unitatea systemd îl întărește: `/usr`, `/boot` și `/etc` sunt doar în citire pentru el, `/home` doar în citire, `/tmp` privat, fără escaladare de privilegii; scrie doar sub `/var/lib/hypha`.
- Prioritate scăzută (`Nice=10`, clasă I/O inactivă) și plafoane în caz de scăpare de sub control: 25% dintr-un nucleu, 256 MB de memorie.
- Dacă serverul este inaccesibil, trimiterile așteaptă într-un tampon pe disc (implicit 256 MB), apoi pleacă din nou.

## Actualizare

- Script: rulează din nou comanda de instalare; doar o versiune nouă repornește serviciul.
- Automată: cu `auto_update: true`, agentul urmează versiunea țintă setată în **Setări › Agenți** și verifică semnătura fiecărui binar. Vezi [Flotă și actualizări](/ro/docs/fleet/).
- Pachet: `apt upgrade` sau `dnf upgrade` după descărcarea noului pachet.

## Dezinstalare

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Configurația (`/etc/hypha`) și starea (`/var/lib/hypha`) se păstrează. Ca să ștergi totul: `sudo rm -rf /etc/hypha /var/lib/hypha`. Un agent instalat dintr-un pachet se elimină cu `apt remove hypha-agent` sau `dnf remove hypha-agent`.
