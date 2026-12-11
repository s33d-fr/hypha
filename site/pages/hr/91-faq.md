---
id: faq
kind: page
path: /hr/faq/
title: Često postavljana pitanja o HYPHA
updated: 2026-11-19
description: "Odgovori na česta pitanja o HYPHA: cijena, paketi, hosting podataka, agent, sigurnost, umjetna inteligencija, vlastiti hosting, otkazivanje."
lead: Kratki odgovori na pitanja koja nam se najčešće postavljaju. Pojedinosti su u dokumentaciji.
---
## Proizvod

### Što je HYPHA?

HYPHA je platforma za nadzor tvrtke S33D: metrike poslužitelja, dnevnici, tragovi, mreža, oblaci, alarmi i stranice statusa, na jednom mjestu. Kaže vam vjerojatni uzrok ispada s dokazima, na vašem jeziku, a zatim predlaže popravak koji odobravate jednim klikom.

### Što može nadzirati?

Linux i Windows poslužitelje, Docker spremnike, Kubernetes klastere, baze podataka (PostgreSQL, MySQL, MariaDB, Redis, MongoDB, SQL Server …), web i mail poslužitelje, switcheve, NAS, pisače i UPS preko SNMP-a, račune AWS, Azure, Google Cloud, OVHcloud i Scaleway, hipervizore vSphere, Proxmox, Hyper-V i KVM, web-mjesta i API-je preko sintetičkih testova te vaše aplikacije preko OpenTelemetryja.

### Zamjenjuje li HYPHA naše postojeće alate?

HYPHA pokriva nadzor infrastrukture, dnevnike, tragove, sintetičke testove, alarme, incidente i stranice statusa. Nazivi njezinih metrika slijede konvencije Datadoga, a prima OpenTelemetry i StatsD: vaše nadzorne ploče i instrumentirane aplikacije brzo nalaze put.

### Na kojim jezicima?

Sučelje, dokumentacija i objašnjenja ispada postoje na 22 jezika.

## Cijene i paketi

### Je li HYPHA besplatna?

Da, na dva načina: paket **Libre** (softver na vašem poslužitelju, bez ograničenja) i paket **Découverte** (hostiran kod S33D-a, 5 hostova, bez kreditne kartice). Paket **Pro** košta 2 € bez PDV-a po hostu mjesečno ili 1,50 € u godišnjem paketu. Vidi [cjenik](/hr/pricing/).

### Kako se broje hostovi?

Prema stvarnoj uporabi, po satu, tijekom mjeseca, a ne po vrhuncu. Poslužitelj koji radi deset dana od trideset računa se kao trećina host-mjeseca. SNMP uređaj ili cloud resurs koji čita konektor u paketu Pro košta 0,50 € bez PDV-a mjesečno.

### Što se događa kad dosegnem ograničenje paketa Découverte?

Ono što ga premašuje odbija se, a sučelje vam to javlja: šesti host se ne pohranjuje, dnevnici iznad 500 MB odbijaju se do ponoći UTC, objašnjenja se vraćaju 1. u mjesecu. Ništa se nikad ne naplaćuje bez prelaska na plaćeni paket.

### Postoji li obveza?

Ne u mjesečnom paketu: prekinete kad želite, pretplata traje do kraja tekućeg mjeseca. Godišnji paket obvezuje broj hostova na godinu dana, plaćen unaprijed, u zamjenu za popust od 25 %.

### Jesu li cijene s PDV-om ili bez?

Bez. Dodaje se francuski PDV po stopi od 20 %; za tvrtku u drugoj državi Europske unije s valjanim PDV brojem vrijedi prijenos porezne obveze.

### Postoje li popusti?

Da: −50 % na Pro za neprofitne organizacije, obrazovanje i istraživanje, uz dokaz. Lokalne zajednice plaćaju cijenu Pro i mogu platiti francuskim javnim upravnim nalogom (mandat administratif).

### Kako plaćam?

Karticom, na sigurnoj stranici Stripea. S33D nikad ne vidi vaše bankovne podatke. Paket Entreprise prihvaća narudžbenice i francuske javne upravne naloge (mandat administratif).

## Podaci i sigurnost

### Gdje su hostirani moji podaci?

Na vlastitoj infrastrukturi tvrtke S33D, u Francuskoj. Objašnjenja umjetne inteligencije pišu se na poslužiteljima tvrtke S33D: ništa ne ide pružatelju umjetne inteligencije. Kod vlastitog hostinga ništa ne napušta vaš poslužitelj.

### Koliko se dugo čuvaju moji podaci?

Ovisi o paketu: u paketu Découverte dnevnici i tragovi 3 dana, metrike 30 dana; u paketu Pro dnevnici i tragovi 15 dana (30 ili 90 dana kao opcija), metrike do 15 mjeseci u rezoluciji od jednog sata. Vidi [politiku privatnosti](/hr/privacy/).

### Je li agent siguran?

Ne otvara nijedan port: svoje podatke šalje preko HTTPS-a i sam pita poslužitelj. Njegova su ažuriranja potpisana i provjerena. Konektori koriste račune samo za čitanje. Popravci su prema zadanim postavkama isključeni i, kad su uključeni, propuštaju samo imenovane radnje koje vi dopustite. Vidi [Sigurnost](/hr/docs/security/).

### Možemo li izbjeći slanje osjetljivih podataka?

Da. Pravilo maskiranja `secrets` prema zadanim postavkama uklanja tokene, lozinke i ključeve iz dnevnika prije nego što se zapišu. Druga pravila (kartice, IBAN-ovi, adrese e-pošte, telefonski brojevi, IP adrese, brojevi socijalnog osiguranja) uključuju se jednim klikom. Filtri isključivanja odbacuju cijele retke, a agentu se može naložiti da neke retke nikad ne šalje.

### Moramo li našim oblacima dati administratorski pristup?

Ne. Svaki konektor traži najmanje dopuštenje za čitanje: ulogu Reader kod Azurea, `compute.viewer` kod Googlea, nekoliko radnji `Describe` kod AWS-a, zahtjeve `GET` kod OVHclouda.

## Umjetna inteligencija i popravak

### Kako radi objašnjenje ispada?

Na alarmu, hostu, retku dnevnika ili tragu HYPHA prikuplja dnevnike, metrike, provjere, događaje i procese, a zatim model tvrtke S33D opisuje što se događa, vjerojatni uzrok s dokazima, popravak i kako to spriječiti. Računajte na 10 do 90 sekundi.

### Djeluje li umjetna inteligencija sama na mojim poslužiteljima?

Ne. Predlaže imenovanu radnju (na primjer, ponovno pokretanje servisa). Čovjek je odobrava jednim klikom, a agent je izvršava samo ako to konfiguracija hosta dopušta.

## Instalacija

### Kako instaliram agenta?

Jednom naredbom na Linuxu ili Windowsu, navedenom u **Postavke › Instalirajte agenta**. Dostupni su i paketi `.deb` i `.rpm` te Docker slika. Vidi [Početak rada](/hr/docs/getting-started/).

### Usporava li agent moje poslužitelje?

Cilja na manje od jednog posto jezgre i manje od 60 MB memorije, radi s niskim prioritetom, a systemd ga ograničava u slučaju otimanja.

### Možemo li sami hostirati HYPHA?

Da, s Docker Composeom: to je paket Libre, besplatan i bez ograničenja. Vidi [Vlastiti hosting](/hr/docs/self-hosting/).

## Račun

### Kako prestati?

Vratite se na Découverte iz **Postavke › Paket i naplata**: pretplata završava na kraju razdoblja. Za brisanje računa i podataka pišite na [contact@s33d.fr](mailto:contact@s33d.fr).

### Kome se obratiti?

S33D-u, na [contact@s33d.fr](mailto:contact@s33d.fr).
