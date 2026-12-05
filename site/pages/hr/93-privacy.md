---
id: privacy
kind: page
path: /hr/privacy/
title: Politika privatnosti HYPHA
updated: 2026-12-04
description: "Kako S33D obrađuje osobne podatke u usluzi HYPHA: podaci o računu i naplati, podaci o nadzoru klijenata, razdoblja zadržavanja, izvršitelji obrade, hosting u Francuskoj, prava ispitanika."
lead: HYPHA hostira S33D na vlastitoj infrastrukturi, u Francuskoj. Ova stranica kaže koje podatke obrađujemo, zašto, koliko dugo, s kim i kako ostvarujete svoja prava. Verzija od 4. prosinca 2026. Ovaj je prijevod namijenjen lakšem razumijevanju. Vrijedi samo francuska verzija.
---

> Ovaj je prijevod informativne naravi. Pravno obvezujuća je samo francuska verzija.

## 1. Tko obrađuje vaše podatke

**S33D**, francusko društvo s ograničenom odgovornošću (SARL) s temeljnim kapitalom od 1000 €, upisano u trgovački registar u Douaiju pod brojem 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francuska. Kontakt za svako pitanje o vašim podacima: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D djeluje u dvije uloge:

| Podaci | Uloga tvrtke S33D |
|---|---|
| Računi, članovi, naplata, podrška, sigurnost i mjerenje web-mjesta i sučelja | **voditelj obrade** |
| Podaci o nadzoru koje šalju klijenti (metrike, dnevnici, tragovi, popis, događaji) | **izvršitelj obrade** za klijenta, koji je voditelj obrade |

Kod vlastitog hostinga (paket Libre) S33D ne prima nikakve podatke: sve ostaje na poslužitelju klijenta.

## 2. Podaci za koje je S33D voditelj obrade

| Podaci | Svrha | Pravna osnova | Zadržavanje |
|---|---|---|---|
| Račun: identifikator, adresa e-pošte, ime, datum zadnje prijave | stvoriti i osigurati pristup, povezati s prostorima | izvršavanje ugovora | dok račun postoji; brisanje na zahtjev, ili u roku od 25 sati nakon brisanja vašeg računa S33D |
| Prostori: članstvo, uloga, pozivnice | upravljati pravima unutar prostora | izvršavanje ugovora | dok prostor postoji; vaše članstvo prestaje s vašim računom |
| Sesija: kolačić `__Host-hypha_session`, IP adresa i preglednik sesije | održavati vašu prijavu | izvršavanje ugovora | 7 dana |
| Revizijski dnevnik: autor, radnja, objekt, datum, IP adresa, preglednik | sigurnost, dokaz o promjenama | legitimni interes | 13 mjeseci; brisanjem računa vaši zapisi gube vaše ime, IP adresu i preglednik |
| Naplata: naziv tvrtke, e-adresa za naplatu, država, PDV broj, pretplata, potrošnja, računi | naplaćivati plaćene pakete | izvršavanje ugovora, zakonska obveza | 10 godina za računovodstvene zapise |
| Razmjene s podrškom | odgovarati na zahtjeve | izvršavanje ugovora, legitimni interes | 3 godine nakon zadnje razmjene |
| Tehnički dnevnici poslužitelja: IP adresa, datum, tražena stranica, preglednik | sigurnost i ispravan rad usluge | legitimni interes, zakonska obveza | najviše 1 godina |
| Mjerenje sučelja: prikazi stranica, vremena učitavanja, JavaScript pogreške, bez parametara adrese | otkloniti sporost i pogreške u sučelju | legitimni interes | 30 dana |

Račun S33D služi za prijavu u više usluga S33D. Ako se odlučite za prijavu s Googleom, Microsoftom, Appleom, Facebookom ili GitHubom, S33D od tog pružatelja prima samo vaš identifikator, provjerenu adresu e-pošte i ime; vašoj lozinki nikad nema pristup.

S33D ne prodaje nikakve podatke i ne koristi ih u oglašivačke svrhe.

## 3. Podaci o nadzoru

Podaci koje klijent šalje Usluzi mogu sadržavati osobne podatke: korisnička imena ili IP adrese u dnevnicima, adrese e-pošte, nazive strojeva, atribute tragova, adrese stranica koje pregledavaju posjetitelji web-mjesta praćenog s RUM-om. Za te podatke:

- **klijent je voditelj obrade**: odabire što šalje, obavještava dotične osobe i odgovara na njihove zahtjeve;
- **S33D je izvršitelj obrade**: te podatke obrađuje samo za pružanje Usluge, prema konfiguraciji klijenta, u skladu s točkom 13. [uvjeta prodaje](/hr/terms/); paket Entreprise uključuje potpisani ugovor o obradi podataka;
- objašnjenja i analize nakon incidenta piše model umjetne inteligencije tvrtke S33D, na njezinim vlastitim poslužiteljima u Francuskoj. Podaci poslani modelu ne idu nijednom pružatelju umjetne inteligencije i ne koriste se za treniranje modela;
- klijent ima alate za ograničavanje onoga što šalje: maskiranje pri dolasku (pravilo `secrets` prema zadanim postavkama uključeno; kartice, IBAN-ovi, adrese e-pošte, telefonski brojevi, javne IP adrese, brojevi socijalnog osiguranja prema odabiru), filtri isključivanja, retci koje agent odbacuje prije svakog slanja.

### Razdoblja zadržavanja

Razdoblje pregleda ovisi o paketu; podaci se zatim brišu kad se izvrši redovito čišćenje baze, prikazano u zadnjem stupcu.

| Podaci | Découverte | Pro i Entreprise | Obrisano najkasnije |
|---|---|---|---|
| Dnevnici i tragovi | 3 dana | 15 dana; 30 ili 90 dana uz opciju produljenog zadržavanja | 16 dana nakon primitka; uz opciju 31 ili 91 dan |
| Metrike u punoj rezoluciji | 1 dan | 15 dana | 16 dana |
| Metrike od 5 minuta | 30 dana | 92 dana | 93 dana |
| Metrike od jednog sata | nije prikazano | 15 mjeseci | 16 mjeseci |
| Upiti prema bazama podataka (DBM) | 15 dana | 15 dana | 16 dana |
| RUM događaji nadziranih web-mjesta | 30 dana | 30 dana | 31 dan |
| Procesi, mrežne veze, spremnici | 3 dana | 3 dana | 4 dana |
| Rezultati provjera | 30 dana | 30 dana | 31 dan |
| Rezultati sintetičkih testova | 92 dana | 92 dana | 93 dana |
| Događaji i promjene stanja alarma | 13 mjeseci | 13 mjeseci | 14 mjeseci |
| Popis hardvera i softvera | zadnje izvješće svakog hosta | zadnje izvješće svakog hosta | kad se obriše host ili prostor |

Postavke prostora (monitori, nadzorne ploče, kanali, incidenti) čuvaju se dok prostor postoji. Na zahtjev vlasnika prostor i njegovi podaci brišu se bez čekanja tih rokova, uz poštovanje računovodstvenih zapisa.

Kada izbrišete svoj račun S33D, HYPHA u normalnim uvjetima u roku od 25 sati briše vaš račun i svaki prostor čiji ste bili jedini član, zajedno s njegovim podacima. Zajednički prostor ostaje ostalim članovima: ako ste bili njegov jedini vlasnik, vlasnik postaje administrator s najdužim stažem; API ključevi koje ste izradili brišu se, a vaša se adresa u incidentima i revizijskom dnevniku zamjenjuje neutralnom oznakom. Kanali obavijesti ostaju kako ih je prostor postavio. Dokumenti o naplati čuvaju se 10 godina, bez naziva tvrtke, e-adrese za račune i PDV broja.

## 4. Primatelji i izvršitelji obrade

Podaci su dostupni samo osoblju tvrtke S33D kojem trebaju za Uslugu i članovima prostora prema njihovoj ulozi. S33D koristi sljedeće izvršitelje obrade:

| Izvršitelj obrade | Uloga | Podaci | Lokacija |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | plaćanje i naplata plaćenih paketa | identitet za naplatu, e-adresa, država, PDV broj, sredstvo plaćanja (uneseno kod Stripea), iznosi | Irska; mogući prijenosi u Sjedinjene Države, obuhvaćeni standardnim ugovornim klauzulama Europske komisije |
| OVH SAS | hosting dvaju poštanskih relejnih poslužitelja tvrtke S33D | e-pošta s obavijestima i izvješćima (adresa primatelja, sadržaj alarma) | Francuska |

Nijedan drugi izvršitelj obrade ne prima podatke Usluge: nikakav alat za mjerenje publike, nikakva oglašivačka mreža, nikakav pružatelj umjetne inteligencije. SMS obavijesti, najavljene kao uskoro, dovest će do ažuriranja ovog popisa prije otvaranja.

Kanali obavijesti koje klijent konfigurira (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhookovi) primaju alarme prema uputama klijenta; to su vlastiti pružatelji klijenta. Jednako tako cloud konektori čitaju račune koje klijent odredi, sa svojih vlastitih agenata.

S33D može otkriti podatke tijelima koja ih traže u zakonskom okviru.

## 5. Hosting i prijenosi

Usluga i njezini podaci hostirani su na vlastitoj infrastrukturi tvrtke S33D, u Francuskoj. Jedini mogući prijenosi izvan Europske unije su prijenosi tvrtke Stripe, opisani gore, i oni koje klijent pokreće odabirom kanala obavijesti smještenog izvan Unije.

## 6. Sigurnost

S33D šifrira razmjene (HTTPS), čuva samo otisak API ključeva, svaku promjenu bilježi u revizijskom dnevniku, odvaja podatke po prostorima i primjenjuje mjere opisane na stranici [Sigurnost](/hr/docs/security/). Nijedna mjera ne uklanja svaki rizik: S33D obavještava klijenta o svakoj povredi osobnih podataka koja ga se tiče bez nepotrebnog odgađanja.

## 7. Kolačići i pohrana preglednika

| Naziv | Vrsta | Svrha | Trajanje |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` na poslužitelju s vlastitim hostingom bez HTTPS-a) | kolačić, nužan | prijava u sučelje | 7 dana |
| `__Host-hypha_oidc` (`hypha_oidc` bez HTTPS-a) | kolačić, nužan | zaštita prijave računom S33D | 10 minuta |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokalna pohrana | odabrani jezik, tema, izbornik i osvježavanje | dok ih ne obrišete |
| `hypha_rum_sid` | pohrana sesije | mjerenje performansi sučelja | 30 minuta neaktivnosti i zatvaranje kartice |

Nema oglašivačkih kolačića ni kolačića društvenih mreža. Stranica za plaćanje Stripea postavlja vlastite kolačiće, koje uređuje politika Stripea.

RUM skripta koju klijent postavlja na svoja web-mjesta ne postavlja nijedan kolačić; identifikator sesije čuva u kartici posjetitelja (`sessionStorage`) i prema zadanim postavkama uklanja parametre adrese. Klijent o tom mjerenju obavještava svoje posjetitelje.

## 8. Vaša prava

Imate pravo na pristup, ispravak, brisanje, ograničenje, prenosivost i prigovor te pravo davati upute o sudbini svojih podataka nakon svoje smrti. Pišite na [contact@s33d.fr](mailto:contact@s33d.fr); odgovaramo u roku od mjesec dana. Ako postoji sumnja u vaš identitet, može se zatražiti dokaz o identitetu.

Za podatke o nadzoru najprije se obratite klijentu koji koristi HYPHA: on je voditelj obrade. S33D svaki zahtjev koji primi prosljeđuje klijentu.

Pritužbu možete podnijeti CNIL-u, francuskom tijelu za zaštitu podataka (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), ili tijelu svoje države.

## 9. Promjene

Ova se politika može mijenjati, osobito uz nove funkcije. Datum verzije nalazi se na vrhu stranice; važne promjene najavljuju se e-poštom vlasnicima prostora.
