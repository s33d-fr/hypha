---
id: agent-linux
path: /hr/docs/agent-linux/
title: Instalacija agenta na Linuxu
nav: Linux
section: Instalacija agenta
order: 10
updated: 2026-11-19
description: Instalirajte hypha-agent na Linuxu jednom naredbom ili iz paketa .deb i .rpm; provjera, ažuriranje i uklanjanje.
lead: Jedna izvršna datoteka bez ovisnosti, za amd64 i arm64. Radi kao systemd servis i troši manje od jednog posto jedne jezgre.
---
## Zahtjevi

- Distribucija sa systemd-om, na amd64 ili arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bitni Raspberry Pi OS …).
- Odlazni HTTPS pristup prema `hypha.s33d.fr`, izravno ili preko proxyja. Agent na hostu ne otvara nijedan port.
- Ključ za unos: **Postavke › API ključevi** ili gumb **Stvori ključ i umetni ga** na stranici **Instalirajte agenta**.

## Instalacija jednom naredbom

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skripta preuzima izvršnu datoteku za vašu arhitekturu, provjerava njezin SHA-256 zbroj, zapisuje `/etc/hypha/hypha.yaml` (način 600), instalira jedinicu `hypha-agent.service` i pokreće je. Ne postavlja pitanja i može se pokrenuti ponovno: ista verzija ne restartira servis.

Prihvaćene varijable:

| Varijabla | Namjena |
|---|---|
| `HYPHA_API_KEY` | ključ za unos, obvezan pri prvoj instalaciji |
| `HYPHA_URL` | ciljni poslužitelj, prema zadanim postavkama `https://hypha.s33d.fr`; vaša vlastita adresa pri vlastitom hostingu |
| `HYPHA_TAGS` | oznake dodane svemu što agent šalje: `env:prod,role:web` ili `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | naziv hosta u HYPHA (prema zadanim postavkama naziv sustava) |
| `HYPHA_LANG` | Jezik lokalnog zapisa i naredbenog retka agenta (`en`, `de`, `ja`…), postavljen pri stvaranju datoteke; naredba prikazana u **Postavke › Instaliraj agenta** koristi jezik sučelja; `fr` zadano |
| `HYPHA_FORCE_CONF` | `1` prepisuje `api_key` i `url` u postojećoj konfiguraciji |
| `HYPHA_TLS_PIN` | vlastiti poslužitelj sa samopotpisanim certifikatom ili certifikatom interne ustanove: otisak `sha256//…` njegova javnog ključa, prikazan u **Postavke › Instalirajte agenta**; preuzimanja ga provjeravaju, a konfiguracija ga čuva (`tls_pin`) |

`HYPHA_TAGS` i `HYPHA_HOSTNAME` vrijede samo kad se datoteka stvara: postojeća konfiguracija nikad se ne prepisuje, osim `api_key` i `url` s `HYPHA_FORCE_CONF=1`.

## Instalacija iz paketa

Paketi `.deb` i `.rpm` objavljeni su uz izvršnu datoteku, na adresi [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Paket instalira primjer konfiguracije. Postavite `api_key` u `/etc/hypha/hypha.yaml`, zatim:

```bash
sudo systemctl start hypha-agent
```

Agenta instaliranog iz paketa ažurira upravitelj paketa; instalacijska skripta ga tada odbija zamijeniti.

## Provjera

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Host se pojavljuje u odjeljku **Infrastruktura** unutar minute. **Postavke › Agenti** prikazuje njegovu verziju, stanje svakog sakupljača i posljednju pogrešku.

## Što agent prikuplja prema zadanim postavkama

- Sistemske metrike svakih 15 sekundi: CPU, memorija, swap, diskovi, I/O, mreža, opterećenje, procesi.
- Dnevnik systemd (`journalctl`), nastavljen od posljednjeg uspješnog slanja.
- Snimka procesa i mrežnih veza svake minute.
- Docker spremnici ako postoji `/var/run/docker.sock`.
- Popis hardvera i softvera pri pokretanju, zatim svakih 6 sati.
- Neuspješne systemd jedinice i zakašnjeli timeri, čekajuća ažuriranja, sat, certifikati, senzori i SMART diskovi kad su alati prisutni.
- Otkriveni softver: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix i ostale [integracije](/hr/docs/integrations/).

Sve se postavlja u `/etc/hypha/hypha.yaml` i `/etc/hypha/conf.d/*.yaml`: pogledajte [referencu konfiguracije](/hr/docs/configuration/).

## Ovlasti i potrošnja

- Agent radi kao `root` kako bi čitao sve dnevnike i `/proc` svakog procesa.
- Jedinica systemd ga učvršćuje: `/usr`, `/boot` i `/etc` za njega su samo za čitanje, `/home` samo za čitanje, privatni `/tmp`, bez podizanja ovlasti; piše samo pod `/var/lib/hypha`.
- Nizak prioritet (`Nice=10`, I/O klasa mirovanja) i ograničenja za slučaj otimanja kontrole: 25 % jedne jezgre, 256 MB memorije.
- Ako je poslužitelj nedostupan, slanja čekaju u međuspremniku na disku (prema zadanim postavkama 256 MB), a zatim se šalju ponovno.

## Ažuriranje

- Skripta: ponovno pokrenite instalacijsku naredbu; servis restartira samo nova verzija.
- Automatski: s `auto_update: true` agent prati ciljnu verziju zadanu u **Postavke › Agenti** i provjerava potpis svake izvršne datoteke. Pogledajte [Flota i ažuriranja](/hr/docs/fleet/).
- Paket: `apt upgrade` ili `dnf upgrade` nakon preuzimanja novog paketa.

## Uklanjanje

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfiguracija (`/etc/hypha`) i stanje (`/var/lib/hypha`) ostaju. Za brisanje svega: `sudo rm -rf /etc/hypha /var/lib/hypha`. Agent instaliran iz paketa uklanja se s `apt remove hypha-agent` ili `dnf remove hypha-agent`.
