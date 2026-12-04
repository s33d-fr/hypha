---
id: snmp
path: /cs/docs/snmp/
title: Síťová zařízení přes SNMP
nav: SNMP
section: Integrace
order: 22
updated: 2026-11-19
description: Monitorujte switche, routery, NAS, tiskárny a UPS přes SNMP v1, v2c a v3 z agenta HYPHA, aniž by se na zařízení cokoli instalovalo.
lead: Agent se dotazuje zařízení své sítě a publikuje je jako plnohodnotné hostitele. Tajné údaje SNMP agenta nikdy neopustí.
---
## Deklarace zařízení

V konfiguraci agenta, který na zařízení dosáhne, nejlépe v souboru `conf.d/20-snmp.yaml` (režim 600):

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

Další nastavení pro jednotlivá zařízení: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (vzory), `interface_down`.

Doporučení:

- dejte přednost SNMPv3 s `authPriv`, s účtem jen pro čtení omezeným na adresu agenta;
- před zapnutím SNMP vypněte na zařízení komunitu `public`;
- ověřte příkazem `sudo hypha-agent check-config` a poté agenta restartujte.

## Profily

`profile: auto` přečte `sysObjectID` a vybere profil:

| Profil | Co přidává |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: rozhraní, CPU, paměť, úložiště |
| `mikrotik` | CPU RouterOS, teploty, ventilátory, napájecí zdroje |
| `synology` | stav disků, svazků a RAID |
| ASUSTOR (zjištěný) | teploty, ventilátory, stav a teplota disků, stav a využití svazků; kontroly `snmp.disk.health` a `snmp.volume.health` |
| `printer` | stav tiskárny a hladiny spotřebního materiálu |
| `ups` | UPS-MIB: nabití baterie, doba chodu, zátěž na výstupu |

## Metriky a kontroly

| Metrika | Jednotka |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bajty za sekundu |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | procenta rychlosti rozhraní |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pakety za sekundu |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stav |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | procenta |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | stupně, ot./min, stav |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | procenta, sekundy |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | sekundy, milisekundy |

Kontroly:

- `snmp.can_poll`: kritická, když zařízení přestane odpovídat;
- `snmp.interface.status`: kritická u rozhraní, které je administrativně zapnuté, ale nefunguje. S `interface_down: seen` (výchozí) se počítá jen rozhraní, které už bylo viděno jako funkční: volný port switche zůstává OK. `always` uplatní pravidlo na každé zapnuté rozhraní.

## Trapy

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Každý přijatý trap v1 nebo v2c se stane událostí (`source:snmp type:snmp_trap`), nejvýše 60 za minutu. Na ně může upozorňovat monitor typu „událost“.

## V rozhraní

- **Infrastruktura** filtruje podle typu (servery nebo síťová zařízení). Stránka zařízení ukazuje jeho identitu a rozhraní jako tabulku: název, alias, stav, rychlost, propustnost, chyby, s malými grafy.
- **Nastavení › Zařízení** uvádí zjištěná zařízení, agenta, který se na ně dotazuje, a jejich poslední kontakt.
- Síťová mapa zobrazuje zařízení jako uzly.

Šablony v katalogu (rodina **Síť**): síťové rozhraní nefunguje, zařízení nedostupné.
