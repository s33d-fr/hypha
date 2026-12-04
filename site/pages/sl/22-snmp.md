---
id: snmp
path: /sl/docs/snmp/
title: Omrežne naprave prek SNMP
nav: SNMP
section: Integracije
order: 22
updated: 2026-11-19
description: Nadzorujte stikala, usmerjevalnike, NAS, tiskalnike in UPS prek SNMP v1, v2c in v3 iz agenta HYPHA, brez česar koli, nameščenega na napravi.
lead: Agent poizveduje naprave svojega omrežja in jih objavi kot polnopravne gostitelje. Skrivnosti SNMP nikoli ne zapustijo agenta.
---
## Navedba naprave

V konfiguraciji agenta, ki doseže napravo, najbolje v datoteki `conf.d/20-snmp.yaml` (način 600):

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

Druge nastavitve za posamezno napravo: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (vzorci), `interface_down`.

Nasveti:

- dajte prednost SNMPv3 z `authPriv`, z računom samo za branje, omejenim na naslov agenta;
- pred vklopom SNMP onemogočite skupnost `public` naprave;
- preverite z `sudo hypha-agent check-config`, nato znova zaženite agenta.

## Profili

`profile: auto` prebere `sysObjectID` in izbere profil:

| Profil | Kaj doda |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: vmesniki, CPU, pomnilnik, shramba |
| `mikrotik` | CPU RouterOS, temperature, ventilatorji, napajalniki |
| `synology` | stanje diskov, nosilcev in RAID |
| ASUSTOR (zaznan) | temperature, ventilatorji, stanje in temperatura diskov, stanje in zasedenost nosilcev; preverjanji `snmp.disk.health` in `snmp.volume.health` |
| `printer` | stanje tiskalnika in ravni potrošnega materiala |
| `ups` | UPS-MIB: napolnjenost baterije, avtonomija, izhodna obremenitev |

## Metrike in preverjanja

| Metrika | Enota |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bajti na sekundo |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | odstotek hitrosti vmesnika |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | paketi na sekundo |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stanje |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | odstotek |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | stopinje, vrt/min, stanje |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | odstotek, sekunde |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekunde, milisekunde |

Preverjanja:

- `snmp.can_poll`: kritično, ko naprava preneha odgovarjati;
- `snmp.interface.status`: kritično za vmesnik, ki je administrativno vklopljen, a nedelujoč. Pri `interface_down: seen` (privzeto) šteje le vmesnik, ki je bil že viden kot delujoč: prosta vrata stikala ostanejo v redu. `always` pravilo uporabi za vsak vklopljen vmesnik.

## Pasti (traps)

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Vsaka prejeta past v1 ali v2c postane dogodek (`source:snmp type:snmp_trap`), največ 60 na minuto. Monitor tipa „dogodek“ lahko nanje sproži alarm.

## V vmesniku

- **Infrastruktura** filtrira po vrsti (strežniki ali omrežne naprave). Stran naprave prikaže njeno identiteto in vmesnike v obliki tabele: ime, vzdevek, stanje, hitrost, prepustnost, napake, z majhnimi grafikoni.
- **Nastavitve › Naprave** našteje videne naprave, agenta, ki jih poizveduje, in njihov zadnji stik.
- Zemljevid omrežja prikaže naprave kot vozlišča.

Predloge kataloga (družina **Omrežje**): omrežni vmesnik nedelujoč, naprava nedosegljiva.
