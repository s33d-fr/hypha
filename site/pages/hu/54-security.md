---
id: security
path: /hu/docs/security/
title: Biztonság
nav: Biztonság
section: Adminisztráció
order: 54
updated: 2026-12-02
description: "A HYPHA biztonsági intézkedései: nyitott port nélküli ügynök, aláírt frissítések, csak olvasásra szóló összekötők, engedélylistás javítások, kivonatolt kulcsok, maszkolás, audit, franciaországi üzemeltetés."
lead: Mit tesz a HYPHA azért, hogy korlátozza, mit tehet egy ügynök, egy kulcs vagy egy fiók, és hová kerülnek az adataid.
---
## Az ügynök

- **Alapértelmezés szerint nincs nyitott port** a gazdagépen: az ügynök HTTPS-en küldi az adatait, és maga kérdezi le a szervert az utasításokért. A StatsD és az OTLP-továbbítás csak a loopback címen figyel; bármely más cím figyelmeztetést vált ki.
- **Hálózati fogadók, alapértelmezés szerint kikapcsolva**: két fogadó a gazdagép minden címén portot nyit, ha bekapcsolod őket. Az SNMP-trapek (`snmp.traps`) az UDP 162-es porton figyelnek. A syslog-fogadás (`syslog`) az 514-es porton figyel UDP-n és TCP-n. A szűkítésükhöz adj meg konkrét figyelési címet (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), sorold fel az engedélyezett syslog-küldőket a `syslog.allowed_sources` alatt, és szűrd ezeket a portokat a tűzfalon.
- **Routerek és védelem**: az ügynök csak olvasásra éri el a routert, és semmit sem változtat rajta; a csatlakoztatott eszközök közül csak a számuk hagyja el a hálózatot, és a router minden megnyitását elküldi a portjával és a célzott helyi címmel. A webes hozzáférési naplókat a helyükön olvassa, és soha nem küldi el. A Windows-bejelentkezések (4624, 4625), amelyeket az ügynök alapértelmezés szerint olvas a védelemhez, a gazdagépen maradnak, hacsak fel nem veszed a listába a Security csatornát. A már látott eszközök felismeréséhez az ügynök a gazdagépen megőrzi a MAC-címük sózott hash-ét; ez a hash nem névtelen, és soha nem hagyja el a gazdagépet. A védelem észlel, de semmit nem tilt le. Lásd: [Routerek és védelem](/hu/docs/boxes-and-defense/).
- **A szervertanúsítvány ellenőrizve**; az ellenőrzés kikapcsolása (`tls_skip_verify`) figyelmeztetést vált ki.
- **Jogosultságok**: Linuxon az ügynök rootként fut, hogy minden naplót és a `/proc` könyvtárat olvashassa. A systemd-egység megerősíti: a `/usr`, `/boot` és `/etc` számára csak olvasható, a `/home` csak olvasható, privát `/tmp`, nincs jogosultság-emelés, írás csak a `/var/lib/hypha` alatt, CPU- és memóriakorlátok. Windowson LocalSystem szolgáltatásként fut.
- **Konfiguráció**: a `hypha.yaml` 600-as módban. A titkok (SNMP, adatbázisok, felhők) az ügynök konfigurációjában maradnak, és soha nem kerülnek a szerverre; a `check-config` maszkolva mutatja őket.

## Aláírt frissítések

Minden közzétett binárist a `SHA256SUMS` sorol fel, **ed25519** aláírással. Az ügynök a beépített nyilvános kulccsal ellenőrzi az aláírást, majd a bináris összegét, aztán telepítés előtt lefuttatja a verziójának és a konfigurációnak az ellenőrzéséhez. A hiányzó vagy hibás aláírás leállítja a frissítést. Lásd: [Géppark és frissítések](/hu/docs/fleet/).

A szkriptes telepítés ellenőrzi a letöltött bináris SHA-256 összegét.

## Csak olvasásra szóló összekötők

Minden összekötő a szolgáltató által kínált legkisebb olvasási jogosultságot kéri:

| Összekötő | Kért jogosultság |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | Reader szerep az előfizetésen |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | „consumer” kulcs, a `GET` kérésre korlátozva |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | ReadOnly szerep |
| Proxmox VE | token PVEAuditor szereppel |
| Kubernetes | `get`, `list`, `watch` csomópontokon, podokon, eseményeken, munkaterheléseken; nincs titok, napló vagy `exec` |
| Adatbázisok | `pg_monitor`, `PROCESS` és `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ `monitoring` címke; csak olvasásra szóló munkamenetek |
| SNMP | csak olvasásra szóló v3-fiók, `authPriv` ajánlott |

## Engedélylistás javítások

A távoli műveletek alapértelmezés szerint ki vannak kapcsolva. Bekapcsolva csak megnevezett műveleteket engednek át, a gazdagép konfigurációja által engedélyezett szolgáltatásokon, tiltólistával (SSH, maga az ügynök, systemd). Nincs szabad parancs; a szkriptet a neve jelöli ki, az útvonala a gazdagéptől jön. Egy műveletet rendszergazdának kell jóváhagynia, és lejár, ha senki nem veszi fel. Lásd: [Magyarázat és javítás](/hu/docs/explain-and-repair/).

## Fiókok, kulcsok és nyilvántartások

- Négy szerep (olvasó, tag, rendszergazda, tulajdonos).
- 40 véletlen karakteres kulcsok; a HYPHA csak az SHA-256 ujjlenyomatukat őrzi, és csak egyszer mutatja meg őket. A betöltési kulcs nem nyitja meg a felület API-ját.
- Az értesítési csatornák titkai soha többé nem jelennek meg.
- A felületen (munkamenet-sütivel) végzett írást csak akkor fogadja el a rendszer, ha a HYPHA címéről érkezik (`Sec-Fetch-Site`, `Origin` vagy `Referer`): semmilyen más oldal, még egy szomszédos aldomain sem cselekedhet a nevedben. HTTPS-en a munkamenet-süti `__Host-` előtagot kap: semmilyen más oldal nem állíthatja be.
- Az [auditnapló](/hu/docs/accounts-and-roles/#audit-log) minden írást, a szerzőjét és az IP-címét 13 hónapig őrzi.

## Adatok

- Üzemeltetett szolgáltatás: az S33D saját infrastruktúráján, Franciaországban. Titkosítás átvitel közben (HTTPS).
- A magyarázatokat és az utólagos elemzéseket az S33D modellje írja, a saját szervereken: semmi sem megy MI-szolgáltatóhoz.
- A [maszkolás](/hu/docs/logs/#masking-sensitive-data) a titkokat az írás előtt eltávolítja, alapértelmezés szerint a `secrets` szabállyal: naplók, folyamatok parancssorai, nyomkövetések, adatbázis-lekérdezések, RUM, események, műveletek kimenetei és a modellnek küldött környezet. Az egyéni kifejezések lineáris idejű motoron futnak (RE2).
- Az S33D-ből futtatott szintetikus tesztek és webhookok csak nyilvános címeket céloznak: az S33D belső hálózata zárva van előlük.
- A nyilvános állapotoldalak és a megosztott irányítópultok csak azt teszik közzé, amit te választottál.
- Saját üzemeltetés: semmi sem hagyja el a szerveredet.

A személyes adatok kezelését az [adatvédelmi tájékoztató](/hu/privacy/) írja le.

## Sebezhetőség bejelentése

Írj a [contact@s33d.fr](mailto:contact@s33d.fr) címre a reprodukálás lépéseivel. Kérjük, adj időt a javításra a nyilvánosságra hozatal előtt.
