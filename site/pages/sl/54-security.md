---
id: security
path: /sl/docs/security/
title: Varnost
nav: Varnost
section: Upravljanje
order: 54
updated: 2026-12-02
description: "Varnostni ukrepi HYPHA: agent brez odprtih vrat, podpisane posodobitve, konektorji samo za branje, popravila s seznama dovoljenih, zgoščeni ključi, maskiranje, revizija, gostovanje v Franciji."
lead: Kaj HYPHA stori, da omeji, kaj lahko naredijo agent, ključ ali račun, in kam gredo vaši podatki.
---
## Agent

- **Nobenih odprtih vrat** privzeto na gostitelju: agent pošilja podatke prek HTTPS in sam sprašuje strežnik po navodilih. StatsD in rele OTLP poslušata samo na povratni zanki; vsak drug naslov sproži opozorilo.
- **Omrežni sprejemniki, privzeto izklopljeni**: dva sprejemnika odpreta vrata na vsakem naslovu gostitelja, ko ju vklopite. Pasti SNMP (`snmp.traps`) poslušajo na vratih UDP 162. Sprejem syslog (`syslog`) posluša na vratih 514 prek UDP in TCP. Za zožitev nastavite poseben naslov poslušanja (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), na seznam `syslog.allowed_sources` vpišite dovoljene pošiljatelje syslog in ta vrata filtrirajte na požarnem zidu.
- **Usmerjevalniki in obramba**: agent usmerjevalnik bere samo za branje in na njej ničesar ne spreminja; od povezanih naprav iz omrežja odide samo njihovo število, vsako odprtje usmerjevalnika pa se pošlje z vrati in lokalnim naslovom, ki ju cilja. Dnevniki dostopa do spleta se berejo na mestu in se nikoli ne pošiljajo. Prijave v Windows (4624, 4625), ki jih agent za obrambo privzeto bere, ostanejo na gostitelju, razen če navedete kanal Security. Da bi prepoznal že videne naprave, agent na gostitelju hrani soljeno zgoščeno vrednost njihovih naslovov MAC; ta vrednost ni anonimna in nikoli ne zapusti gostitelja. Obramba zaznava, a ničesar ne blokira. Glejte [Usmerjevalniki in obramba](/sl/docs/boxes-and-defense/).
- **Potrdilo strežnika preverjeno**; izklop preverjanja (`tls_skip_verify`) sproži opozorilo.
- **Privilegiji**: v Linuxu agent teče kot root, da prebere vse dnevnike in `/proc`. Enota systemd ga utrjuje: `/usr`, `/boot` in `/etc` so zanj samo za branje, `/home` samo za branje, zasebni `/tmp`, brez stopnjevanja privilegijev, pisanje samo pod `/var/lib/hypha`, omejitve CPU in pomnilnika. V Windowsu teče kot storitev LocalSystem.
- **Nastavitev**: `hypha.yaml` v načinu 600. Skrivnosti (SNMP, baze, oblaki) ostanejo v nastavitvi agenta in nikoli ne gredo na strežnik; `check-config` jih prikaže maskirane.

## Podpisane posodobitve

Vsaka objavljena izvršljiva datoteka je navedena v `SHA256SUMS`, podpisanem z **ed25519**. Agent preveri podpis z javnim ključem, vgrajenim vanj, nato vsoto izvršljive datoteke, nato jo zažene, da preveri njeno različico in nastavitev, preden jo namesti. Manjkajoč ali napačen podpis ustavi posodobitev. Glejte [Flota in posodobitve](/sl/docs/fleet/).

Namestitev s skriptom preveri vsoto SHA-256 prenesene izvršljive datoteke.

## Konektorji samo za branje

Vsak konektor zahteva najmanjše dovoljenje za branje, ki ga ponuja ponudnik:

| Konektor | Zahtevano dovoljenje |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | vloga Reader na naročnini |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | ključ „consumer“, omejen na `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | vloga ReadOnly |
| Proxmox VE | žeton z vlogo PVEAuditor |
| Kubernetes | `get`, `list`, `watch` na vozliščih, podih, dogodkih, delovnih obremenitvah; brez skrivnosti, dnevnikov ali `exec` |
| Baze podatkov | `pg_monitor`, `PROCESS` in `REPLICATION CLIENT`, `clusterMonitor`, oznaka RabbitMQ `monitoring`; seje samo za branje |
| SNMP | račun v3 samo za branje, priporočen `authPriv` |

## Popravila s seznama dovoljenih

Oddaljena dejanja so privzeto izklopljena. Ko so vklopljena, prepuščajo samo poimenovana dejanja, na storitvah, ki jih dovoljuje nastavitev gostitelja, s seznamom prepovedanih (SSH, sam agent, systemd). Nobenega poljubnega ukaza; skript je določen z imenom, njegova pot izvira od gostitelja. Dejanje mora odobriti skrbnik in poteče, če ga nihče ne prevzame. Glejte [Razlaga in popravilo](/sl/docs/explain-and-repair/).

## Računi, ključi in zapisi

- Štiri vloge (bralec, član, skrbnik, lastnik).
- Ključi iz 40 naključnih znakov; HYPHA hrani samo njihov prstni odtis SHA-256 in jih prikaže samo enkrat. Ključ za zajem ne odpre API-ja vmesnika.
- Skrivnosti kanalov za obveščanje se nikoli več ne prikažejo.
- Zapis, narejen prek vmesnika (piškotek seje), je sprejet samo, če prihaja z naslova HYPHA (`Sec-Fetch-Site`, `Origin` ali `Referer`): nobeno drugo spletno mesto, niti sosednja poddomena, ne deluje v vašem imenu. Prek HTTPS ima piškotek seje predpono `__Host-`: nobeno drugo mesto ga ne more nastaviti.
- [Dnevnik revizije](/sl/docs/accounts-and-roles/#audit-log) hrani vsak zapis, njegovega avtorja in naslov IP 13 mesecev.

## Podatki

- Gostovana storitev: na lastni infrastrukturi družbe S33D, v Franciji. Šifriranje med prenosom (HTTPS).
- Razlage in analize po incidentu piše model družbe S33D, na njenih lastnih strežnikih: nič ne gre ponudniku umetne inteligence.
- [Maskiranje](/sl/docs/logs/#masking-sensitive-data) odstrani skrivnosti, preden se zapišejo, privzeto za pravilo `secrets`: dnevniki, ukazne vrstice procesov, sledi, poizvedbe po bazah, RUM, dogodki, izpisi dejanj in kontekst, poslan modelu. Lastni izrazi tečejo na stroju z linearnim časom (RE2).
- Sintetični testi in spletni klici, izvedeni iz S33D, ciljajo samo javne naslove: notranje omrežje družbe S33D jim je zaprto.
- Javne strani stanja in deljene nadzorne plošče razkrijejo samo to, kar ste izbrali.
- Lastno gostovanje: nič ne zapusti vašega strežnika.

Obdelava osebnih podatkov je opisana v [politiki zasebnosti](/sl/privacy/).

## Prijava ranljivosti

Pišite na [contact@s33d.fr](mailto:contact@s33d.fr) s koraki za ponovitev. Prosimo, dajte nam čas za popravek pred kakršnim koli razkritjem.
