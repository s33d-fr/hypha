---
id: syslog-devices
path: /hr/docs/syslog-devices/
title: Mrežni i sigurnosni uređaji (syslog)
nav: Uređaji (syslog)
section: Integracije
order: 26
updated: 2026-11-20
description: Pošaljite syslog vatrozida ili routera (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) HYPHA agentu i čitajte odbijanja, prijetnje, administratorske prijave i VPN događaje.
lead: Uređaj šalje svoje dnevnike agentu u vašoj mreži; poslužitelj ih razdvaja modelom proizvođača i izvodi atribute zajedničke svim uređajima.
---
## Kako radi

1. Uređaj šalje svoj syslog (UDP ili TCP) HYPHA agentu u svojoj mreži.
2. Agent ga prima, dekodira syslog zaglavlje i iz pravila `parsers` bilježi koji model parsiranja vrijedi (atribut `syslog.parser`).
3. Poslužitelj razdvaja poruku tim modelom: radnja vatrozida, adrese i portovi, protokol, pravilo, korisnik, sučelje, vlastita ozbiljnost uređaja, tip događaja.

> **Testirano na uzorcima, ne na uređajima.** Svaki je model provjeren na recima iz javne dokumentacije proizvođača (ili, kad je proizvođač ne objavljuje, iz javnog vodiča za integraciju odnosno iz dokumentiranog formata), poslanima preko UDP-a i TCP-a testnom agentu. Nijedan od tih uređaja nije stvarno bio spojen. Redak koji model ne prepoznaje zadržava sav svoj tekst u poruci, bez dodanog atributa.

## Uključite primanje u agentu

Primanje syslog poruka prema zadanim postavkama je isključeno. Agentu koji će primati dnevnike dodajte datoteku `conf.d/40-syslog.yaml`:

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

- Port iznad 1024 (ovdje 5514) ne traži dodatna prava za agenta; port 80 se odbija.
- Agent nikad ne dira vatrozid: port na hostu otvorite samo za uređaje koji šalju.
- `match` je adresa, CIDR mreža ili obrazac (`*`, `?`) na nazivu hosta iz syslog zaglavlja (inače adresi). Pobjeđuje prvo pravilo koje odgovara.
- `rate_limit` (prema zadanim postavkama 2.000 redaka/s) i `max_connections` (64) ograničavaju primanje; odbačeni reci broje se u `syslog.dropped`.
- Provjerite s `sudo hypha-agent check-config`, zatim restartirajte agenta.

## Modeli

| Uređaj | `parser` | Primljeni format | Uzorci korišteni u testovima |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | proizvođač: „Sample logs by log type“ (FortiOS 7.0) i Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | proizvođač (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | proizvođač (dokumentacija o pregledu dnevnika vatrozida); Netgate gramatika |
| OPNsense | `opnsense` | CSV `filterlog` (isti format) | izgrađeno na Netgate gramatici |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | izgrađeno na redoslijedu polja PAN-OS 10.2 |
| Cisco ASA i FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | proizvođač (Cisco Security Center); predlošci iz vodiča po porukama |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, zatim `Allow` ili `Deny …` | proizvođač (katalog dnevnika Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | izgrađeno na formatu iz vodiča Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | proizvođač (stranica „Log“ u RouterOS-u) |
| Ubiquiti UniFi i EdgeOS | `ubiquiti` | dnevnici jezgre (`[RULE] IN=… SRC=…`), UniFi Network CEF | Graylog (web stranica proizvođača odbija automatsko čitanje) |

Model `kv` (val 1) ostaje dostupan za svaki drugi uređaj koji piše parove `key=value`: svaki ključ postaje atribut, bez normalizacije.

## Proizvedeni atributi

Isti za sve modele, kad ih uređaj daje:

| Atribut | Vrijednosti |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | naziv događaja kod proizvođača (podtip, broj poruke, `admin_login` …) |
| `evt.outcome` | `success`, `failure` (prijave, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | naziv ili broj pravila, politike ili access liste |
| `network.source.ip`, `network.source.port` | izvor toka |
| `network.destination.ip`, `network.destination.port` | odredište toka |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokol i sučelja |
| `usr.name` | korisnik ili administrator |
| `threat.name`, `threat.type` | potpis, virus, vrsta prijetnje |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, udaljena strana, `up` ili `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | uređaj i ozbiljnost koju prijavljuje |

Sirova polja proizvođača ostaju pod njegovim prefiksom (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` ostaje adresa uređaja koji šalje.

Status retka samo se podiže, nikad ne snižava: prijetnja → `warning` (`error` kad je uređaj ocijeni visokom ili kritičnom); neuspjela administratorska prijava, VPN pogreška, tunel ne radi → `warning`.

Primjeri pretraživanja: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Podešavanje slanja na uređaju

Zamijenite `192.0.2.50` adresom agenta i `5514` njegovim portom. Izbornici se mijenjaju među verzijama: provjerite dokumentaciju svoje verzije.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (ili `reliable` za TCP), `set format default`; zatim uključite bilježenje na željenim politikama.
- **Stormshield**: modul *Logs - Syslog - IPFIX*, kartica *Syslog*: profil prema agentu (UDP ili TCP, port, format RFC 5424), označene obitelji dnevnika (filtriranje, alarmi, VPN, administracija).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, poslužitelj `192.0.2.50:5514`, sadržaj *Firewall Events* i *System Events*. pfSense šalje samo preko UDP-a.
- **OPNsense**: *System > Settings > Logging*, kartica udaljenih odredišta: UDP ili TCP transport, aplikacije `filter` (filterlog) i `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (poslužitelj, UDP ili TCP, port, BSD ili IETF format), zatim profil *Log Forwarding* na pravilima (promet, prijetnje) i *Device > Log Settings* (sustav, konfiguracija, GlobalProtect). Zadani CSV format je onaj koji model očekuje.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (ili `tcp/5514`; s TCP-om dodajte `logging permit-hostdown`, inače ASA blokira promet kad syslog poslužitelj prestane odgovarati).
- **SonicWall**: *Device > Log > Syslog*, dodajte poslužitelj (adresa, port), format *Default*.
- **WatchGuard**: *System > Logging*, kartica *Syslog Server*: adresa, port, format *Syslog*.
- **Check Point**: na log poslužitelju `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, zatim `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, zatim `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS ne govori što je pravilo bilježenja učinilo: na drop pravilima postavite `log=yes log-prefix="drop"` kako bi `fw.action` bio `deny`.
- **Ubiquiti**: UniFi Network 9 i noviji, *Settings > Control Plane > Integrations > Activity Logging*, SIEM poslužitelj (CEF); bilježenje uključeno na željenim pravilima vatrozida. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` i `log enable` na pravilima.

## Gotovi monitori i nadzorne ploče

Obitelj *Mrežni i sigurnosni uređaji* [kataloga monitora](/hr/docs/monitors/), svaki grupiran po uređaju koji šalje i po želji ograničen na jedan model (varijabla `parser`):

- **Nagli porast odbijanja vatrozida** (`fw.action:deny`, 5 minuta);
- **Prijetnje koje otkrije uređaj** (`evt.category:threat`);
- **Neuspjele administratorske prijave na uređaju** (10 minuta);
- **VPN tunel ne radi** (`vpn.status:down`) i **Ponovljene VPN pogreške** (15 minuta).

Sâm prijem ima svoje: *Primanje syslog poruka ne uspijeva*, *Uređaj syslog šuti*, *Odbačeni syslog reci*.

Katalog nadzornih ploča nudi jednu ploču po modelu (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)* …): primljeni reci po uređaju, odbačeni reci, zatim odbijeni promet, prijetnje, administracija, VPN i pogreške, s filtriranjem po agentu i uređaju.

## Što je testirano

Na testnom računalu agent je na neprivilegiranom portu, preko UDP-a pa TCP-a, primio svaki uzorak retka jedanaest modela, svaki model poslan s vlastite adrese; parsirani atributi pročitani su natrag u HYPHA. Uzorci redaka i njihovi izvori nalaze se u `server/tests/test_equipements.py`. Nije testirano: ponašanje stvarnih uređaja (formati ovisni o verziji, polja koja nedostaju, količine) te administratorske i VPN poruke koje proizvođači ne objavljuju kao uzorke (Stormshield, SonicWall, Check Point, UniFi). Ako dnevnik vašeg uređaja nije prepoznat, redak zadržava sav svoj tekst: pošaljite nam anonimizirani uzorak.
