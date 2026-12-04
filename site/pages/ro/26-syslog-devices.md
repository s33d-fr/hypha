---
id: syslog-devices
path: /ro/docs/syslog-devices/
title: Dispozitive de rețea și de securitate (syslog)
nav: Dispozitive (syslog)
section: Integrări
order: 26
updated: 2026-11-20
description: Trimite syslog-ul unui firewall sau router (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) către un agent HYPHA și citește refuzurile, amenințările, conectările de administrator și evenimentele VPN.
lead: Dispozitivul își trimite jurnalele către un agent din rețeaua ta; serverul le desparte cu modelul producătorului și derivă atribute comune tuturor dispozitivelor.
---
## Cum funcționează

1. Dispozitivul își trimite syslog-ul (UDP sau TCP) către un agent HYPHA din rețeaua sa.
2. Agentul îl primește, decodifică antetul syslog și notează, pe baza regulii sale `parsers`, ce model de analiză se aplică (atributul `syslog.parser`).
3. Serverul desparte mesajul cu acel model: acțiunea firewall, adrese și porturi, protocol, regulă, utilizator, interfață, severitatea proprie a dispozitivului, tipul evenimentului.

> **Testat pe exemple, nu pe dispozitive.** Fiecare model a fost verificat cu linii luate din documentația publică a producătorului (sau, când producătorul nu publică niciuna, dintr-un ghid public de integrare ori din formatul documentat), trimise prin UDP și TCP către un agent de test. Niciunul dintre aceste dispozitive nu a fost conectat efectiv. O linie pe care modelul nu o recunoaște își păstrează tot textul în mesaj, fără niciun atribut adăugat.

## Pornește primirea într-un agent

Primirea syslog este dezactivată implicit. Adaugă un fișier `conf.d/40-syslog.yaml` agentului care va primi jurnalele:

```yaml
syslog:
  enabled: true
  udp: "0.0.0.0:5514"          # address:port; empty = no UDP
  tcp: "0.0.0.0:5514"          # newline-terminated or length-prefixed frames
  allowed_sources: ["192.0.2.0/24"]   # only these senders (empty = all)
  parsers:
    - {match: 192.0.2.1, parser: fortinet}        # sender address
    - {match: 192.0.2.16/29, parser: cisco-asa}   # CIDR network
    - {match: "pfsense*", parser: pfsense}         # pattern on the header's host name
  tags: {site: hq}
```

- Un port peste 1024 (aici 5514) nu cere drepturi suplimentare agentului; portul 80 este refuzat.
- Agentul nu atinge niciodată un firewall: deschide portul pe gazdă doar pentru dispozitivele care trimit.
- `match` este o adresă, o rețea CIDR sau un tipar (`*`, `?`) pe numele de gazdă din antetul syslog (altfel adresa). Prima regulă potrivită câștigă.
- `rate_limit` (implicit 2000 linii/s) și `max_connections` (64) limitează primirea; liniile abandonate sunt numărate în `syslog.dropped`.
- Verifică cu `sudo hypha-agent check-config`, apoi repornește agentul.

## Modele

| Dispozitiv | `parser` | Format primit | Exemple folosite în teste |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | producător: exemple de jurnale pe tip de jurnal (FortiOS 7.0) și Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | producător (alarmă), FortiSIEM (filtru) |
| pfSense | `pfsense` | `filterlog` CSV | producător (pagina despre vizualizarea jurnalului firewall); gramatica Netgate |
| OPNsense | `opnsense` | `filterlog` CSV (același format) | construit pe gramatica Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | construit pe ordinea câmpurilor PAN-OS 10.2 |
| Cisco ASA și FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | producător (Cisco Security Center); șabloanele ghidului de mesaje |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, apoi `Allow` sau `Deny …` | producător (catalogul de jurnale Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | construit pe formatul din ghidul Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | producător (pagina Log din RouterOS) |
| Ubiquiti UniFi și EdgeOS | `ubiquiti` | jurnale de kernel (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (site-ul producătorului refuză citirile automate) |

Modelul `kv` (valul 1) rămâne disponibil pentru orice alt dispozitiv care scrie perechi `key=value`: fiecare cheie devine un atribut, fără normalizare.

## Atribute produse

Aceleași pentru fiecare model, când dispozitivul le furnizează:

| Atribut | Valori |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | numele evenimentului la producător (subtip, număr de mesaj, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (conectări, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | numele sau numărul regulii, politicii sau listei de acces |
| `network.source.ip`, `network.source.port` | sursa fluxului |
| `network.destination.ip`, `network.destination.port` | destinația fluxului |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protocol și interfețe |
| `usr.name` | utilizator sau administrator |
| `threat.name`, `threat.type` | semnătură, virus, tipul amenințării |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, partener la distanță, `up` sau `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | dispozitivul și severitatea raportată de el |

Câmpurile brute ale producătorului rămân sub prefixul lui (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` rămâne adresa dispozitivului care trimite.

Starea liniei este ridicată, niciodată coborâtă: amenințare → `warning` (`error` când dispozitivul o consideră gravă sau critică); conectare eșuată de administrator, eșec VPN, tunel căzut → `warning`.

Exemple de căutare: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Configurează trimiterea pe dispozitiv

Înlocuiește `192.0.2.50` cu adresa agentului și `5514` cu portul lui. Meniurile se schimbă între versiuni: consultă documentația versiunii tale.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (sau `reliable` pentru TCP), `set format default`; apoi activează jurnalizarea pe politicile dorite.
- **Stormshield**: modulul *Logs - Syslog - IPFIX*, fila *Syslog*: un profil către agent (UDP sau TCP, port, format RFC 5424), familii de jurnale bifate (filtrare, alarme, VPN, administrare).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, server `192.0.2.50:5514`, conținut *Firewall Events* și *System Events*. pfSense trimite doar prin UDP.
- **OPNsense**: *System > Settings > Logging*, fila destinațiilor la distanță: transport UDP sau TCP, aplicațiile `filter` (filterlog) și `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (server, UDP sau TCP, port, format BSD sau IETF), apoi un profil *Log Forwarding* pe reguli (trafic, amenințări) și *Device > Log Settings* (sistem, configurare, GlobalProtect). Formatul CSV implicit este cel pe care îl așteaptă modelul.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (sau `tcp/5514`; cu TCP adaugă `logging permit-hostdown`, altfel ASA blochează traficul când serverul syslog nu mai răspunde).
- **SonicWall**: *Device > Log > Syslog*, adaugă serverul (adresă, port), format *Default*.
- **WatchGuard**: *System > Logging*, fila *Syslog Server*: adresă, port, format *Syslog*.
- **Check Point**: pe serverul de jurnale, `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, apoi `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, apoi `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS nu spune ce a făcut o regulă de jurnalizare: setează `log=yes log-prefix="drop"` pe regulile drop, ca `fw.action` să fie `deny`.
- **Ubiquiti**: UniFi Network 9 și mai nou, *Settings > Control Plane > Integrations > Activity Logging*, server SIEM (CEF); jurnalizare activată pe regulile de firewall dorite. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` și `log enable` pe reguli.

## Monitoare și panouri de control gata făcute

Familia *Dispozitive de rețea și de securitate* din [catalogul de monitoare](/ro/docs/monitors/), fiecare grupat pe dispozitiv care trimite și, opțional, restrâns la un singur model (variabila `parser`):

- **Vârf de refuzuri firewall** (`fw.action:deny`, 5 minute);
- **Amenințări detectate de un dispozitiv** (`evt.category:threat`);
- **Conectări eșuate de administrator pe un dispozitiv** (10 minute);
- **Tunel VPN căzut** (`vpn.status:down`) și **Eșecuri VPN repetate** (15 minute).

Primirea în sine are monitoarele ei: *Primire syslog defectă*, *Dispozitiv syslog tăcut*, *Linii syslog abandonate*.

Catalogul de panouri de control oferă un panou pe model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): linii primite pe dispozitiv, linii abandonate, apoi trafic refuzat, amenințări, administrare, VPN și erori, filtrabile după agent și după dispozitiv.

## Ce a fost testat

Pe o mașină de test, un agent a primit pe un port neprivilegiat, întâi prin UDP, apoi prin TCP, fiecare linie-exemplu a celor unsprezece modele, fiecare model trimis de la adresa lui; atributele analizate au fost recitite în HYPHA. Liniile-exemplu și sursele lor se află în `server/tests/test_equipements.py`. Netestat: comportamentul dispozitivelor reale (formate specifice versiunii, câmpuri lipsă, volume) și mesajele de administrare și de VPN pe care producătorii nu le publică drept exemple (Stormshield, SonicWall, Check Point, UniFi). Dacă un jurnal al dispozitivului tău nu este recunoscut, linia își păstrează tot textul: trimite-ne un exemplu anonimizat.
