---
id: syslog-devices
path: /pl/docs/syslog-devices/
title: Urządzenia sieciowe i zabezpieczające (syslog)
nav: Urządzenia (syslog)
section: Integracje
order: 26
updated: 2026-11-20
description: "Wysyłaj syslog firewalla lub routera (Fortinet, Stormshield, pfSense, OPNsense, Palo Alto, Cisco ASA, SonicWall, WatchGuard, Check Point, MikroTik, Ubiquiti) do agenta HYPHA i czytaj odmowy, zagrożenia, logowania administratorów i zdarzenia VPN."
lead: Urządzenie wysyła logi do agenta w Twojej sieci; serwer rozdziela je według modelu producenta i wyprowadza atrybuty wspólne dla wszystkich urządzeń.
---
## Jak to działa

1. Urządzenie wysyła swój syslog (UDP lub TCP) do agenta HYPHA w swojej sieci.
2. Agent go odbiera, dekoduje nagłówek syslog i zapisuje, na podstawie reguły `parsers`, który model parsowania obowiązuje (atrybut `syslog.parser`).
3. Serwer rozdziela wiadomość według tego modelu: akcja firewalla, adresy i porty, protokół, reguła, użytkownik, interfejs, własna ważność urządzenia, typ zdarzenia.

> **Przetestowano na próbkach, nie na urządzeniach.** Każdy model sprawdzono na wierszach pochodzących z publicznej dokumentacji producenta (a gdy producent żadnej nie publikuje, z publicznego przewodnika integracji lub z udokumentowanego formatu), wysłanych przez UDP i TCP do agenta testowego. Żadne z tych urządzeń nie zostało faktycznie podłączone. Wiersz, którego model nie rozpoznaje, zachowuje pełny tekst w komunikacie, bez dodanych atrybutów.

## Włącz odbiór w agencie

Odbiór syslog jest domyślnie wyłączony. Dodaj plik `conf.d/40-syslog.yaml` do agenta, który będzie odbierał logi:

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

- Port powyżej 1024 (tu 5514) nie wymaga dodatkowych uprawnień agenta; port 80 jest odrzucany.
- Agent nigdy nie rusza firewalla: otwórz port na hoście wyłącznie dla urządzeń wysyłających.
- `match` to adres, sieć CIDR albo wzorzec (`*`, `?`) na nazwie hosta z nagłówka syslog (w przeciwnym razie adres). Wygrywa pierwsza pasująca reguła.
- `rate_limit` (domyślnie 2000 wierszy/s) i `max_connections` (64) ograniczają odbiór; odrzucone wiersze są liczone w `syslog.dropped`.
- Sprawdź przez `sudo hypha-agent check-config`, a następnie zrestartuj agenta.

## Modele

| Urządzenie | `parser` | Format odbierany | Próbki użyte w testach |
|---|---|---|---|
| Fortinet FortiGate (FortiOS) | `fortinet` | key=value (`date=… logid=…`) | producent: „Sample logs by log type” (FortiOS 7.0) i Fortinet Community |
| Stormshield SNS | `stormshield` | WELF key=value (`id=firewall …`) | producent (alarm), FortiSIEM (filtr) |
| pfSense | `pfsense` | CSV `filterlog` | producent („Viewing the Firewall Log”); gramatyka Netgate |
| OPNsense | `opnsense` | CSV `filterlog` (ten sam format) | zbudowany na gramatyce Netgate |
| Palo Alto Networks (PAN-OS) | `paloalto` | CSV TRAFFIC, THREAT, SYSTEM, CONFIG, GLOBALPROTECT | zbudowany na kolejności pól PAN-OS 10.2 |
| Cisco ASA i FTD | `cisco-asa` | `%ASA-n-nnnnnn: …` | producent (Cisco Security Center); wzorce z przewodnika po komunikatach |
| SonicWall (SonicOS) | `sonicwall` | key=value (`id=firewall … m=… msg=…`) | FortiSIEM, IBM/Juniper JSA |
| WatchGuard Firebox | `watchguard` | `msg_id="…"`, a potem `Allow` lub `Deny …` | producent (katalog logów Fireware 12.12); Graylog |
| Check Point | `checkpoint` | Log Exporter: syslog `[key:"value"; …]`, CEF, LEEF | zbudowany na formacie z przewodnika Log Exporter |
| MikroTik RouterOS | `mikrotik` | `topics message` (`firewall,info input: …`) | producent (strona „Log” RouterOS) |
| Ubiquiti UniFi i EdgeOS | `ubiquiti` | logi jądra (`[RULE] IN=… SRC=…`), CEF UniFi Network | Graylog (witryna producenta odrzuca automatyczne odczyty) |

Model `kv` (fala 1) pozostaje dostępny dla każdego innego urządzenia zapisującego pary `key=value`: każdy klucz staje się atrybutem, bez normalizacji.

## Wytwarzane atrybuty

Te same dla każdego modelu, gdy urządzenie je dostarcza:

| Atrybut | Wartości |
|---|---|
| `evt.category` | `traffic`, `threat`, `vpn`, `admin`, `system` |
| `evt.name` | nazwa zdarzenia u producenta (podtyp, numer komunikatu, `admin_login`…) |
| `evt.outcome` | `success`, `failure` (logowania, VPN) |
| `fw.action` | `allow`, `deny` |
| `fw.rule` | nazwa lub numer reguły, polityki lub listy dostępu |
| `network.source.ip`, `network.source.port` | źródło przepływu |
| `network.destination.ip`, `network.destination.port` | cel przepływu |
| `network.protocol`, `network.interface.in`, `network.interface.out` | protokół i interfejsy |
| `usr.name` | użytkownik lub administrator |
| `threat.name`, `threat.type` | sygnatura, wirus, typ zagrożenia |
| `vpn.tunnel`, `vpn.peer`, `vpn.status` | tunel, zdalny peer, `up` lub `down` |
| `device.vendor`, `device.product`, `device.name`, `device.severity` | urządzenie i zgłaszana przez nie ważność |

Surowe pola producenta pozostają pod jego prefiksem (`fortinet.*`, `stormshield.*`, `filterlog.*`, `paloalto.*`, `cisco.asa.*`, `sonicwall.*`, `watchguard.*`, `checkpoint.*`, `mikrotik.*`, `ubiquiti.*`). `network.client.ip` pozostaje adresem urządzenia wysyłającego.

Status wiersza jest podnoszony, nigdy obniżany: zagrożenie → `warning` (`error`, gdy urządzenie ocenia je jako wysokie lub krytyczne); nieudane logowanie administratora, awaria VPN, tunel nieaktywny → `warning`.

Przykłady wyszukiwania: `source:syslog @fw.action:deny`, `@evt.category:threat`, `@evt.category:admin @evt.outcome:failure`, `@syslog.parser:cisco-asa @vpn.status:down`.

## Skonfiguruj wysyłanie na urządzeniu

Zastąp `192.0.2.50` adresem agenta, a `5514` jego portem. Menu zmieniają się między wersjami: sprawdź dokumentację swojej wersji.

- **Fortinet**: `config log syslogd setting`, `set status enable`, `set server "192.0.2.50"`, `set port 5514`, `set mode udp` (lub `reliable` dla TCP), `set format default`; następnie włącz logowanie na wybranych politykach.
- **Stormshield**: moduł *Logs - Syslog - IPFIX*, zakładka *Syslog*: profil kierujący do agenta (UDP lub TCP, port, format RFC 5424), zaznaczone rodziny logów (filtrowanie, alarmy, VPN, administracja).
- **pfSense**: *Status > System Logs > Settings*, *Enable Remote Logging*, serwer `192.0.2.50:5514`, zawartość *Firewall Events* i *System Events*. pfSense wysyła wyłącznie przez UDP.
- **OPNsense**: *System > Settings > Logging*, zakładka zdalnych miejsc docelowych: transport UDP lub TCP, aplikacje `filter` (filterlog) i `audit`, port.
- **Palo Alto**: *Device > Server Profiles > Syslog* (serwer, UDP lub TCP, port, format BSD lub IETF), następnie profil *Log Forwarding* na regułach (ruch, zagrożenia) oraz *Device > Log Settings* (system, konfiguracja, GlobalProtect). Domyślny format CSV jest tym, czego oczekuje model.
- **Cisco ASA**: `logging enable`, `logging timestamp`, `logging trap informational`, `logging host inside 192.0.2.50 udp/5514` (lub `tcp/5514`; przy TCP dodaj `logging permit-hostdown`, w przeciwnym razie ASA blokuje ruch, gdy serwer syslog przestaje odpowiadać).
- **SonicWall**: *Device > Log > Syslog*, dodaj serwer (adres, port), format *Default*.
- **WatchGuard**: *System > Logging*, zakładka *Syslog Server*: adres, port, format *Syslog*.
- **Check Point**: na serwerze logów `cp_log_export add name hypha target-server 192.0.2.50 target-port 5514 protocol udp format syslog`, a następnie `cp_log_export restart name hypha`.
- **MikroTik**: `/system logging action add name=hypha target=remote remote=192.0.2.50 remote-port=5514`, następnie `/system logging add topics=firewall action=hypha`, `/system logging add topics=account action=hypha`, `/system logging add topics=critical action=hypha`. RouterOS nie mówi, co zrobiła reguła logowania: ustaw `log=yes log-prefix="drop"` na regułach drop, aby `fw.action` miało wartość `deny`.
- **Ubiquiti**: UniFi Network 9 i nowszy, *Settings > Control Plane > Integrations > Activity Logging*, serwer SIEM (CEF); logowanie włączone na wybranych regułach firewalla. EdgeOS: `set system syslog host 192.0.2.50:5514 facility all level info` i `log enable` na regułach.

## Gotowe monitory i pulpity

Rodzina *Urządzenia sieciowe i zabezpieczające* w [katalogu monitorów](/pl/docs/monitors/), każdy pogrupowany według urządzenia wysyłającego i opcjonalnie ograniczony do jednego modelu (zmienna `parser`):

- **Skok odmów firewalla** (`fw.action:deny`, 5 minut);
- **Zagrożenia wykryte przez urządzenie** (`evt.category:threat`);
- **Nieudane logowania administratora na urządzeniu** (10 minut);
- **Tunel VPN nieaktywny** (`vpn.status:down`) i **Powtarzające się awarie VPN** (15 minut).

Sam odbiór ma własne: *Odbiór syslog w błędzie*, *Milczące urządzenie syslog*, *Odrzucone wiersze syslog*.

Katalog pulpitów oferuje jeden pulpit na model (*Fortinet FortiGate (syslog)*, *Cisco ASA et FTD (syslog)*…): wiersze odebrane na urządzenie, wiersze odrzucone, a następnie ruch odrzucony, zagrożenia, administracja, VPN i błędy, z filtrowaniem według agenta i urządzenia.

## Co przetestowano

Na maszynie testowej agent odbierał na porcie nieuprzywilejowanym, przez UDP, a potem TCP, każdy wiersz próbki jedenastu modeli, każdy model wysyłany z własnego adresu; sparsowane atrybuty odczytano z powrotem w HYPHA. Wiersze próbek i ich źródła znajdują się w `server/tests/test_equipements.py`. Nie przetestowano: zachowania prawdziwych urządzeń (formaty zależne od wersji, brakujące pola, wolumeny) ani komunikatów administratora i VPN, których producenci nie publikują jako próbek (Stormshield, SonicWall, Check Point, UniFi). Jeśli log z Twojego urządzenia nie zostaje rozpoznany, wiersz zachowuje cały swój tekst: wyślij nam zanonimizowaną próbkę.
