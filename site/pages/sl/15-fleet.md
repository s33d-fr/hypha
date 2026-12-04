---
id: fleet
path: /sl/docs/fleet/
title: Flota agentov in podpisane posodobitve
nav: Flota in posodobitve
section: Namestitev agenta
order: 15
updated: 2026-11-19
description: Spremljajte različico in stanje vsakega agenta, posodobite celotno floto iz vmesnika s podpisanimi in preverjenimi izvedljivimi datotekami.
lead: V vmesniku izberite ciljno različico in vsak agent se posodobi sam, potem ko preveri podpis izvedljive datoteke.
---
## Stran Agenti

**Nastavitve › Agenti** našteje vsakega agenta: gostitelj, različica (obarvana, če zaostaja), sistem, zadnji stik, stanje vsakega zbiralnika in integracije, zmožnosti (ukrepi, zasebni sintetični testi, samodejna posodobitev, naprave SNMP) in zadnja napaka.

## Nadzorni kanal

Agent vsakih 30 sekund (`control.interval`) povpraša strežnik. Prebere svojo ciljno različico, odobrene ukrepe in sintetične teste, dodeljene njemu. Strežnik se nikoli ne poveže z agentom: na vaših strojih se ne odpre nobena vrata.

## Posodobitev flote

1. V konfiguraciji zadevnih agentov nastavite `auto_update: true`.
2. V **Nastavitve › Agenti** izberite enega agenta, več agentov ali celotno floto enega sistema, nato izberite ciljno različico.
3. Stanje spremljajte v živo: prenos, preverjanje, namestitev, nato nova različica ob naslednjem stiku.

Ob vsaki posodobitvi agent:

1. prenese `SHA256SUMS` in njegov podpis `SHA256SUMS.sig` iz `<url>/install/`;
2. preveri podpis **ed25519** z javnim ključem, vgrajenim v agenta;
3. prenese izvedljivo datoteko za svojo platformo in preveri njeno vsoto SHA-256;
4. zažene novo izvedljivo datoteko, da preveri njeno različico in trenutno konfiguracijo;
5. jo namesti in se nato ponovno zažene: v Linuxu prek systemd, v Windows prek ločenega procesa.

Manjkajoč ali napačen podpis ustavi vse: agent obdrži svojo izvedljivo datoteko in prijavi napako. Podpisani `SHA256SUMS` mora navajati `version.txt`: izdaja brez te vrstice je zavrnjena. Neuspeh se ponovi čez eno uro, največ trikrat.

Samodejne posodobitve se nikoli ne vrnejo na starejšo različico: cilj, nižji od delujoče različice, je zavrnjen („downgrade refused“ v stolpcu Posodobitev). Za vrnitev predlagajte in odobrite ukrep **Posodobi agenta** proti tej različici.

Nastavitev ciljne različice zahteva sejo, odprto v vmesniku: ključ aplikacije je zavrnjen (403).

V Linuxu je `/usr` za agenta samo za branje: preverjeno izvedljivo datoteko pripravi pod `/var/lib/hypha`, ob naslednjem zagonu enote pa se podpis znova preveri in datoteka namesti.

V vsebniku se agent nikoli ne posodobi sam: spremenite različico slike.

## Protivirusni programi in samodejne posodobitve

Pred namestitvijo nove različice agent enkrat zažene preneseno izvedljivo datoteko (`version`, nato `check-config`). Nekateri protivirusni izdelki ta prvi zagon neznane izvedljive datoteke zadržijo (približno minuto pri Norton 360), ga zavrnejo („Access denied“) ali datoteko dajo v karanteno.

Agent čaka največ 3 minute. Po tem ali če je zagon zavrnjen, obdrži svojo izvedljivo datoteko in prijavi stanje **blokirano z antivirusom** (koda `blocked_by_security_software`), s polnim sporočilom. Stran Agenti ga prikaže na vrhu, s seznamom prizadetih agentov.

Rešitev, ena od obeh:

1. v protivirusnem programu dovolite mapo `C:\ProgramData\Hypha\update\` (v Linuxu `/var/lib/hypha/update/`: priklop `noexec`, SELinux ali fapolicyd);
2. ali enkrat zaženite novo izvedljivo datoteko kot skrbnik, da jo protivirusni program spozna.

Nato znova zaženite storitev **HyphaAgent**: nov poskus se začne ob naslednjem stiku, ne da bi čakali na uro. Sicer agent poskusi znova čez eno uro, največ trikrat.

## Lastna identiteta vsakega agenta

Ob prvem stiku vsak agent od strežnika prejme skrivnost, ki pripada samo njemu. Hrani jo v svoji mapi stanja (`/var/lib/hypha/agent_secret`, berljiva le za root; v Windows `C:\ProgramData\Hypha\agent_secret`, le SYSTEM in skrbniki) in jo predloži pri vsaki zahtevi. Strežnik hrani samo njen prstni odtis. Ko agent skrivnost enkrat predloži, strežnik zavrne vsako zahtevo z njegovim identifikatorjem brez te skrivnosti: drug stroj, ki ima ključ za zajem, se ne more več izdajati zanj ali prevzeti njegovih ukrepov. Agent ne zamenja več organizacije, ne da bi predložil svojo skrivnost.

Znova nameščen agent, ki je izgubil mapo stanja, je zavrnjen („agent identity refused“ v njegovi zadnji napaki). Izberite ga na strani Agenti, nato **Ponastavi identiteto** (skrbnik, odprta seja): ob naslednjem stiku prejme novo skrivnost.

Agenti 0.15 in starejši nimajo lastne skrivnosti in delujejo kot prej.

## Lastno gostovanje

Komplet za lastno gostovanje streže podpisane izvedljive datoteke in njihov podpis pod `/install/` na vašem strežniku: vaši agenti se posodabljajo iz vaših prostorov, ne da bi dosegli S33D.
