---
id: snmp
path: /hr/docs/snmp/
title: Mrežni uređaji preko SNMP-a
nav: SNMP
section: Integracije
order: 22
updated: 2026-11-19
description: Nadzirite switcheve, routere, NAS, pisače i UPS preko SNMP-a v1, v2c i v3 iz HYPHA agenta, bez ičega instaliranog na uređaju.
lead: Agent ispituje uređaje svoje mreže i objavljuje ih kao potpune hostove. SNMP tajne nikad ne napuštaju agenta.
---
## Navođenje uređaja

U konfiguraciji agenta koji dosegne uređaj, po mogućnosti u datoteci `conf.d/20-snmp.yaml` (način 600):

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

Ostale postavke po uređaju: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (obrasci), `interface_down`.

Savjeti:

- dajte prednost SNMPv3 s `authPriv`, s računom samo za čitanje ograničenim na adresu agenta;
- prije uključivanja SNMP-a onemogućite zajednicu `public` uređaja;
- provjerite s `sudo hypha-agent check-config`, zatim restartirajte agenta.

## Profili

`profile: auto` čita `sysObjectID` i bira profil:

| Profil | Što dodaje |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: sučelja, CPU, memorija, pohrana |
| `mikrotik` | RouterOS CPU, temperature, ventilatori, napajanja |
| `synology` | stanje diskova, volumena i RAID-a |
| ASUSTOR (otkriven) | temperature, ventilatori, stanje i temperatura diskova, stanje i popunjenost volumena; provjere `snmp.disk.health` i `snmp.volume.health` |
| `printer` | stanje pisača i razine potrošnog materijala |
| `ups` | UPS-MIB: napunjenost baterije, autonomija, izlazno opterećenje |

## Metrike i provjere

| Metrika | Jedinica |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bajtova u sekundi |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | postotak brzine sučelja |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | paketa u sekundi |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stanje |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | postotak |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | stupnjevi, okr/min, stanje |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | postotak, sekunde |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekunde, milisekunde |

Provjere:

- `snmp.can_poll`: kritično kad uređaj prestane odgovarati;
- `snmp.interface.status`: kritično za sučelje koje je administrativno uključeno, a ne radi. S `interface_down: seen` (zadano) računa se samo sučelje koje je već viđeno kao aktivno: slobodan port switcha ostaje u redu. `always` primjenjuje pravilo na svako uključeno sučelje.

## Trapovi

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Svaki primljeni trap v1 ili v2c postaje događaj (`source:snmp type:snmp_trap`), najviše 60 u minuti. Monitor tipa „događaj“ može na njih alarmirati.

## U sučelju

- **Infrastruktura** filtrira po vrsti (poslužitelji ili mrežni uređaji). Stranica uređaja prikazuje njegov identitet i sučelja u obliku tablice: naziv, alias, stanje, brzina, propusnost, pogreške, s malim grafikonima.
- **Postavke › Uređaji** navodi viđene uređaje, agenta koji ih ispituje i njihov posljednji kontakt.
- Karta mreže prikazuje uređaje kao čvorove.

Predlošci kataloga (obitelj **Mreža**): mrežno sučelje ne radi, uređaj nedostupan.
