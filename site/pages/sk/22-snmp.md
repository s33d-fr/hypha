---
id: snmp
path: /sk/docs/snmp/
title: Sieťové zariadenia cez SNMP
nav: SNMP
section: Integrácie
order: 22
updated: 2026-11-19
description: Monitorujte switche, routery, NAS, tlačiarne a UPS cez SNMP v1, v2c a v3 z agenta HYPHA, bez inštalácie čohokoľvek na zariadenie.
lead: Agent sa dopytuje zariadení svojej siete a publikuje ich ako plnohodnotných hostiteľov. Tajné údaje SNMP agenta nikdy neopustia.
---
## Deklarácia zariadenia

V konfigurácii agenta, ktorý na zariadenie dosiahne, najlepšie v súbore `conf.d/20-snmp.yaml` (režim 600):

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

Ďalšie nastavenia pre jednotlivé zariadenia: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (vzory), `interface_down`.

Odporúčania:

- uprednostnite SNMPv3 s `authPriv`, s účtom len na čítanie obmedzeným na adresu agenta;
- pred zapnutím SNMP vypnite na zariadení komunitu `public`;
- overte príkazom `sudo hypha-agent check-config` a potom agenta reštartujte.

## Profily

`profile: auto` prečíta `sysObjectID` a vyberie profil:

| Profil | Čo pridáva |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: rozhrania, CPU, pamäť, úložisko |
| `mikrotik` | CPU RouterOS, teploty, ventilátory, napájacie zdroje |
| `synology` | stav diskov, zväzkov a RAID |
| ASUSTOR (zistený) | teploty, ventilátory, stav a teplota diskov, stav a využitie zväzkov; kontroly `snmp.disk.health` a `snmp.volume.health` |
| `printer` | stav tlačiarne a hladiny spotrebného materiálu |
| `ups` | UPS-MIB: nabitie batérie, doba chodu, záťaž na výstupe |

## Metriky a kontroly

| Metrika | Jednotka |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bajty za sekundu |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | percentá rýchlosti rozhrania |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pakety za sekundu |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stav |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | percentá |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | stupne, ot./min, stav |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | percentá, sekundy |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekundy, milisekundy |

Kontroly:

- `snmp.can_poll`: kritická, keď zariadenie prestane odpovedať;
- `snmp.interface.status`: kritická pri rozhraní, ktoré je administratívne zapnuté, ale nefunguje. S `interface_down: seen` (predvolené) sa počíta len rozhranie, ktoré už bolo vidieť ako funkčné: voľný port switcha zostáva OK. `always` uplatní pravidlo na každé zapnuté rozhranie.

## Trapy

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Každý prijatý trap v1 alebo v2c sa stane udalosťou (`source:snmp type:snmp_trap`), najviac 60 za minútu. Na ne môže upozorňovať monitor typu „udalosť“.

## V rozhraní

- **Infraštruktúra** filtruje podľa typu (servery alebo sieťové zariadenia). Stránka zariadenia ukazuje jeho identitu a rozhrania ako tabuľku: názov, alias, stav, rýchlosť, priepustnosť, chyby, s malými grafmi.
- **Nastavenia › Zariadenia** uvádza zistené zariadenia, agenta, ktorý sa na ne dopytuje, a ich posledný kontakt.
- Sieťová mapa zobrazuje zariadenia ako uzly.

Šablóny v katalógu (rodina **Sieť**): sieťové rozhranie nefunguje, zariadenie nedostupné.
