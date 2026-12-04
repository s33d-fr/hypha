---
id: snmp
path: /nb/docs/snmp/
title: Nettverksenheter over SNMP
nav: SNMP
section: Integrasjoner
order: 22
updated: 2026-11-19
description: Overvåk svitsjer, rutere, NAS, skrivere og UPS over SNMP v1, v2c og v3 fra en HYPHA-agent, uten at noe er installert på enheten.
lead: En agent spør enhetene på nettverket sitt og publiserer dem som fullverdige verter. SNMP-hemmeligheter forlater aldri agenten.
---
## Deklarer en enhet

I konfigurasjonen til en agent som når enheten, helst en fil `conf.d/20-snmp.yaml` (modus 600):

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

Andre innstillinger per enhet: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (mønstre), `interface_down`.

Råd:

- foretrekk SNMPv3 med `authPriv`, med en skrivebeskyttet konto begrenset til agentens adresse;
- deaktiver enhetens `public`-community før du slår på SNMP;
- kontroller med `sudo hypha-agent check-config`, og start deretter agenten på nytt.

## Profiler

`profile: auto` leser `sysObjectID` og velger profilen:

| Profil | Hva den legger til |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: grensesnitt, CPU, minne, lagring |
| `mikrotik` | RouterOS: CPU, temperaturer, vifter, strømforsyninger |
| `synology` | tilstand for disker, volumer og RAID |
| ASUSTOR (oppdaget) | temperaturer, vifter, disktilstand og -temperatur, volumtilstand og -bruk; kontrollene `snmp.disk.health` og `snmp.volume.health` |
| `printer` | skrivertilstand og forsyningsnivåer |
| `ups` | UPS-MIB: batteriladning, driftstid, utgangsbelastning |

## Metrikker og kontroller

| Metrikk | Enhet |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | byte per sekund |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | prosent av grensesnittets hastighet |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pakker per sekund |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | tilstand |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | prosent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | grader, RPM, tilstand |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | prosent, sekunder |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekunder, millisekunder |

Kontroller:

- `snmp.can_poll`: kritisk når enheten slutter å svare;
- `snmp.interface.status`: kritisk for et grensesnitt som er administrativt oppe, men nede. Med `interface_down: seen` (standard) teller bare et grensesnitt som allerede er sett oppe: en ledig svitsjport forblir OK. `always` bruker regelen på alle grensesnitt som er oppe.

## Traps

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Hver v1- eller v2c-trap som mottas, blir en hendelse (`source:snmp type:snmp_trap`), høyst 60 per minutt. En «hendelse»-overvåker kan varsle om dem.

## I grensesnittet

- **Infrastruktur** filtrerer etter type (servere eller nettverksenheter). Enhetssiden viser identiteten og grensesnittene som en tabell: navn, alias, tilstand, hastighet, gjennomstrømning, feil, med små diagrammer.
- **Innstillinger › Enheter** viser enhetene som er sett, agenten som spør dem og siste kontakt.
- Nettverkskartet viser enhetene som noder.

Maler i katalogen (familien **Nettverk**): nettverksgrensesnitt nede, enhet utilgjengelig.
