---
id: syslog-devices
path: /sl/docs/syslog-devices/
title: Omrežne in varnostne naprave (syslog)
nav: Naprave (syslog)
section: Integracije
order: 26
updated: 2026-11-20
description: Pošljite syslog požarnega zidu ali usmerjevalnika (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) agentu HYPHA in preberite zavrnitve, grožnje, skrbniške prijave in dogodke VPN.
lead: Naprava pošilja dnevnike agentu v vašem omrežju; strežnik jih razdeli z modelom proizvajalca in izpelje atribute, skupne vsem napravam.
---
## Kako deluje

1. Naprava pošlje svoj syslog (UDP ali TCP) agentu HYPHA v svojem omrežju.
2. Agent ga sprejme, dekodira glavo syslog in iz pravila `parsers` zabeleži, kateri model razčlenjevanja velja (atribut `syslog.parser`).
3. Strežnik sporočilo razdeli s tem modelom: ukrep požarnega zidu, naslovi in vrata, protokol, pravilo, uporabnik, vmesnik, lastna resnost naprave, vrsta dogodka.

> **Preizkušeno na vzorcih, ne na napravah.** Vsak model je bil preverjen na vrsticah iz javne dokumentacije proizvajalca (ali, kadar je proizvajalec ne objavlja, iz javnega vodiča za integracijo oziroma iz dokumentirane oblike), poslanih prek UDP in TCP testnemu agentu. Nobena od teh naprav ni bila dejansko povezana. Vrstica, ki je model ne prepozna, ohrani vse svoje besedilo v sporočilu, brez dodanega atributa.

## Vklop sprejema v agentu

Sprejem syslog je privzeto izklopljen. Agentu, ki bo prejemal dnevnike, dodajte datoteko `conf.d/40-syslog.yaml`:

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

- Vrata nad 1024 (tu 5514) za agenta ne zahtevajo dodatnih pravic; vrata 80 so zavrnjena.
- Agent se požarnega zidu nikoli ne dotakne: vrata na gostitelju odprite samo za pošiljajoče naprave.
- `match` je naslov, omrežje CIDR ali vzorec (`*`, `?`) na imenu gostitelja iz glave syslog (sicer naslov). Zmaga prvo ujemajoče se pravilo.
- `rate_limit` (privzeto 2.000 vrstic/s) in `max_connections` (64) omejujeta sprejem; zavržene vrstice se štejejo v `syslog.dropped`.
- Preverite z `sudo hypha-agent check-config`, nato znova zaženite agenta.

## Modeli

| Naprava | `parser` | Prejeta oblika | Vzorci, uporabljeni v testih |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | proizvajalec:„Sample logs by log type“(FortiOS 7.0) in Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | proizvajalec (alarm), FortiSIEM (filter) |
| pfSense | `pfsense` | CSV `filterlog` | proizvajalec (dokumentacija o ogledu dnevnika požarnega zidu); slovnica Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (ista oblika) | zgrajeno na slovnici Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | zgrajeno na vrstnem redu polj PAN-OS 10.2 |
| Cisco ASA in FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | proizvajalec (Cisco Security Center); predloge iz vodiča po sporočilih |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, nato `Allow` ali `Deny …` | proizvajalec (katalog dnevnikov Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | zgrajeno na obliki iz vodiča Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | proizvajalec (stran „Log“ v RouterOS) |
| Ubiquiti UniFi in EdgeOS | `ubiquiti` | dnevniki jedra (`[RULE] IN=… SRC=…`), CEF UniFi Network | Graylog (spletno mesto proizvajalca zavrača samodejno branje) |

Model `kv` (val 1) ostaja na voljo za vsako drugo napravo, ki piše pare `key=value`: vsak ključ postane atribut, brez normalizacije.

## Ustvarjeni atributi

Enaki za vse modele, kadar jih naprava poda:

| Atribut | Vrednosti |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | ime dogodka pri proizvajalcu (podtip, številka sporočila, `admin_login` …) |
| `evt.outcome` | `success`, `failure` (prijave, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | ime ali številka pravila, pravilnika ali seznama dostopa |
| `network.source.ip`, `network.source.port` | izvor toka |
| `network.destination.ip`, `network.destination.port` | cilj toka |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokol in vmesniki |
| `usr.name` | uporabnik ali skrbnik |
| `threat.name`, `threat.type` | podpis, virus, vrsta grožnje |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, oddaljena točka, `up` ali `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | naprava in resnost, ki jo prijavlja |

Surova polja proizvajalca ostanejo pod njegovo predpono (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` ostane naslov pošiljajoče naprave.

Stanje vrstice se samo dviga, nikoli ne znižuje: grožnja → `warning` (`error`, ko jo naprava oceni kot visoko ali kritično); neuspela skrbniška prijava, napaka VPN, tunel nedelujoč → `warning`.

Primeri iskanja: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Nastavitev pošiljanja na napravi

Zamenjajte `192.0.2.50` z naslovom agenta in `5514` z njegovimi vrati. Meniji se med različicami spreminjajo: preverite dokumentacijo svoje različice.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (ali `reliable` za TCP), `set format default`; nato omogočite beleženje na želenih pravilnikih.
- **Stormshield**: modul *Logs - Syslog - IPFIX*, zavihek *Syslog*: profil proti agentu (UDP ali TCP, vrata, oblika RFC 5424), označene družine dnevnikov (filtriranje, alarmi, VPN, administracija).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, strežnik `192.0.2.50:5514`, vsebina *Firewall Events* in *System Events*. pfSense pošilja samo prek UDP.
- **OPNsense**: *System > Settings > Logging*, zavihek oddaljenih ciljev: prenos UDP ali TCP, aplikaciji `filter` (filterlog) in `audit`, vrata.
- **Palo Alto**: *Device > Server Profiles > Syslog* (strežnik, UDP ali TCP, vrata, oblika BSD ali IETF), nato profil *Log Forwarding* na pravilih (promet, grožnje) in *Device > Log Settings* (sistem, konfiguracija, GlobalProtect). Privzeta oblika CSV je tista, ki jo model pričakuje.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (ali `tcp/5514`; pri TCP dodajte `logging permit-hostdown`, sicer ASA blokira promet, ko strežnik syslog preneha odgovarjati).
- **SonicWall**: *Device > Log > Syslog*, dodajte strežnik (naslov, vrata), oblika *Default*.
- **WatchGuard**: *System > Logging*, zavihek *Syslog Server*: naslov, vrata, oblika *Syslog*.
- **Check Point**: na strežniku dnevnikov `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, nato `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, nato `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS ne pove, kaj je storilo pravilo beleženja: na pravilih drop nastavite `log=yes log-prefix="drop"`, da je `fw.action` enak `deny`.
- **Ubiquiti**: UniFi Network 9 in novejši, *Settings > Control Plane > Integrations > Activity Logging*, strežnik SIEM (CEF); beleženje omogočeno na želenih pravilih požarnega zidu. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` in `log enable` na pravilih.

## Pripravljeni monitorji in nadzorne plošče

Družina *Omrežne in varnostne naprave* [kataloga monitorjev](/sl/docs/monitors/), vsak združen po pošiljajoči napravi in po želji omejen na en model (spremenljivka `parser`):

- **Skok zavrnitev požarnega zidu** (`fw.action:deny`, 5 minut);
- **Grožnje, ki jih zazna naprava** (`evt.category:threat`);
- **Neuspele skrbniške prijave na napravi** (10 minut);
- **Tunel VPN nedelujoč** (`vpn.status:down`) in **Ponavljajoče se napake VPN** (15 minut).

Sam sprejem ima svoje: *Sprejem syslog spodleta*, *Naprava syslog molči*, *Zavržene vrstice syslog*.

Katalog nadzornih plošč ponuja eno ploščo na model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)* …): prejete vrstice po napravi, zavržene vrstice, nato zavrnjen promet, grožnje, administracija, VPN in napake, filtrirano po agentu in napravi.

## Kaj je bilo preizkušeno

Na testnem stroju je agent na nepriviligiranih vratih, prek UDP nato TCP, prejel vsako vzorčno vrstico enajstih modelov, vsak model poslan z lastnega naslova; razčlenjeni atributi so bili prebrani nazaj v HYPHA. Vzorčne vrstice in njihovi viri so v `server/tests/test_equipements.py`. Ni preizkušeno: obnašanje pravih naprav (oblike, odvisne od različice, manjkajoča polja, obsegi) ter skrbniška sporočila in sporočila VPN, ki jih proizvajalci ne objavljajo kot vzorce (Stormshield, SonicWall, Check Point, UniFi). Če dnevnik vaše naprave ni prepoznan, vrstica ohrani vse svoje besedilo: pošljite nam anonimiziran vzorec.
