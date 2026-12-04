---
id: snmp
path: /ro/docs/snmp/
title: Dispozitive de rețea prin SNMP
nav: SNMP
section: Integrări
order: 22
updated: 2026-11-19
description: Monitorizează switch-uri, routere, NAS-uri, imprimante și UPS-uri prin SNMP v1, v2c și v3 dintr-un agent HYPHA, fără să instalezi nimic pe dispozitiv.
lead: Un agent interoghează dispozitivele rețelei sale și le publică drept gazde complete. Secretele SNMP nu părăsesc niciodată agentul.
---
## Declară un dispozitiv

În configurația unui agent care ajunge la dispozitiv, de preferință într-un fișier `conf.d/20-snmp.yaml` (mod 600):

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

Alte setări pe dispozitiv: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (tipare), `interface_down`.

Sfaturi:

- preferă SNMPv3 cu `authPriv`, cu un cont doar în citire limitat la adresa agentului;
- dezactivează comunitatea `public` a dispozitivului înainte de a porni SNMP;
- verifică cu `sudo hypha-agent check-config`, apoi repornește agentul.

## Profiluri

`profile: auto` citește `sysObjectID` și alege profilul:

| Profil | Ce adaugă |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfețe, CPU, memorie, stocare |
| `mikrotik` | CPU RouterOS, temperaturi, ventilatoare, surse de alimentare |
| `synology` | starea discurilor, volumelor și RAID |
| ASUSTOR (detectat) | temperaturi, ventilatoare, starea și temperatura discurilor, starea și utilizarea volumelor; verificările `snmp.disk.health` și `snmp.volume.health` |
| `printer` | starea imprimantei și nivelurile consumabilelor |
| `ups` | UPS-MIB: încărcarea bateriei, autonomie, sarcina la ieșire |

## Metrici și verificări

| Metrică | Unitate |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | octeți pe secundă |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | procent din viteza interfeței |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | pachete pe secundă |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | stare |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | procent |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | grade, rotații pe minut, stare |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | procent, secunde |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | secunde, milisecunde |

Verificări:

- `snmp.can_poll`: critică dacă dispozitivul nu mai răspunde;
- `snmp.interface.status`: critică pentru o interfață activată administrativ, dar căzută. Cu `interface_down: seen` (implicit), contează doar o interfață văzută deja activă: un port liber de switch rămâne OK. `always` aplică regula oricărei interfețe activate.

## Trap-uri

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Fiecare trap v1 sau v2c primit devine un eveniment (`source:snmp type:snmp_trap`), cel mult 60 pe minut. Un monitor de „eveniment” poate alerta pe baza lor.

## În interfață

- **Infrastructură** filtrează după tip (servere sau dispozitive de rețea). Pagina unui dispozitiv îi arată identitatea și interfețele sub formă de tabel: nume, alias, stare, viteză, debit, erori, cu mici grafice.
- **Setări › Dispozitive** listează dispozitivele văzute, agentul care le interoghează și ultimul lor contact.
- Harta rețelei arată dispozitivele ca noduri.

Șabloane din catalog (familia **Rețea**): interfață de rețea căzută, dispozitiv inaccesibil.
