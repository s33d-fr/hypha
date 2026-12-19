---
id: alerts
path: /hr/docs/alerts-and-channels/
title: Alarmi, prikaz Problemi i kanali obavijesti
nav: Alarmi i kanali
section: Alarmi i djelovanje
order: 41
updated: 2026-12-19
description: "Prikaz Problemi HYPHA-e, potvrda, prioriteti, eskalacije, kanali obavijesti (e-pošta, push obavijesti, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) i alati za tikete: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | alati za tikete, povezani u Postavke › Upravljanje tiketima (vidi u nastavku) |

Svako slanje ima 10 sekundi za uspjeh i dva ponovna pokušaja. Tajne kanala (tokeni, ključevi, zaglavlja) nikad se više ne prikazuju.

SMS obavijesti, planirane za pakete Pro i Entreprise (0,10 € bez PDV-a svaka), još nisu otvorene.

### Alati za tikete

Postavke › **Upravljanje tiketima** povezuje GLPI, ServiceNow, Jiru (Cloud ili Data Center, uključujući Jira Service Management), iTop, Znuny (ili OTRS Community) i Redmine. HYPHA u njima otvara tri vrste tiketa:

- **Problemi**: alat se dodaje kao kanal monitorima koji trebaju otvarati tikete. Jedan tiket po monitoru i grupi dok nije riješen. Prema zadanim postavkama otvara ga samo alarm; postavka „Upozorenje i uzbuna” dodaje upozorenja i izostanak podataka.
- **Proglašeni incidenti**: okvir **Incidenti** na alatu u njemu otvara tiket za svaki proglašeni incident (vidi [Incidenti](/hr/docs/incidents/)), bez obzira na njegovu ozbiljnost. Svaka promjena statusa upisuje bilješku; riješeni incident rješava tiket. Tiketi incidenta prikazuju se na njegovoj stranici.
- **Održavanja**: s okvirom za održavanja svako planirano održavanje postaje **promjena** (vidi [Vremena nedostupnosti](/hr/docs/downtimes/)), sa svojim vremenskim prozorom. Izmjena upisuje bilješku; kraj prozora ili brisanje održavanja zatvara promjenu (ServiceNow i iTop: samo bilješka, zatvaranje promjene ostaje njihovu procesu upravljanja promjenama). Održavanje koje je već završilo kad je stvoreno ne otvara ništa; ponavljajuće održavanje otvara jednu jedinu promjenu.

Naslov nosi stabilnu referencu (`[HYPHA-1a2b3c4d5e]`), upisanu i u polje korelacije ServiceNowa te kao Jira oznaka. Sljedeće obavijesti (podsjetnik, eskalacija, nestabilnost, ponavljanje) upisuju bilješku na otvoreni tiket. Pri oporavku HYPHA rješava tiket, zatim ga ponovno čita: rješenje koje alat nije primijenio prikazuje se kao pogreška.

**Praćenje**: svake dvije minute HYPHA ponovno čita svaki otvoreni tiket. Broj, status i dodijeljena osoba prikazuju se na problemu, na incidentu i u Postavke › Upravljanje tiketima. Tiket ručno zatvoren u alatu nikad ne zatvara alarm; oporavak koji nije mogao biti prenesen nadoknađuje se pri tom ponovnom čitanju.

Ništa se ne gubi kad je alat nedostupan: zahtjev čeka u redu čekanja HYPHA-e i ponavlja se nakon 1, 2, 5, 15, 30, zatim 60 minuta (ili nakon odgode koju zatraži alat) tijekom 24 sata. Prije svakog stvaranja HYPHA traži referencu u alatu: slanje prekinuto nakon stvaranja preuzima postojeći tiket umjesto otvaranja drugog. **Pošalji probu** otvara tiket, upisuje u njega bilješku i odmah ga rješava.

| Alat | Pristup | Što HYPHA radi |
|---|---|---|
| GLPI | adresa REST API-ja (`apirest.php`), token aplikacije, API token korisnika (Preferences › Remote access keys), po mogućnosti servisni račun s profilom Technician | tiket (incident ili zahtjev), nastavci, rješenje (status „riješen”); održavanje kao promjena, riješena na kraju. Hitnost prema prioritetu monitora. Neobavezno: entitet, ITIL kategorija, izvor zahtjeva |
| ServiceNow | adresa instance, račun i lozinka ili OAuth klijent; uloga itil | incident, radne bilješke, podesivo stanje i kod rješenja (prazan kod: aktivni kod instance); održavanje kao zahtjev za promjenu (`change_request`, podesiva vrsta), bilješka na kraju |
| Jira | adresa web-mjesta, API token (Cloud) ili osobni pristupni token (Data Center), ključ projekta | tiket odabrane vrste (neobavezne vrste za incidente i održavanja), komentari, prijelaz u završeni status |
| iTop | adresa, račun s profilom „REST Services User”, organizacija, tim i agent | korisnički zahtjev (ili incident, podesiva klasa), privatni dnevnik; pri oporavku dodjela timu i agentu (iTop ne rješava novi zahtjev), zatim rješenje; održavanje kao normalna promjena, bilješka na kraju, zatvaranje prepušteno procesu upravljanja promjenama |
| Znuny | adresa koja završava s `/otrs`, agent i lozinka, postojeći korisnik klijent, web-usluga uvezena iz predloška GenericTicketConnectorREST | tiket u odabranom redu s internim člankom, zatim interni članci, podesivo stanje zatvaranja („closed successful”); održavanje kao tiket odabrane vrste. Ponovna čitanja idu preko Znuny sesije: lozinka se nikad ne pojavljuje u adresi |
| Redmine | adresa, API ključ (uključena REST web-usluga), projekt | zadatak odabranog trackera, bilješke, zatvoreni status; održavanje kao zadatak s datumima prozora |

GLPI, iTop, Znuny i Redmine prihvaćaju http adresu za alat u vašoj mreži; ServiceNow i Jira zahtijevaju https. Alat u privatnoj mreži doseže se samo kad prostor dopušta privatne ciljeve (samostalno hostiranje).

Provjereno u prosincu 2026. na Jira Cloudu, razvojnoj instanci ServiceNowa (račun samo s ulogom itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 i Redmine 6.1.7: za svaki proba kanala, proglašeni incident otvoren pa riješen, održavanje otvoreno kao promjena pa zatvoreno, dodjela napravljena u alatu pa ponovno pročitana. Jira: stvarni alarm otvorio je tiket za 30 sekundi, a ručno zatvoreni tiket ponovno je pročitan bez zatvaranja alarma. ServiceNow: „Solution provided” više ne postoji na toj instanci; ako polje ostane prazno, kod rješenja uzima se iz kodova koje instanca prihvaća.

## Eskalacije

U opcijama monitora: ako grupa nakon odgode (na primjer 15 minuta) ostane izvan OK i nepotvrđena, HYPHA obavještava druge kanale, s njihovom vlastitom porukom. Više koraka može slijediti jedan za drugim.

## Zakazana izvješća

**Postavke › Izvješća** šalje e-poštom, po odabranom rasporedu:

- **sažetak**: dostupnost hostova, alarmi po prioritetu, najbučniji monitori, trajanje problema, SLO-ovi, incidenti, hostovi koji su se pojavili ili nestali, sigurnosna ažuriranja na čekanju, certifikati za obnovu u 30 dana;
- **stanje SLO-a**;
- **nadzorna ploča** prikazana kao vrijednosti i mali grafikoni.

Svako izvješće ima pregled i gumb za trenutačno slanje.
