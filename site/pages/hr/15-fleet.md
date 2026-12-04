---
id: fleet
path: /hr/docs/fleet/
title: Flota agenata i potpisana ažuriranja
nav: Flota i ažuriranja
section: Instalacija agenta
order: 15
updated: 2026-11-19
description: Pratite verziju i stanje svakog agenta, ažurirajte cijelu flotu iz sučelja s potpisanim i provjerenim izvršnim datotekama.
lead: U sučelju odaberite ciljnu verziju i svaki se agent ažurira sam nakon što provjeri potpis izvršne datoteke.
---
## Stranica Agenti

**Postavke › Agenti** navodi svakog agenta: host, verzija (obojena ako zaostaje), sustav, posljednji kontakt, stanje svakog sakupljača i integracije, mogućnosti (radnje, privatni sintetički testovi, automatsko ažuriranje, SNMP uređaji) i posljednja pogreška.

## Kontrolni kanal

Agent svakih 30 sekundi (`control.interval`) ispituje poslužitelj. Čita svoju ciljnu verziju, odobrene radnje i sintetičke testove koji su mu dodijeljeni. Poslužitelj se nikad ne spaja na agenta: na vašim se računalima ne otvara nijedan port.

## Ažuriranje flote

1. U konfiguraciji dotičnih agenata postavite `auto_update: true`.
2. U **Postavke › Agenti** odaberite jednog agenta, više njih ili cijelu flotu jednog sustava, zatim odaberite ciljnu verziju.
3. Stanje pratite uživo: preuzimanje, provjera, instalacija, zatim nova verzija pri sljedećem kontaktu.

Pri svakom ažuriranju agent:

1. preuzima `SHA256SUMS` i njegov potpis `SHA256SUMS.sig` iz `<url>/install/`;
2. provjerava potpis **ed25519** javnim ključem ugrađenim u agenta;
3. preuzima izvršnu datoteku za svoju platformu i provjerava njezin SHA-256 zbroj;
4. pokreće novu izvršnu datoteku kako bi provjerio njezinu verziju i trenutačnu konfiguraciju;
5. instalira je, a zatim se restartira: na Linuxu preko systemd-a, na Windowsu preko odvojenog procesa.

Potpis koji nedostaje ili je pogrešan zaustavlja sve: agent zadržava svoju izvršnu datoteku i prijavljuje neuspjeh. Potpisani `SHA256SUMS` mora navoditi `version.txt`: izdanje bez tog retka odbija se. Neuspjeh se ponavlja nakon sat vremena, najviše tri puta.

Automatska ažuriranja nikad se ne vraćaju na stariju verziju: cilj niži od pokrenute verzije odbija se („downgrade refused“ u stupcu Ažuriranje). Za povratak predložite i odobrite radnju **Ažuriraj agenta** prema toj verziji.

Postavljanje ciljne verzije zahtijeva sesiju otvorenu u sučelju: aplikacijski ključ odbija se (403).

Na Linuxu `/usr` ostaje samo za čitanje za agenta: provjerenu izvršnu datoteku priprema pod `/var/lib/hypha`, a pri sljedećem pokretanju jedinice potpis se ponovno provjerava i datoteka instalira.

U spremniku se agent nikad ne ažurira sam: promijenite verziju slike.

## Antivirus i automatska ažuriranja

Prije instalacije nove verzije agent jednom pokreće preuzetu izvršnu datoteku (`version`, zatim `check-config`). Neki antivirusni proizvodi zadržavaju to prvo pokretanje nepoznate izvršne datoteke (oko minute kod Norton 360), odbijaju ga („Access denied“) ili datoteku stavljaju u karantenu.

Agent čeka najviše 3 minute. Nakon toga, ili ako je pokretanje odbijeno, zadržava svoju izvršnu datoteku i prijavljuje stanje **blokirano antivirusom** (kôd `blocked_by_security_software`), s punom porukom. Stranica Agenti prikazuje ga na vrhu, s popisom pogođenih agenata.

Rješenje, jedno od dva:

1. u antivirusu dopustite mapu `C:\ProgramData\Hypha\update\` (na Linuxu `/var/lib/hypha/update/`: montiranje `noexec`, SELinux ili fapolicyd);
2. ili jednom pokrenite novu izvršnu datoteku kao administrator, kako bi je antivirus upoznao.

Zatim ponovno pokrenite servis **HyphaAgent**: novi pokušaj počinje pri sljedećem kontaktu, bez čekanja na sat vremena. Inače agent pokušava ponovno nakon sat vremena, najviše tri puta.

## Vlastiti identitet svakog agenta

Pri prvom kontaktu svaki agent od poslužitelja prima tajnu koja pripada samo njemu. Čuva je u svojoj mapi stanja (`/var/lib/hypha/agent_secret`, čitljiva samo za root; na Windowsu `C:\ProgramData\Hypha\agent_secret`, samo SYSTEM i administratori) i predočuje je uz svaki zahtjev. Poslužitelj čuva samo njezin otisak. Kad agent jednom predoči tajnu, poslužitelj odbija svaki zahtjev s njegovim identifikatorom bez te tajne: drugo računalo koje posjeduje ključ za unos više se ne može lažno predstavljati kao on niti preuzeti njegove radnje. Agent više ne mijenja organizaciju bez predočenja svoje tajne.

Ponovno instaliran agent koji je izgubio mapu stanja odbija se („agent identity refused“ u njegovoj posljednjoj pogrešci). Odaberite ga na stranici Agenti, zatim **Resetiraj identitet** (administrator, otvorena sesija): pri sljedećem kontaktu prima novu tajnu.

Agenti 0.15 i stariji nemaju vlastitu tajnu i rade kao prije.

## Vlastiti hosting

Komplet za vlastiti hosting poslužuje potpisane izvršne datoteke i njihov potpis pod `/install/` na vašem poslužitelju: vaši se agenti ažuriraju iz vaših prostorija, bez dosezanja S33D-a.
