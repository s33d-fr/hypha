---
id: privacy
kind: page
path: /sl/privacy/
title: Politika zasebnosti HYPHA
updated: 2026-12-19
description: "Kako S33D obdeluje osebne podatke v storitvi HYPHA: podatki o računu in obračunu, podatki o nadzoru strank, obdobja hrambe, obdelovalci, gostovanje v Franciji, pravice posameznikov, na katere se podatki nanašajo."
lead: HYPHA gosti S33D na lastni infrastrukturi, v Franciji. Ta stran pove, katere podatke obdelujemo, zakaj, kako dolgo, s kom in kako uveljavljate svoje pravice. Različica z dne 17. decembra 2026. Ta prevod je namenjen lažjemu razumevanju. Velja samo francoska različica.
---

> Ta prevod je zgolj informativen. Pravno zavezujoča je samo francoska različica.

## 1. Kdo obdeluje vaše podatke

**S33D**, francoska družba z omejeno odgovornostjo (SARL) z osnovnim kapitalom 1000 €, vpisana v trgovinski register v Douaiju pod številko 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francija. Stik za vsako vprašanje o vaših podatkih: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D deluje v dveh vlogah:

| Podatki | Vloga družbe S33D |
|---|---|
| Računi, člani, obračun, podpora, varnost in merjenje spletnega mesta in vmesnika | **upravljavec** |
| Podatki o nadzoru, ki jih pošiljajo stranke (metrike, dnevniki, sledi, popis, dogodki) | **obdelovalec** za stranko, ki je upravljavec |

Pri lastnem gostovanju (paket Libre) S33D ne prejme nobenih podatkov: vse ostane na strežniku stranke.

## 2. Podatki, za katere je S33D upravljavec

| Podatki | Namen | Pravna podlaga | Hramba |
|---|---|---|---|
| Račun: identifikator, e-poštni naslov, ime, datum zadnje prijave | ustvariti in zavarovati dostop, povezati s prostori | izvajanje pogodbe | dokler račun obstaja; izbris na zahtevo, ali v 25 urah po izbrisu vašega računa S33D |
| Prostori: članstvo, vloga, vabila | upravljati pravice znotraj prostora | izvajanje pogodbe | dokler prostor obstaja; vaše članstvo preneha z vašim računom |
| Seja: piškotek `__Host-hypha_session`, naslov IP in brskalnik seje | ohranjati vašo prijavo | izvajanje pogodbe | 7 dni |
| Seja aplikacij za iOS in Android: žeton za prijavo, shranjen v obesku za ključe (iOS) ali šifrirani shrambi (Android) naprave, naslov IP in različica aplikacije | ohranjanje prijave v aplikaciji | izvajanje pogodbe | 90 dni, podaljšano, dokler se aplikacija uporablja; izbrisano ob odjavi |
| Obvestila v napravi: žeton naprave (aplikacija) ali naslov naročnine (brskalnik), ključi za šifriranje obvestil, jezik | pošiljanje opozoril, ki ste jih izbrali | izvajanje pogodbe | dokler so obvestila vklopljena; izbrisani, takoj ko Apple, Google ali izdajatelj brskalnika sporoči, da naprave ni več |
| Dnevnik revizije: avtor, dejanje, predmet, datum, naslov IP, brskalnik | varnost, dokaz o spremembah | zakoniti interes | 13 mesecev; ob izbrisu računa vaši zapisi izgubijo vaše ime, naslov IP in brskalnik |
| Obračun: ime podjetja, e-poštni naslov za obračun, država, DDV številka, naročnina, poraba, računi | zaračunavati plačljive pakete | izvajanje pogodbe, zakonska obveznost | 10 let za računovodske zapise |
| Izmenjave s podporo | odgovarjati na zahteve | izvajanje pogodbe, zakoniti interes | 3 leta po zadnji izmenjavi |
| Tehnični dnevniki strežnika: naslov IP, datum, zahtevana stran, brskalnik | varnost in pravilno delovanje storitve | zakoniti interes, zakonska obveznost | največ 1 leto |
| Merjenje vmesnika: ogledi strani, časi nalaganja, napake JavaScript, brez parametrov naslova | odpraviti počasnost in napake v vmesniku | zakoniti interes | 30 dni |
| Merjenje aplikacije za iOS in Android, po vaši privolitvi: odprti zasloni, kretnje, napake in zrušitve, klici na hypha.s33d.fr (naslov brez parametrov, stanje, trajanje), številka vašega računa, model naprave in različica sistema | odpravljanje težav v aplikaciji | privolitev, ki jo lahko kadar koli prekličete v Nastavitvah aplikacije | 30 dni |

Račun S33D služi za prijavo v več storitev S33D. Če se odločite za prijavo z Googlom, Microsoftom, Applom, Facebookom ali GitHubom, S33D od tega ponudnika prejme samo vaš identifikator, preverjeni e-poštni naslov in ime; do vašega gesla nikoli nima dostopa.

S33D ne prodaja nobenih podatkov in jih ne uporablja za oglaševanje.

## 3. Podatki o nadzoru

Podatki, ki jih stranka pošilja Storitvi, lahko vsebujejo osebne podatke: uporabniška imena ali naslove IP v dnevnikih, e-poštne naslove, imena strojev, atribute sledi, naslove strani, ki jih ogledujejo obiskovalci spletnega mesta, spremljanega z RUM. Za te podatke:

- je **stranka upravljavec**: izbira, kaj pošilja, obvešča zadevne osebe in odgovarja na njihove zahteve;
- je **S33D obdelovalec**: te podatke obdeluje samo za zagotavljanje Storitve, po nastavitvi stranke, v skladu s točko 13 [prodajnih pogojev](/sl/terms/); paket Entreprise vključuje podpisano pogodbo o obdelavi podatkov;
- razlage in analize po incidentu piše model umetne inteligence družbe S33D, na njenih lastnih strežnikih v Franciji. Podatki, poslani modelu, ne gredo nobenemu ponudniku umetne inteligence in se ne uporabljajo za učenje modela;
- ima stranka orodja za omejitev tistega, kar pošilja: maskiranje ob prihodu (pravilo `secrets` je privzeto vklopljeno; kartice, IBAN, e-poštni naslovi, telefonske številke, javni naslovi IP, številke socialnega zavarovanja po izbiri), izločitveni filtri, vrstice, ki jih agent zavrže pred vsakim pošiljanjem.

### Obdobja hrambe

Obdobje ogleda je odvisno od paketa; podatki se nato izbrišejo, ko se izvede redno čiščenje baze, prikazano v zadnjem stolpcu.

| Podatki | Découverte | Pro in Entreprise | Izbrisano najkasneje |
|---|---|---|---|
| Dnevniki in sledi | 3 dni | 15 dni; 30 ali 90 dni z možnostjo podaljšane hrambe | 16 dni po prejemu; z možnostjo 31 ali 91 dni |
| Metrike v polni ločljivosti | 1 dan | 15 dni | 16 dni |
| Metrike na 5 minut | 30 dni | 92 dni | 93 dni |
| Metrike na eno uro | ni prikazano | 15 mesecev | 16 mesecev |
| Poizvedbe po bazah podatkov (DBM) | 15 dni | 15 dni | 16 dni |
| Dogodki RUM nadzorovanih spletnih mest | 30 dni | 30 dni | 31 dni |
| Seje uporabnikov nadzorovanih spletnih mest in aplikacij | 30 dni po zadnjem obisku | 30 dni po zadnjem obisku | 31 dni po zadnjem obisku |
| Procesi, omrežne povezave, vsebniki | 3 dni | 3 dni | 4 dni |
| Rezultati preverjanj | 30 dni | 30 dni | 31 dni |
| Rezultati sintetičnih testov | 92 dni | 92 dni | 93 dni |
| Dogodki in spremembe stanja alarmov | 13 mesecev | 13 mesecev | 14 mesecev |
| Popis strojne in programske opreme | zadnje poročilo vsakega gostitelja | zadnje poročilo vsakega gostitelja | ko se izbriše gostitelj ali prostor |

Nastavitve prostora (monitorji, nadzorne plošče, kanali, incidenti) se hranijo, dokler prostor obstaja. Na zahtevo lastnika se prostor in njegovi podatki izbrišejo, ne da bi čakali na te roke, ob upoštevanju obračunskih zapisov.

Ko izbrišete svoj račun S33D, HYPHA v običajnih okoliščinah v 25 urah izbriše vaš račun in vsak prostor, katerega edini član ste bili, skupaj z njegovimi podatki. Skupni prostor ostane drugim članom: če ste bili njegov edini lastnik, lastnik postane skrbnik z najdaljšim stažem; ključi API, ki ste jih ustvarili, se izbrišejo, vaš naslov pa se v incidentih in dnevniku revizije nadomesti z nevtralno oznako. Kanali za obvestila ostanejo, kot jih je nastavil prostor. Dokumenti za obračun se hranijo 10 let, brez imena podjetja, e-naslova za račune in davčne številke.

## 4. Prejemniki in obdelovalci

Podatki so dostopni samo osebju družbe S33D, ki jih potrebuje za Storitev, in članom prostora glede na njihovo vlogo. S33D uporablja naslednje obdelovalce:

| Obdelovalec | Vloga | Podatki | Lokacija |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | plačilo in obračun plačljivih paketov | identiteta za obračun, e-poštni naslov, država, DDV številka, plačilno sredstvo (vneseno pri Stripe), zneski | Irska; možni prenosi v Združene države, zajeti s standardnimi pogodbenimi klavzulami Evropske komisije |
| OVH SAS | gostovanje dveh poštnih relejnih strežnikov družbe S33D | e-pošta z obvestili in poročili (naslov prejemnika, vsebina alarma) | Francija |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) in izdajatelj brskalnika (Google, Mozilla, Apple, Microsoft) | dostava obvestil v iPhone, iPad, telefon Android ali brskalnik | žeton naprave in od konca do konca šifrirano obvestilo, ki ga ne morejo prebrati; v iPhonu in iPadu se prikaže splošno besedilo (»Novo obvestilo. Odprite HYPHA, da ga preberete.«), če ga naprava ne more dešifrirati | Združene države; prenosi, zajeti s standardnimi pogodbenimi klavzulami Evropske komisije |

Noben drug obdelovalec ne prejema podatkov Storitve: nobenega orodja za merjenje občinstva, nobenega oglaševalskega omrežja, nobenega ponudnika umetne inteligence. Obvestila SMS, napovedana kot kmalu, bodo pred odprtjem pripeljala do posodobitve tega seznama.

Kanali za obveščanje, ki jih stranka nastavi (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, spletni klici), in njena orodja za zahtevke (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) prejemajo alarme in, če se stranka tako odloči, njene razglašene incidente in vzdrževanja, po navodilih stranke; so lastni ponudniki stranke. HYPHA v teh orodjih za zahtevke tudi znova prebere stanje in dodeljeno osebo zahtevkov, ki jih je odprla. Prav tako oblačni konektorji berejo račune, ki jih stranka določi, z njenih lastnih agentov.

S33D lahko razkrije podatke organom, ki jih zahtevajo v pravnem okviru.

## 5. Gostovanje in prenosi

Storitev in njeni podatki so gostovani na lastni infrastrukturi družbe S33D, v Franciji. Edini možni prenosi zunaj Evropske unije so prenosi družbe Stripe, opisani zgoraj, in tisti, ki jih stranka sproži z izbiro kanala za obveščanje, ki je zunaj Unije.

## 6. Varnost

S33D šifrira izmenjave (HTTPS), hrani samo prstni odtis ključev API, vsako spremembo zapiše v dnevnik revizije, podatke ločuje po prostorih in uporablja ukrepe, opisane na strani [Varnost](/sl/docs/security/). Noben ukrep ne odpravi vsakega tveganja: S33D stranko o vsaki kršitvi varstva osebnih podatkov, ki jo zadeva, obvesti brez nepotrebnega odlašanja.

## 7. Piškotki in shramba brskalnika

| Ime | Vrsta | Namen | Trajanje |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` na lastno gostovanem strežniku brez HTTPS) | piškotek, nujen | prijava v vmesnik | 7 dni |
| `__Host-hypha_oidc` (`hypha_oidc` brez HTTPS) | piškotek, nujen | zaščita prijave z računom S33D | 10 minut |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | lokalna shramba | izbrani jezik, tema, meni in osveževanje | dokler jih ne izbrišete |
| `hypha_rum_sid` | shramba seje | merjenje zmogljivosti vmesnika | 30 minut nedejavnosti in zaprtje zavihka |
| `hypha_sid` | piškotek, merjenje občinstva (po vaši privolitvi) | povezovanje strani vmesnika, ki si jih ogledujete, z zahtevami, ki jih prejme strežnik | 30 minut nedejavnosti |

Nobenega oglaševalskega piškotka ali piškotka družbenega omrežja. Plačilna stran Stripe nastavi lastne piškotke, ki jih ureja politika družbe Stripe.

Skript RUM, ki ga stranka vstavi na svoja spletna mesta, nastavi piškotek `hypha_sid`: naključno ustvarjen identifikator seje, ki se izbriše po 30 minutah nedejavnosti in ki ga dnevniki dostopa strežnika stranke znova najdejo (možnost `data-cookie="false"` ga odstrani). Beleži ogledane strani, klike (ime elementa, nikoli vnesene vrednosti) in omrežne klice (naslov brez parametrov, stanje, trajanje) ter privzeto odstrani parametre naslova. SDK-ja za Android in iOS beležita iste podatke v aplikacijah stranke. Seje, obnovljene iz dnevnikov dostopa, nikoli ne hranijo vrednosti piškotka: samo prstni odtis, izračunan s skrivnostjo, lastno prostoru. Stranka o tem merjenju obvesti svoje obiskovalce in pridobi njihovo privolitev, kadar to zahteva zakon. Ko stranka pošilja dnevnike dostopa svojih strežnikov, stran z obiskanostjo šteje tudi obiske njenih spletišč in njihov izvor: odtis naslova in brskalnika, izračunan z isto skrivnostjo, se za to uporablja največ štiri dni, nato ostanejo samo dnevne številke. S33D tako šteje tudi obiske hypha.s33d.fr.

## 8. Vaše pravice

Imate pravico do dostopa, popravka, izbrisa, omejitve, prenosljivosti in ugovora ter pravico dati navodila o usodi svojih podatkov po vaši smrti. Pišite na [contact@s33d.fr](mailto:contact@s33d.fr); odgovorimo v enem mesecu. Če obstaja dvom o vaši identiteti, se lahko zahteva dokazilo o identiteti.

Za podatke o nadzoru se najprej obrnite na stranko, ki uporablja HYPHA: ona je upravljavec. S33D vsako zahtevo, ki jo prejme, posreduje stranki.

Pritožbo lahko vložite pri CNIL, francoskem organu za varstvo podatkov (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), ali pri organu svoje države.

### Izbris računa

Vaš račun HYPHA je vaš račun S33D. Izbrišete ga v brskalniku ali v aplikaciji HYPHA (Nastavitve, »Izbriši moj račun«):

1. odprite [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) in se prijavite;
2. potrdite izbris.

V 25 urah HYPHA izbriše vaš račun, vaše seje v brskalniku in aplikacijah, vaše naprave, registrirane za obvestila, vaše ključe API in vsak prostor, katerega edini član ste bili, skupaj z njegovimi podatki. Ostanejo računovodske listine, 10 let, brez imena podjetja, e-naslova za račune in davčne številke za DDV, ter vrstice revizijske sledi, največ 13 mesecev, brez vašega imena, naslova IP in brskalnika. Če želite izbrisati del podatkov, ne da bi izbrisali račun, pišite na [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Spremembe

Ta politika se lahko spremeni, zlasti z novimi funkcijami. Datum različice je na vrhu strani; pomembne spremembe se lastnikom prostorov napovedo po e-pošti.
