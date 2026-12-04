---
id: snmp
path: /hu/docs/snmp/
title: Hálózati eszközök SNMP-n keresztül
nav: SNMP
section: Integrációk
order: 22
updated: 2026-11-19
description: Figyelj switcheket, routereket, NAS-okat, nyomtatókat és szünetmentes tápegységeket SNMP v1, v2c és v3 protokollon egy HYPHA-ügynökkel, az eszközre telepített bármi nélkül.
lead: Egy ügynök lekérdezi a hálózata eszközeit, és teljes értékű gazdagépként teszi közzé őket. Az SNMP-titkok soha nem hagyják el az ügynököt.
---
## Eszköz deklarálása

Annak az ügynöknek a konfigurációjában, amely eléri az eszközt, lehetőleg egy `conf.d/20-snmp.yaml` fájlban (600-as mód):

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

További eszközönkénti beállítások: `port` (161), `timeout` (5 s), `retries`, `context`, `interfaces_exclude` (minták), `interface_down`.

Tanácsok:

- az `authPriv` szintű SNMPv3-at részesítsd előnyben, az ügynök címére korlátozott, csak olvasási jogú fiókkal;
- az SNMP bekapcsolása előtt tiltsd le az eszköz `public` közösségét;
- ellenőrizd a `sudo hypha-agent check-config` paranccsal, majd indítsd újra az ügynököt.

## Profilok

A `profile: auto` beolvassa a `sysObjectID` értéket, és kiválasztja a profilt:

| Profil | Mit ad hozzá |
|---|---|
| `generic` | MIB-II, IF-MIB, HOST-RESOURCES-MIB: interfészek, CPU, memória, tárolás |
| `mikrotik` | RouterOS CPU, hőmérsékletek, ventilátorok, tápegységek |
| `synology` | lemez-, kötet- és RAID-állapot |
| ASUSTOR (felismerve) | hőmérsékletek, ventilátorok, lemezállapot és -hőmérséklet, kötetállapot és -használat; `snmp.disk.health` és `snmp.volume.health` ellenőrzések |
| `printer` | nyomtatóállapot és kellékszintek |
| `ups` | UPS-MIB: akkumulátortöltés, üzemidő, kimeneti terhelés |

## Metrikák és ellenőrzések

| Metrika | Egység |
|---|---|
| `snmp.ifBandwidthIn`, `.ifBandwidthOut` | bájt másodpercenként |
| `snmp.ifBandwidthInUsage`, `.OutUsage` | az interfész sebességének százaléka |
| `snmp.ifInErrors`, `.ifOutErrors`, `.ifInDiscards`, `.ifOutDiscards` | csomag másodpercenként |
| `snmp.ifOperStatus`, `snmp.ifAdminStatus` | állapot |
| `snmp.cpu.usage`, `snmp.memory.usage`, `snmp.storage.usage` | százalék |
| `snmp.temperature`, `snmp.fan.speed`, `snmp.psu.status` | fok, fordulat/perc, állapot |
| `snmp.ups.battery.charge`, `.runtime`, `.load` | százalék, másodperc |
| `snmp.sysUpTimeInstance`, `snmp.poll.duration` | másodperc, ezredmásodperc |

Ellenőrzések:

- `snmp.can_poll`: kritikus, ha az eszköz nem válaszol többé;
- `snmp.interface.status`: kritikus az adminisztratívan felkapcsolt, de leesett interfészre. Az `interface_down: seen` (alapértelmezés) értéknél csak a korábban már felkapcsolva látott interfész számít: egy szabad switchport OK marad. Az `always` a szabályt minden felkapcsolt interfészre alkalmazza.

## Trapek

```yaml
snmp:
  traps: {enabled: true, listen: "0.0.0.0:162", community: readonly}
```

Minden fogadott v1 vagy v2c trap eseménnyé válik (`source:snmp type:snmp_trap`), percenként legfeljebb 60. Egy „esemény” monitor riaszthat rájuk.

## A felületen

- Az **Infrastruktúra** típus szerint szűr (szerverek vagy hálózati eszközök). Az eszköz oldala az azonosítóját és az interfészeit táblázatban mutatja: név, alias, állapot, sebesség, átbocsátás, hibák, kis grafikonokkal.
- A **Beállítások › Eszközök** oldal felsorolja a látott eszközöket, a lekérdező ügynököt és az utolsó kapcsolatfelvételt.
- A hálózati térkép az eszközöket csomópontként mutatja.

Katalógussablonok (**Hálózat** család): leesett hálózati interfész, elérhetetlen eszköz.
