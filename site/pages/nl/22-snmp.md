---
id: snmp
path: /nl/docs/snmp/
title: Netwerkapparaten via SNMP
nav: SNMP
section: Integraties
order: 22
updated: 2026-11-19
description: Monitor switches, routers, NAS-systemen, printers en UPS’en via SNMP v1, v2c en v3 vanuit een HYPHA-agent, zonder iets op het apparaat te installeren.
lead: Een agent bevraagt de apparaten van zijn netwerk en publiceert ze als volwaardige hosts. SNMP-geheimen verlaten de agent nooit.
---
## Een apparaat declareren

In de configuratie van een agent die het apparaat bereikt, bij voorkeur een bestand `conf.d/20-snmp.yaml` (modus 600):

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

Overige instellingen per apparaat: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (patronen), `interface_down`.

Adviezen:

- geef de voorkeur aan SNMPv3 met `authPriv`, met een account met alleen leesrechten dat is beperkt tot het adres van de agent;
- schakel de community `public` van het apparaat uit voordat je SNMP inschakelt;
- controleer met `sudo hypha-agent check-config` en herstart daarna de agent.

## Profielen

`profile: auto` leest `sysObjectID` en kiest het profiel:

| Profiel | Wat het toevoegt |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfaces, CPU, geheugen, opslag |
| `mikrotik` | CPU, temperaturen, ventilatoren en voedingen van RouterOS |
| `synology` | status van schijven, volumes en RAID |
| ASUSTOR (gedetecteerd) | temperaturen, ventilatoren, status en temperatuur van schijven, status en gebruik van volumes; controles `snmp.disk.health` en `snmp.volume.health` |
| `printer` | printerstatus en niveaus van verbruiksartikelen |
| `ups` | UPS-MIB: acculading, looptijd, uitgangsbelasting |

## Metrieken en controles

| Metriek | Eenheid |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bytes per seconde |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | procent van de interfacesnelheid |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pakketten per seconde |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | status |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | procent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | graden, RPM, status |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | procent, seconden |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | seconden, milliseconden |

Controles:

- `snmp.can_poll`: kritiek wanneer het apparaat niet meer antwoordt;
- `snmp.interface.status`: kritiek voor een interface die administratief up is maar down staat. Met `interface_down: seen` (standaard) telt alleen een interface die al eens up is gezien: een vrije switchpoort blijft OK. `always` past de regel toe op elke up-interface.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Elke ontvangen v1- of v2c-trap wordt een gebeurtenis (`source:snmp type:snmp_trap`), maximaal 60 per minuut. Een monitor van het type “gebeurtenis” kan erop alarmeren.

## In de interface

- **Infrastructuur** filtert op type (servers of netwerkapparaten). De pagina van een apparaat toont zijn identiteit en zijn interfaces als tabel: naam, alias, status, snelheid, doorvoer, fouten, met kleine grafieken.
- **Instellingen › Apparaten** toont de geziene apparaten, de agent die ze bevraagt en hun laatste contact.
- De netwerkkaart toont apparaten als knooppunten.

Sjablonen uit de catalogus (familie **Netwerk**): netwerkinterface down, apparaat onbereikbaar.
