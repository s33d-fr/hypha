---
id: snmp
path: /sv/docs/snmp/
title: Nätverksenheter via SNMP
nav: SNMP
section: Integrationer
order: 22
updated: 2026-11-19
description: Övervaka switchar, routrar, NAS, skrivare och UPS via SNMP v1, v2c och v3 från en HYPHA-agent, utan att installera något på enheten.
lead: En agent frågar enheterna i sitt nätverk och publicerar dem som fullvärdiga värdar. SNMP-hemligheter lämnar aldrig agenten.
---
## Deklarera en enhet

I konfigurationen för en agent som når enheten, helst en fil `conf.d/20-snmp.yaml` (läge 600):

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

Övriga inställningar per enhet: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (mönster), `interface_down`.

Råd:

- föredra SNMPv3 med `authPriv`, med ett skrivskyddat konto begränsat till agentens adress;
- stäng av enhetens community `public` innan du slår på SNMP;
- kontrollera med `sudo hypha-agent check-config` och starta sedan om agenten.

## Profiler

`profile: auto` läser `sysObjectID` och väljer profil:

| Profil | Vad den lägger till |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: gränssnitt, CPU, minne, lagring |
| `mikrotik` | CPU, temperaturer, fläktar och nätaggregat i RouterOS |
| `synology` | tillstånd för diskar, volymer och RAID |
| ASUSTOR (upptäcks) | temperaturer, fläktar, tillstånd och temperatur för diskar, tillstånd och användning för volymer; kontrollerna `snmp.disk.health` och `snmp.volume.health` |
| `printer` | skrivarens tillstånd och nivåer för förbrukningsmaterial |
| `ups` | UPS-MIB: batteriladdning, drifttid, utgångsbelastning |

## Mätvärden och kontroller

| Mätvärde | Enhet |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | byte per sekund |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | procent av gränssnittets hastighet |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | paket per sekund |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | tillstånd |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | procent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | grader, varv per minut, tillstånd |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | procent, sekunder |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekunder, millisekunder |

Kontroller:

- `snmp.can_poll`: kritisk när enheten slutar svara;
- `snmp.interface.status`: kritisk för ett gränssnitt som är administrativt uppe men nere. Med `interface_down: seen` (standard) räknas bara ett gränssnitt som redan setts uppe: en ledig switchport förblir OK. `always` tillämpar regeln på varje gränssnitt som är uppe.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Varje mottagen v1- eller v2c-trap blir en händelse (`source:snmp type:snmp_trap`), högst 60 per minut. En övervakare av typen ”händelse” kan larma på dem.

## I gränssnittet

- **Infrastruktur** filtrerar efter typ (servrar eller nätverksenheter). En enhets sida visar dess identitet och dess gränssnitt som en tabell: namn, alias, tillstånd, hastighet, genomströmning, fel, med små diagram.
- **Inställningar › Enheter** listar de enheter som setts, agenten som frågar dem och deras senaste kontakt.
- Nätverkskartan visar enheter som noder.

Mallar i katalogen (familjen **Nätverk**): nätverksgränssnitt nere, enhet onåbar.
