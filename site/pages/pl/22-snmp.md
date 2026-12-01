---
id: snmp
path: /pl/docs/snmp/
title: Urządzenia sieciowe przez SNMP
nav: SNMP
section: Integracje
order: 22
updated: 2026-11-19
description: Monitoruj przełączniki, routery, NAS-y, drukarki i UPS-y przez SNMP v1, v2c i v3 z agenta HYPHA, bez instalowania czegokolwiek na urządzeniu.
lead: Agent odpytuje urządzenia w swojej sieci i publikuje je jako pełnoprawne hosty. Sekrety SNMP nigdy nie opuszczają agenta.
---
## Zadeklaruj urządzenie

W konfiguracji agenta, który ma dostęp do urządzenia, najlepiej w pliku `conf.d/20-snmp.yaml` (tryb 600):

```yaml
snmp:
  enabled: true
  interval: 60s
  devices:
    # SNMP v2c
    - {name: rack-1-switch, address: 192.0.2.10, version: 2c, community: readonly, tags: {role: switch}}
    # SNMP v3, authentication and encryption
    - name: backup-nas
      address: 192.0.2.20
      version: 3
      user: hypha
      level: authPriv
      auth_protocol: sha        # md5, sha, sha224, sha256, sha384, sha512
      auth_key: "…"             # 8 characters at least
      priv_protocol: aes        # des, aes, aes192, aes256, aes192c, aes256c
      priv_key: "…"
      profile: auto
```

Pozostałe ustawienia dla każdego urządzenia: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (wzorce), `interface_down`.

Zalecenia:

- preferuj SNMPv3 z `authPriv`, z kontem tylko do odczytu ograniczonym do adresu agenta;
- wyłącz społeczność `public` urządzenia, zanim włączysz SNMP;
- sprawdź przez `sudo hypha-agent check-config`, a następnie zrestartuj agenta.

## Profile

`profile: auto` odczytuje `sysObjectID` i wybiera profil:

| Profil | Co dodaje |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfejsy, CPU, pamięć, magazyn danych |
| `mikrotik` | CPU RouterOS, temperatury, wentylatory, zasilacze |
| `synology` | stan dysków, wolumenów i RAID |
| ASUSTOR (wykrywany) | temperatury, wentylatory, stan i temperatura dysków, stan i zajętość wolumenów; kontrole `snmp.disk.health` i `snmp.volume.health` |
| `printer` | stan drukarki i poziomy materiałów eksploatacyjnych |
| `ups` | UPS-MIB: naładowanie baterii, czas pracy, obciążenie wyjścia |

## Metryki i kontrole

| Metryka | Jednostka |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bajty na sekundę |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | procent prędkości interfejsu |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pakiety na sekundę |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stan |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | procent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | stopnie, obr./min, stan |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | procent, sekundy |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekundy, milisekundy |

Kontrole:

- `snmp.can_poll`: krytyczna, gdy urządzenie przestaje odpowiadać;
- `snmp.interface.status`: krytyczna dla interfejsu włączonego administracyjnie, ale nieaktywnego. Przy `interface_down: seen` (domyślnie) liczy się tylko interfejs, który już był widziany jako aktywny: wolny port przełącznika pozostaje OK. `always` stosuje regułę do każdego włączonego interfejsu.

## Pułapki (traps)

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Każda odebrana pułapka v1 lub v2c staje się zdarzeniem (`source:snmp type:snmp_trap`), najwyżej 60 na minutę. Monitor „zdarzenia” może na nie alarmować.

## W interfejsie

- **Infrastruktura** filtruje według typu (serwery lub urządzenia sieciowe). Strona urządzenia pokazuje jego tożsamość i interfejsy w tabeli: nazwa, alias, stan, prędkość, przepustowość, błędy, z małymi wykresami.
- **Ustawienia › Urządzenia** wylicza widziane urządzenia, agenta, który je odpytuje, i ich ostatni kontakt.
- Mapa sieci pokazuje urządzenia jako węzły.

Szablony katalogu (rodzina **Sieć**): interfejs sieciowy nieaktywny, urządzenie nieosiągalne.
