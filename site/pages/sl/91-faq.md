---
id: faq
kind: page
path: /sl/faq/
title: Pogosta vprašanja o HYPHA
updated: 2026-11-19
description: "Odgovori na pogosta vprašanja o HYPHA: cena, paketi, gostovanje podatkov, agent, varnost, umetna inteligenca, lastno gostovanje, odpoved."
lead: Kratki odgovori na vprašanja, ki nam jih najpogosteje zastavljajo. Podrobnosti so v dokumentaciji.
---
## Izdelek

### Kaj je HYPHA?

HYPHA je platforma za nadzor družbe S33D: metrike strežnikov, dnevniki, sledi, omrežje, oblaki, alarmi in strani stanja, na enem mestu. Pove vam verjetni vzrok izpada z dokazi, v vašem jeziku, nato predlaga popravilo, ki ga odobrite z enim klikom.

### Kaj lahko nadzira?

Strežnike Linux in Windows, vsebnike Docker, gruče Kubernetes, baze podatkov (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server …), spletne in poštne strežnike, stikala, NAS, tiskalnike in UPS prek SNMP, račune AWS, Azure, Google Cloud, OVHcloud in Scaleway, hipervizorje vSphere, Proxmox, Hyper-V in KVM, spletna mesta in API-je prek sintetičnih testov ter vaše aplikacije prek OpenTelemetry.

### Ali HYPHA nadomesti naša sedanja orodja?

HYPHA pokriva nadzor infrastrukture, dnevnike, sledi, sintetične teste, alarme, incidente in strani stanja. Imena njenih metrik sledijo dogovorom Datadog, sprejema pa OpenTelemetry in StatsD: vaše nadzorne plošče in instrumentirane aplikacije hitro najdejo pot.

### V katerih jezikih?

Vmesnik, dokumentacija in razlage izpadov obstajajo v 22 jezikih.

## Cene in paketi

### Ali je HYPHA brezplačna?

Da, na dva načina: paket **Libre** (programska oprema na vašem strežniku, brez omejitev) in paket **Découverte** (gostuje pri S33D, 5 gostiteljev, brez kreditne kartice). Paket **Pro** stane 2 € brez DDV na gostitelja na mesec ali 1,50 € v letnem paketu. Glejte [cenik](/sl/pricing/).

### Kako se štejejo gostitelji?

Po dejanski uporabi, po urah, v mesecu, ne po konici. Strežnik, ki teče deset dni od tridesetih, šteje kot tretjina gostitelj-meseca. Naprava SNMP ali oblačni vir, ki ga bere konektor, v paketu Pro stane 0,50 € brez DDV na mesec.

### Kaj se zgodi, ko dosežem omejitev paketa Découverte?

Kar presega, je zavrnjeno in vmesnik vam to sporoči: šesti gostitelj se ne shrani, dnevniki nad 500 MB so zavrnjeni do polnoči UTC, razlage se vrnejo 1. v mesecu. Nič se nikoli ne zaračuna, ne da bi prešli na plačljiv paket.

### Ali obstaja zaveza?

Ne v mesečnem paketu: ustavite, kadar želite, naročnina teče do konca tekočega meseca. Letni paket zaveže število gostiteljev za eno leto, plačano vnaprej, v zameno za 25-odstotni popust.

### Ali so cene z DDV ali brez?

Brez. Doda se francoski DDV po stopnji 20 %; za podjetje v drugi državi Evropske unije z veljavno DDV številko velja obrnjena davčna obveznost.

### Ali obstajajo popusti?

Da: −50 % na Pro za neprofitne organizacije, izobraževanje in raziskave, z dokazilom. Lokalne skupnosti plačujejo ceno Pro in lahko plačajo s francoskim javnim upravnim nalogom (mandat administratif).

### Kako plačam?

S kartico, na varni strani Stripe. S33D nikoli ne vidi vaših bančnih podatkov. Paket Entreprise sprejema naročilnice in francoske javne upravne naloge (mandat administratif).

## Podatki in varnost

### Kje so gostovani moji podatki?

Na lastni infrastrukturi družbe S33D, v Franciji. Razlage umetne inteligence se pišejo na strežnikih družbe S33D: nič ne gre ponudniku umetne inteligence. Pri lastnem gostovanju nič ne zapusti vašega strežnika.

### Kako dolgo se hranijo moji podatki?

Odvisno od paketa: pri paketu Découverte dnevniki in sledi 3 dni, metrike 30 dni; pri paketu Pro dnevniki in sledi 15 dni (30 ali 90 dni kot možnost), metrike do 15 mesecev v ločljivosti ene ure. Glejte [politiko zasebnosti](/sl/privacy/).

### Ali je agent varen?

Ne odpira nobenih vrat: podatke pošilja prek HTTPS in sam sprašuje strežnik. Njegove posodobitve so podpisane in preverjene. Konektorji uporabljajo račune samo za branje. Popravila so privzeto izklopljena in, ko so vklopljena, prepuščajo samo poimenovana dejanja, ki jih dovolite. Glejte [Varnost](/sl/docs/security/).

### Ali lahko preprečimo pošiljanje občutljivih podatkov?

Da. Pravilo maskiranja `secrets` privzeto odstrani žetone, gesla in ključe iz dnevnikov, preden se zapišejo. Druga pravila (kartice, IBAN, e-poštni naslovi, telefonske številke, naslovi IP, številke socialnega zavarovanja) se vklopijo z enim klikom. Izločitveni filtri zavržejo cele vrstice, agentu pa je mogoče naročiti, naj nekaterih vrstic nikoli ne pošlje.

### Ali moramo našim oblakom dati skrbniški dostop?

Ne. Vsak konektor zahteva najmanjše dovoljenje za branje: vloga Reader pri Azure, `compute.viewer` pri Googlu, nekaj dejanj `Describe` pri AWS, zahteve `GET` pri OVHcloud.

## Umetna inteligenca in popravilo

### Kako deluje razlaga izpada?

Na alarmu, gostitelju, vrstici dnevnika ali sledi HYPHA zbere dnevnike, metrike, preverjanja, dogodke in procese, nato model družbe S33D opiše, kaj se dogaja, verjetni vzrok z dokazi, popravek in kako to preprečiti. Računajte na 10 do 90 sekund.

### Ali umetna inteligenca sama ukrepa na mojih strežnikih?

Ne. Predlaga poimenovano dejanje (na primer ponovni zagon storitve). Človek ga odobri z enim klikom, agent pa ga izvede samo, če nastavitev gostitelja to dovoljuje.

## Namestitev

### Kako namestim agenta?

Z enim ukazom v Linuxu ali Windowsu, naveden je v **Nastavitve › Namestite agenta**. Na voljo so tudi paketi `.deb` in `.rpm` ter slika Docker. Glejte [Začetek](/sl/docs/getting-started/).

### Ali agent upočasni moje strežnike?

Cilja na manj kot odstotek jedra in manj kot 60 MB pomnilnika, teče z nizko prioriteto, systemd pa ga omeji v primeru uhajanja.

### Ali lahko HYPHA gostimo sami?

Da, z Docker Compose: to je paket Libre, brezplačen in brez omejitev. Glejte [Lastno gostovanje](/sl/docs/self-hosting/).

## Račun

### Kako prenehati?

Vrnite se na Découverte iz **Nastavitve › Paket in obračun**: naročnina se konča ob koncu obdobja. Za izbris računa in podatkov pišite na [contact@s33d.fr](mailto:contact@s33d.fr).

### Na koga se obrnem?

Na S33D, na [contact@s33d.fr](mailto:contact@s33d.fr).
