---
id: billing
path: /hr/docs/plans-and-billing/
title: Paketi, ograničenja i naplata
nav: Paketi i naplata
section: Administracija
order: 51
updated: 2026-11-19
description: Odaberite i promijenite paket HYPHA, razumite ograničenja paketa Découverte, naplatu prema potrošnji u paketu Pro, godišnju obvezu, PDV, račune i povratak na Découverte.
lead: Stranica Postavke › Paket i naplata prikazuje vaš paket, vaša ograničenja, vašu potrošnju i procjenu za razdoblje. Cijene su na stranici Cjenik.
---
{{video:7-formule-et-consommation}}

## Paketi ukratko

| Paket | Za | Cijena bez PDV-a |
|---|---|---|
| Libre | vlastiti hosting, bez ograničenja | 0 € |
| Découverte | hostirana usluga, za isprobavanje ili malu flotu | 0 €, bez kreditne kartice |
| Pro | hostirana usluga, prema potrošnji | 2 € po hostu mjesečno, 1,50 € u godišnjem paketu |
| Entreprise | Pro s jamčenom podrškom i ugovorom o GDPR-u | Pro + 250 € mjesečno |

Svaki je paket detaljno opisan na stranici [Cjenik](/hr/pricing/), a ugovorna pravila u [uvjetima prodaje](/hr/terms/).

## Stranica Paket i naplata

**Postavke › Paket i naplata** prikazuje:

- vaš paket, stanje pretplate, tekuće razdoblje, primijenjeni PDV, odabrano zadržavanje;
- **Ograničenja i potrošnja**: hostovi i uređaji aktivni u zadnjem satu, danas primljeni dnevnici i tragovi, testovi izvedeni iz S33D-a, stranice statusa, objašnjenja ovog mjeseca;
- **odbijene hostove** zbog ograničenja u zadnja 24 sata;
- **procjenu za tekuće razdoblje**, izračunatu kao račun, a kod paketa Découverte koliko bi ovaj mjesec koštao Pro s vašom potrošnjom.

Paket odabire i naplatom upravlja samo **vlasnik** prostora.

## Kad se dosegne ograničenje paketa Découverte

HYPHA nikad ne naplaćuje tiho: dosegnuto ograničenje odbija ono što ga premašuje, to prijavljuje i ne naplaćuje ništa.

| Ograničenje | Što se događa |
|---|---|
| 5 aktivnih hostova | već prisutni hostovi zadržavaju svoje mjesto; još jedan host se odbija i njegovi se podaci ne pohranjuju. Host koji šuti sat vremena oslobađa svoje mjesto. |
| 10 uređaja ili cloud resursa | isto pravilo |
| 500 MB dnevnika i tragova dnevno | slanja se odbijaju do ponoći UTC; odbijeni se retci broje |
| 10 testova izvedenih iz S33D-a, najviše svakih 5 minuta | stvaranje još jednog testa se odbija; test koji izvode vaši agenti nije ograničen |
| 30 objašnjenja umjetne inteligencije mjesečno | ponovno dostupno 1. u mjesecu |
| 1 stranica statusa | stvaranje još jedne stranice se odbija |

Traka u sučelju i poruka vraćena agentu navode koje je ograničenje doseglo. Agent zatim odbijeno slanje odbacuje bez pohrane, kako ne bi napunio svoj međuspremnik.

Zadržavanje u paketu Découverte: dnevnici i tragovi vidljivi su 3 dana, metrike 1 dan u punoj rezoluciji i 30 dana u rezoluciji od 5 minuta.

## Gornje granice za zaštitu usluge

Povrh ograničenja paketa, prostor u paketu Découverte ima dnevne gornje granice (UTC dan) koje štite zajedničku uslugu: postavljene su najmanje deset puta iznad najvećeg izmjerenog prostora i uobičajena im se uporaba ne približava. Paketi Pro i Entreprise, plaćeni po hostu, nemaju ih, kao ni interni paket tvrtke S33D i vlastiti hosting.

| Signal | Granica dnevno |
|---|---|
| Točke metrika | 450 milijuna |
| Rezultati provjera | 30 milijuna |
| Događaji | 1 milijun |
| Reci procesa | 30 milijuna |
| Reci mrežnih veza | 50 milijuna |
| Reci spremnika | 20 milijuna |
| Softverski paketi u popisu | 5 milijuna |
| Upiti prema bazama podataka (DBM) | 2 milijuna |
| RUM događaji | 20 milijuna po prostoru, 5 milijuna po aplikaciji |
| Aktivne serije metrika (viđene u 24 h) | 200.000 |

Dosegnuta granica odbija slanja tog signala do ponoći UTC (odgovor 402, koji agent odbacuje), broji ih, u prostor upisuje događaj i prikazuje traku u **Postavke › Paket i naplata**. Kod granice serija odbijaju se samo nove serije: poznate serije nastavljaju. Neovisno o paketu, svaki je ključ za unos ograničen i na 6.000 zahtjeva u minuti po procesu usluge (odgovor 429, koji agent kasnije ponovno šalje). Pišite na [contact@s33d.fr](mailto:contact@s33d.fr) ako vam granica smeta u uobičajenoj uporabi.

## Prelazak na Pro

1. **Postavke › Paket i naplata › Odaberi Pro**.
2. Odaberite mjesečnu naplatu (bez obveze) ili godišnju naplatu (broj obvezanih hostova, plaćeno unaprijed).
3. Unesite e-adresu za naplatu, državu, a za tvrtku naziv tvrtke i PDV broj EU.
4. Plaćanje se odvija na sigurnoj stranici Stripea. Paket se uključuje čim Stripe potvrdi plaćanje.

## Kako se naplaćuje Pro

- **Hostovi prema stvarnoj uporabi**, brojeni po satu, a ne po vrhuncu: host prisutan pola mjeseca računa se kao pola host-mjeseca.
- **Mrežni uređaji i cloud resursi**: 0,50 € bez PDV-a svaki mjesečno, također brojeni po satu.
- **Dnevnici i tragovi**: 10 GB dnevnika i 5 GB tragova uključeno po hostu mjesečno, zbrojeno na razini prostora; iznad toga 0,10 € bez PDV-a po primljenom GB-u.
- **Produljeno zadržavanje** (opcija): 30 dana (+0,05 € bez PDV-a po primljenom GB-u) ili 90 dana (+0,15 € bez PDV-a po primljenom GB-u), za dnevnike i tragove primljene od dana odabira.
- **Testovi izvedeni iz S33D-a**: 50 testova uključeno; iznad toga 1 € bez PDV-a na 10.000 izvođenja.
- Mjesečno razdoblje traje od 1. do zadnjeg dana u mjesecu. Potrošnja se svaki sat šalje Stripeu; mjesečni račun preuzima ukupni iznos.
- **Godišnje**: obvezani hostovi plaćaju se unaprijed (18 € bez PDV-a po hostu godišnje); sati iznad obveze slijede mjesečnu cijenu.

## PDV i računi

- Cijene su bez PDV-a. Francuski PDV po stopi od 20 %.
- Tvrtka u drugoj državi Europske unije s valjanim PDV brojem (provjerava ga Stripe putem VIES-a): prijenos porezne obveze, naveden na dnu računa.
- Računi i način plaćanja: gumb **Plaćanje i računi**, koji otvara Stripeov portal.
- HYPHA nikad ne vidi vaše bankovne podatke.

## Popusti

- Neprofitne organizacije, obrazovanje, istraživanje: −50 % na hostove Pro, na zahtjev tvrtki S33D uz dokaz; S33D primjenjuje popust na vaš prostor.
- Lokalne zajednice: cijena Pro, moguće je plaćanje francuskim javnim upravnim nalogom (mandat administratif).

## Promjena ili prekid

- **Prelazak na Entreprise**: mjesečna naknada od 250 € bez PDV-a dodaje se, razmjerno za tekući mjesec. **Povratak na Pro** uklanja je uz razmjernu odobrenu naknadu.
- **Povratak na Découverte**: pretplata završava na kraju tekućeg razdoblja (ili godišnje obveze). Potrošnja razdoblja i dalje se naplaćuje, a zatim vrijede ograničenja paketa Découverte.
