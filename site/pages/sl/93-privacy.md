---
id: privacy
kind: page
path: /sl/privacy/
title: Politika zasebnosti HYPHA
updated: 2026-12-04
description: "Kako S33D obdeluje osebne podatke v storitvi HYPHA: podatki o računu in obračunu, podatki o nadzoru strank, obdobja hrambe, obdelovalci, gostovanje v Franciji, pravice posameznikov, na katere se podatki nanašajo."
lead: HYPHA gosti S33D na lastni infrastrukturi, v Franciji. Ta stran pove, katere podatke obdelujemo, zakaj, kako dolgo, s kom in kako uveljavljate svoje pravice. Različica z dne 4. decembra 2026. Ta prevod je namenjen lažjemu razumevanju. Velja samo francoska različica.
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
| Dnevnik revizije: avtor, dejanje, predmet, datum, naslov IP, brskalnik | varnost, dokaz o spremembah | zakoniti interes | 13 mesecev; ob izbrisu računa vaši zapisi izgubijo vaše ime, naslov IP in brskalnik |
| Obračun: ime podjetja, e-poštni naslov za obračun, država, DDV številka, naročnina, poraba, računi | zaračunavati plačljive pakete | izvajanje pogodbe, zakonska obveznost | 10 let za računovodske zapise |
| Izmenjave s podporo | odgovarjati na zahteve | izvajanje pogodbe, zakoniti interes | 3 leta po zadnji izmenjavi |
| Tehnični dnevniki strežnika: naslov IP, datum, zahtevana stran, brskalnik | varnost in pravilno delovanje storitve | zakoniti interes, zakonska obveznost | največ 1 leto |
| Merjenje vmesnika: ogledi strani, časi nalaganja, napake JavaScript, brez parametrov naslova | odpraviti počasnost in napake v vmesniku | zakoniti interes | 30 dni |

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

Noben drug obdelovalec ne prejema podatkov Storitve: nobenega orodja za merjenje občinstva, nobenega oglaševalskega omrežja, nobenega ponudnika umetne inteligence. Obvestila SMS, napovedana kot kmalu, bodo pred odprtjem pripeljala do posodobitve tega seznama.

Kanali za obveščanje, ki jih stranka nastavi (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, spletni klici), prejemajo alarme po navodilih stranke; so lastni ponudniki stranke. Prav tako oblačni konektorji berejo račune, ki jih stranka določi, z njenih lastnih agentov.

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

Nobenega oglaševalskega piškotka ali piškotka družbenega omrežja. Plačilna stran Stripe nastavi lastne piškotke, ki jih ureja politika družbe Stripe.

Skript RUM, ki ga stranka vstavi na svoja spletna mesta, ne nastavi nobenega piškotka; identifikator seje hrani v zavihku obiskovalca (`sessionStorage`) in privzeto odstrani parametre naslova. Stranka o tem merjenju obvesti svoje obiskovalce.

## 8. Vaše pravice

Imate pravico do dostopa, popravka, izbrisa, omejitve, prenosljivosti in ugovora ter pravico dati navodila o usodi svojih podatkov po vaši smrti. Pišite na [contact@s33d.fr](mailto:contact@s33d.fr); odgovorimo v enem mesecu. Če obstaja dvom o vaši identiteti, se lahko zahteva dokazilo o identiteti.

Za podatke o nadzoru se najprej obrnite na stranko, ki uporablja HYPHA: ona je upravljavec. S33D vsako zahtevo, ki jo prejme, posreduje stranki.

Pritožbo lahko vložite pri CNIL, francoskem organu za varstvo podatkov (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), ali pri organu svoje države.

## 9. Spremembe

Ta politika se lahko spremeni, zlasti z novimi funkcijami. Datum različice je na vrhu strani; pomembne spremembe se lastnikom prostorov napovedo po e-pošti.
