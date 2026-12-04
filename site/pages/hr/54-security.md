---
id: security
path: /hr/docs/security/
title: Sigurnost
nav: Sigurnost
section: Administracija
order: 54
updated: 2026-12-02
description: "Sigurnosne mjere HYPHA: agent bez otvorenih portova, potpisana ažuriranja, konektori samo za čitanje, popravci s popisa dopuštenih, hashirani ključevi, maskiranje, revizija, hosting u Francuskoj."
lead: Što HYPHA radi da ograniči što mogu agent, ključ ili račun i kamo idu vaši podaci.
---
## Agent

- **Nijedan otvoreni port** prema zadanim postavkama na hostu: agent šalje svoje podatke preko HTTPS-a i sam pita poslužitelj za upute. StatsD i OTLP relej slušaju samo na povratnoj petlji; svaka druga adresa pokreće upozorenje.
- **Mrežni primatelji, prema zadanim postavkama isključeni**: dva primatelja otvaraju port na svakoj adresi hosta čim ih uključite. SNMP trapovi (`snmp.traps`) slušaju na UDP portu 162. Primanje syslogova (`syslog`) sluša na portu 514 preko UDP-a i TCP-a. Da biste ih suzili, postavite određenu adresu slušanja (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), u `syslog.allowed_sources` navedite dopuštene pošiljatelje syslogova i filtrirajte te portove na vatrozidu.
- **Routeri i obrana**: agent čita router samo za čitanje i na njoj ništa ne mijenja; od povezanih uređaja iz mreže izlazi samo njihov broj, a svako otvaranje routera šalje se s portom i lokalnom adresom koju cilja. Zapisnici web-pristupa čitaju se na mjestu i nikad se ne šalju. Prijave u Windows (4624, 4625), koje agent za obranu čita prema zadanim postavkama, ostaju na hostu, osim ako navedete kanal Security. Kako bi prepoznao već viđene uređaje, agent na hostu čuva posoljeni hash njihovih MAC adresa; taj hash nije anoniman i nikad ne napušta host. Obrana otkriva, ali ništa ne blokira. Vidi [Routeri i obrana](/hr/docs/boxes-and-defense/).
- **Certifikat poslužitelja provjeren**; isključivanje provjere (`tls_skip_verify`) pokreće upozorenje.
- **Privilegije**: na Linuxu agent radi kao root da bi čitao sve dnevnike i `/proc`. Systemd jedinica ga učvršćuje: `/usr`, `/boot` i `/etc` za njega su samo za čitanje, `/home` samo za čitanje, privatni `/tmp`, bez eskalacije privilegija, pisanje samo pod `/var/lib/hypha`, ograničenja CPU-a i memorije. Na Windowsu radi kao servis LocalSystem.
- **Konfiguracija**: `hypha.yaml` u načinu 600. Tajne (SNMP, baze, oblaci) ostaju u konfiguraciji agenta i nikad ne idu na poslužitelj; `check-config` ih prikazuje maskirane.

## Potpisana ažuriranja

Svaka objavljena izvršna datoteka navedena je u `SHA256SUMS`, potpisanom s **ed25519**. Agent provjerava potpis javnim ključem ugrađenim u njega, zatim zbroj izvršne datoteke, a zatim je pokreće da provjeri njezinu verziju i konfiguraciju prije nego što je instalira. Nedostajući ili pogrešan potpis zaustavlja ažuriranje. Vidi [Flota i ažuriranja](/hr/docs/fleet/).

Instalacija skriptom provjerava SHA-256 zbroj preuzete izvršne datoteke.

## Konektori samo za čitanje

Svaki konektor traži najmanje dopuštenje za čitanje koje pružatelj nudi:

| Konektor | Zatraženo dopuštenje |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | uloga Reader na pretplati |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | ključ „consumer”, ograničen na `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | uloga ReadOnly |
| Proxmox VE | token s ulogom PVEAuditor |
| Kubernetes | `get`, `list`, `watch` na čvorovima, podovima, događajima, radnim opterećenjima; bez tajni, dnevnika ili `exec` |
| Baze podataka | `pg_monitor`, `PROCESS` i `REPLICATION CLIENT`, `clusterMonitor`, oznaka RabbitMQ `monitoring`; sesije samo za čitanje |
| SNMP | v3 račun samo za čitanje, preporučen `authPriv` |

## Popravci s popisa dopuštenih

Udaljene radnje prema zadanim postavkama su isključene. Kad su uključene, propuštaju samo imenovane radnje, na servisima koje dopušta konfiguracija hosta, s popisom zabranjenih (SSH, sam agent, systemd). Nema slobodne naredbe; skripta se označava imenom, njezina putanja dolazi s hosta. Radnju mora odobriti administrator i istječe ako je nitko ne preuzme. Vidi [Objašnjenje i popravak](/hr/docs/explain-and-repair/).

## Računi, ključevi i zapisi

- Četiri uloge (čitatelj, član, administrator, vlasnik).
- Ključevi od 40 nasumičnih znakova; HYPHA čuva samo njihov SHA-256 otisak i prikazuje ih samo jednom. Ključ za unos ne otvara API sučelja.
- Tajne kanala obavijesti nikad se više ne prikazuju.
- Zapis napravljen preko sučelja (kolačić sesije) prihvaća se samo ako dolazi s adrese HYPHA (`Sec-Fetch-Site`, `Origin` ili `Referer`): nijedno drugo web-mjesto, čak ni susjedna poddomena, ne djeluje u vaše ime. Preko HTTPS-a kolačić sesije ima prefiks `__Host-`: nijedno drugo mjesto ne može ga postaviti.
- [Revizijski dnevnik](/hr/docs/accounts-and-roles/#audit-log) čuva svaki zapis, njegova autora i IP adresu 13 mjeseci.

## Podaci

- Hostirana usluga: na vlastitoj infrastrukturi tvrtke S33D, u Francuskoj. Šifriranje u prijenosu (HTTPS).
- Objašnjenja i analize nakon incidenta piše model tvrtke S33D, na njezinim vlastitim poslužiteljima: ništa ne ide pružatelju umjetne inteligencije.
- [Maskiranje](/hr/docs/logs/#masking-sensitive-data) uklanja tajne prije nego što se zapišu, prema zadanim postavkama za pravilo `secrets`: dnevnici, naredbeni retci procesa, tragovi, upiti prema bazama, RUM, događaji, ispisi radnji i kontekst poslan modelu. Vlastiti izrazi izvode se na stroju s linearnim vremenom (RE2).
- Sintetički testovi i webhookovi izvedeni iz S33D-a ciljaju samo javne adrese: interna mreža tvrtke S33D za njih je zatvorena.
- Javne stranice statusa i podijeljene nadzorne ploče otkrivaju samo ono što ste odabrali.
- Vlastiti hosting: ništa ne napušta vaš poslužitelj.

Obrada osobnih podataka opisana je u [politici privatnosti](/hr/privacy/).

## Prijava ranjivosti

Pišite na [contact@s33d.fr](mailto:contact@s33d.fr) s koracima za reprodukciju. Molimo vas da nam date vremena za popravak prije bilo kakvog otkrivanja.
