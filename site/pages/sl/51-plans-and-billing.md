---
id: billing
path: /sl/docs/plans-and-billing/
title: Paketi, omejitve in obračun
nav: Paketi in obračun
section: Upravljanje
order: 51
updated: 2026-11-19
description: Izberite in zamenjajte paket HYPHA, razumite omejitve paketa Découverte, obračun po porabi v paketu Pro, letno zavezo, DDV, račune in vrnitev na Découverte.
lead: Stran Nastavitve › Paket in obračun prikazuje vaš paket, vaše omejitve, vašo porabo in oceno za obdobje. Cene so na strani Cenik.
---
{{video:7-formule-et-consommation}}

## Paketi na hitro

| Paket | Za | Cena brez DDV |
|---|---|---|
| Libre | lastno gostovanje, brez omejitve | 0 € |
| Découverte | gostovana storitev, za preizkus ali majhno floto | 0 €, brez kreditne kartice |
| Pro | gostovana storitev, po porabi | 2 € na gostitelja na mesec, 1,50 € v letnem paketu |
| Entreprise | Pro z zajamčeno podporo in pogodbo GDPR | Pro + 250 € na mesec |

Vsak paket je podrobno opisan na strani [Cenik](/sl/pricing/), pogodbena pravila pa v [prodajnih pogojih](/sl/terms/).

## Stran Paket in obračun

**Nastavitve › Paket in obračun** prikazuje:

- vaš paket, stanje naročnine, tekoče obdobje, uporabljeni DDV, izbrano hrambo;
- **Omejitve in poraba**: gostitelji in naprave, aktivni v zadnji uri, danes prejeti dnevniki in sledi, testi, izvedeni iz S33D, strani stanja, razlage tega meseca;
- **zavrnjene gostitelje** zaradi omejitve v zadnjih 24 urah;
- **oceno za tekoče obdobje**, izračunano kot račun, in pri paketu Découverte, koliko bi ta mesec stal Pro z vašo porabo.

Paket izbira in obračun upravlja samo **lastnik** prostora.

## Ko je dosežena omejitev paketa Découverte

HYPHA nikoli ne zaračuna tiho: dosežena omejitev zavrne, kar jo presega, to sporoči in ne zaračuna ničesar.

| Omejitev | Kaj se zgodi |
|---|---|
| 5 aktivnih gostiteljev | že prisotni gostitelji obdržijo svoje mesto; še en gostitelj je zavrnjen in njegovi podatki se ne shranijo. Gostitelj, ki je uro tiho, sprosti svoje mesto. |
| 10 naprav ali oblačnih virov | enako pravilo |
| 500 MB dnevnikov in sledi na dan | pošiljanje je zavrnjeno do polnoči UTC; zavrnjene vrstice se štejejo |
| 10 testov, izvedenih iz S33D, največ vsakih 5 minut | ustvaritev še enega testa je zavrnjena; test, ki ga izvajajo vaši agenti, ni omejen |
| 30 razlag umetne inteligence na mesec | spet na voljo 1. v mesecu |
| 1 stran stanja | ustvaritev še ene strani je zavrnjena |

Pasica v vmesniku in sporočilo, vrnjeno agentu, povesta, katera omejitev je dosežena. Agent nato zavrnjeno pošiljanje opusti, ne da bi ga shranil, da ne napolni svojega medpomnilnika.

Hramba v paketu Découverte: dnevniki in sledi so vidni 3 dni, metrike 1 dan v polni ločljivosti in 30 dni v ločljivosti 5 minut.

## Zgornje meje za zaščito storitve

Poleg omejitev paketa ima prostor v paketu Découverte dnevne zgornje meje (dan UTC), ki ščitijo skupno storitev: določene so vsaj desetkrat nad največjim izmerjenim prostorom in običajna uporaba se jim ne približa. Paketa Pro in Entreprise, plačana po gostitelju, jih nimata, prav tako ne notranji paket družbe S33D in lastno gostovanje.

| Signal | Meja na dan |
|---|---|
| Točke metrik | 450 milijonov |
| Rezultati preverjanj | 30 milijonov |
| Dogodki | 1 milijon |
| Vrstice procesov | 30 milijonov |
| Vrstice omrežnih povezav | 50 milijonov |
| Vrstice vsebnikov | 20 milijonov |
| Programski paketi v popisu | 5 milijonov |
| Poizvedbe po bazah podatkov (DBM) | 2 milijona |
| Dogodki RUM | 20 milijonov na prostor, 5 milijonov na aplikacijo |
| Aktivne serije metrik (videne v 24 h) | 200.000 |

Dosežena meja zavrne pošiljanje tega signala do polnoči UTC (odgovor 402, ki ga agent opusti), ga šteje, v prostor zapiše dogodek in prikaže pasico v **Nastavitve › Paket in obračun**. Pri meji serij so zavrnjene samo nove serije: znane serije tečejo naprej. Ne glede na paket je vsak ključ za zajem omejen tudi na 6.000 zahtev na minuto in na proces storitve (odgovor 429, ki ga agent kasneje pošlje znova). Pišite na [contact@s33d.fr](mailto:contact@s33d.fr), če vam meja ovira običajno uporabo.

## Prehod na Pro

1. **Nastavitve › Paket in obračun › Izberi Pro**.
2. Izberite mesečni obračun (brez zaveze) ali letni obračun (število zavezanih gostiteljev, plačano vnaprej).
3. Vnesite e-poštni naslov za obračun, državo in za podjetje ime podjetja ter DDV številko EU.
4. Plačilo poteka na varni strani Stripe. Paket se vklopi takoj, ko Stripe potrdi plačilo.

## Kako se obračuna Pro

- **Gostitelji po dejanski uporabi**, šteti po urah, ne po konici: gostitelj, prisoten pol meseca, šteje kot pol gostitelj-meseca.
- **Omrežne naprave in oblačni viri**: 0,50 € brez DDV vsak na mesec, prav tako šteti po urah.
- **Dnevniki in sledi**: 10 GB dnevnikov in 5 GB sledi vključenih na gostitelja na mesec, združeno v prostoru; nad tem 0,10 € brez DDV na prejeti GB.
- **Podaljšana hramba** (možnost): 30 dni (+0,05 € brez DDV na prejeti GB) ali 90 dni (+0,15 € brez DDV na prejeti GB), za dnevnike in sledi, prejete od dneva izbire.
- **Testi, izvedeni iz S33D**: 50 testov vključenih; nad tem 1 € brez DDV na 10.000 izvedb.
- Mesečno obdobje teče od 1. do zadnjega dne v mesecu. Poraba se vsako uro pošlje Stripu; mesečni račun povzame skupni znesek.
- **Letno**: zavezani gostitelji se plačajo vnaprej (18 € brez DDV na gostitelja na leto); ure nad zavezo sledijo mesečni ceni.

## DDV in računi

- Cene so brez DDV. Francoski DDV po stopnji 20 %.
- Podjetje v drugi državi Evropske unije z veljavno DDV številko (jo preveri Stripe z VIES): obrnjena davčna obveznost, navedena na dnu računa.
- Računi in način plačila: gumb **Plačilo in računi**, ki odpre portal Stripe.
- HYPHA nikoli ne vidi vaših bančnih podatkov.

## Popusti

- Neprofitne organizacije, izobraževanje, raziskave: −50 % na gostitelje Pro, na zahtevo pri S33D z dokazilom; S33D popust uporabi za vaš prostor.
- Lokalne skupnosti: cena Pro, mogoče je plačilo s francoskim javnim upravnim nalogom (mandat administratif).

## Sprememba ali ustavitev

- **Prehod na Entreprise**: mesečnina 250 € brez DDV se doda, sorazmerno za tekoči mesec. **Nazaj na Pro** jo odstrani s sorazmernim dobropisom.
- **Nazaj na Découverte**: naročnina se konča ob koncu tekočega obdobja (ali letne zaveze). Poraba obdobja se še vedno zaračuna, nato veljajo omejitve paketa Découverte.
