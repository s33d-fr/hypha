---
id: alerts
path: /hr/docs/alerts-and-channels/
title: Alarmi, prikaz Problemi i kanali obavijesti
nav: Alarmi i kanali
section: Alarmi i djelovanje
order: 41
updated: 2026-11-21
description: "Prikaz Problemi HYPHA-e, potvrda, prioriteti, eskalacije i trinaest kanala obavijesti: e-pošta, push obavijesti, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Jedan popis onoga što ne radi, razvrstan po prioritetu, i obavijesti koje stižu na mjesto gdje tim radi.
---
## Prikaz Problemi

Na vrhu bočne trake **Problemi** navodi svaku grupu monitora prostora koja nije OK, razvrstanu po prioritetu, zatim po starosti. Broj nepotvrđenih problema ostaje vidljiv u bočnoj traci.

Za svaki redak: prioritet, stanje, monitor, grupa, host, vrijednost, trajanje, potvrda, zadnja obavijest. Radnje:

- **Potvrdi**, s komentarom: ponovne obavijesti i eskalacije staju; povratak na OK briše potvrdu. Višestruki odabir potvrđuje skupno.
- **Objasni**: AI S33D-a opisuje vjerojatni uzrok (vidi [Objašnjenje i popravak](/hr/docs/explain-and-repair/)).
- **Stavi u vrijeme nedostupnosti** (vidi [Vremena nedostupnosti](/hr/docs/downtimes/)).
- **Otvori incident**, unaprijed popunjen monitorom, grupom i njihovom poviješću (vidi [Incidenti](/hr/docs/incidents/)).

Filtri: prioritet, stanje, potvrđeno ili ne, zadržano zbog vremena nedostupnosti ili ovisnosti, slobodan tekst.

## Prioriteti

| Prioritet | Boja | Predložena uporaba |
|---|---|---|
| P1 | crvena | servis nedostupan za kupce |
| P2 | narančasta | ispad se pogoršava ili pogađa funkciju |
| P3 | žuta | degradacija koju treba riješiti u istom danu |
| P4 | plava | za planiranje |
| P5 | siva | informacija |

## Kanali obavijesti

**Postavke › Kanali obavijesti** (uloga administratora). Svaki kanal ima gumb **Pošalji test**.

| Kanal | Postavke |
|---|---|
| E-pošta | jedna ili više adresa; jednostavna HTML poruka sa stanjem, vrijednošću, pragom, poveznicom na monitor i na objašnjenje te zadnjim recima dnevnika hosta |
| Push obavijesti | svi članovi prostora ili odabrani članovi; obavijest na telefonima i računalima koje su uključili, s poveznicom na problem i njegovo objašnjenje te gumbom **Potvrdi** (vidi [Mobilna aplikacija](/hr/docs/mobile-app/)) |
| Webhook | adresa i zaglavlja; JSON tijelo `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adresa dolaznog webhooka |
| Telegram | token bota i identifikator chata |
| ntfy | poslužitelj, tema, neobavezni token |
| PagerDuty | ključ usmjeravanja (Events API v2): okidanje, zatim razrješenje |
| Opsgenie | API ključ i regija (EU ili US): stvaranje, zatim zatvaranje |
| GLPI | adresa REST API-ja, token aplikacije i API token korisnika: tiket otvoren pri alarmu, riješen pri oporavku (vidi u nastavku) |

Svako slanje ima 10 sekundi za uspjeh i dva ponovna pokušaja. Tajne kanala (tokeni, ključevi, zaglavlja) nikad se više ne prikazuju.

SMS obavijesti, planirane za pakete Pro i Entreprise (0,10 € bez PDV-a svaka), još nisu otvorene.

### Kanal GLPI

Alarm otvara tiket u [GLPI](https://glpi-project.org)-ju preko njegova REST API-ja (`apirest.php`); oporavak ga rješava.

- **Alarm** (ALERT, WARN, bez podataka): otvara se tiket s naslovom iz monitora i grupe, nakon kojeg slijedi stabilna referenca (`[HYPHA-1a2b3c4d5e]`); njegova hitnost prati prioritet monitora (P1 vrlo visoka do P5 vrlo niska). Dok taj tiket nije riješen, podsjetnici, eskalacije i pogoršanje dodaju mu **nastavak** umjesto otvaranja drugog tiketa.
- **Oporavak**: nastavak koji javlja oporavak, zatim **rješenje**: tiket dobiva status riješen (zatvaranje ostaje kod GLPI-ja i njegova pravila odobrenja).
- **Pošalji test**: tiket otvoren i odmah riješen.

Postavke: adresa (`https://your-glpi/apirest.php` ili adresa GLPI-ja, automatski dopunjena), **token aplikacije** (Setup › General › API: uključite REST API, zatim API klijent s njegovim tokenom) i **API token korisnika** (Preferences › Remote access keys), po mogućnosti servisni račun s profilom Technician (smije stvarati tikete te dodavati nastavke i rješenja). Neobavezno: vrsta (incident ili zahtjev), entitet, ITIL kategorija, izvor zahtjeva (numerički ID-jevi GLPI-ja). API se doseže samo tokenima: bez prijave ili lozinke. Za svako slanje sesija se otvara, a zatim zatvara. GLPI u privatnoj mreži doseže se samo kad prostor dopušta privatne ciljeve (samostalno hostiranje).

Testirano prema GLPI 12.0.2 (službena slika, MariaDB 11.4): tiket otvoren s vrlo visokom hitnošću za monitor P1, nastavak dodan podsjetnikom, nastavak i rješenje pri oporavku (status riješen), test kanala, odbijen token (pogreška `ERROR_GLPI_LOGIN_USER_TOKEN` prikazana onakva kakva jest).

## Eskalacije

U opcijama monitora: ako grupa nakon odgode (na primjer 15 minuta) ostane izvan OK i nepotvrđena, HYPHA obavještava druge kanale, s njihovom vlastitom porukom. Više koraka može slijediti jedan za drugim.

## Zakazana izvješća

**Postavke › Izvješća** šalje e-poštom, po odabranom rasporedu:

- **sažetak**: dostupnost hostova, alarmi po prioritetu, najbučniji monitori, trajanje problema, SLO-ovi, incidenti, hostovi koji su se pojavili ili nestali, sigurnosna ažuriranja na čekanju, certifikati za obnovu u 30 dana;
- **stanje SLO-a**;
- **nadzorna ploča** prikazana kao vrijednosti i mali grafikoni.

Svako izvješće ima pregled i gumb za trenutačno slanje.
