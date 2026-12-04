---
id: alerts
path: /sl/docs/alerts-and-channels/
title: Alarmi, pogled Težave in kanali za obveščanje
nav: Alarmi in kanali
section: Alarmi in ukrepanje
order: 41
updated: 2026-11-21
description: "Pogled Težave HYPHA, prevzem, prioritete, stopnjevanja in trinajst kanalov za obveščanje: e-pošta, potisna obvestila, spletni klic, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: En sam seznam tega, kar ne deluje, razvrščen po prioriteti, in obvestila, ki dosežejo mesto, kjer ekipa dela.
---
## Pogled Težave

Na vrhu stranske vrstice **Težave** navaja vsako skupino monitorja prostora, ki ni OK, razvrščeno po prioriteti, nato po starosti. Število neprevzetih težav ostane vidno v stranski vrstici.

Za vsako vrstico: prioriteta, stanje, monitor, skupina, gostitelj, vrednost, trajanje, prevzem, zadnje obvestilo. Dejanja:

- **Prevzemi**, s komentarjem: ponovna obvestila in stopnjevanja se ustavijo; vrnitev na OK prevzem počisti. Večkratna izbira prevzame skupaj.
- **Razloži**: UI S33D opiše verjetni vzrok (glejte [Razlaga in popravilo](/sl/docs/explain-and-repair/)).
- **Postavi v čas nedelovanja** (glejte [Časi nedelovanja](/sl/docs/downtimes/)).
- **Odpri incident**, vnaprej izpolnjen z monitorjem, skupino in njuno zgodovino (glejte [Incidenti](/sl/docs/incidents/)).

Filtri: prioriteta, stanje, prevzeto ali ne, zadržano zaradi časa nedelovanja ali odvisnosti, prosto besedilo.

## Prioritete

| Prioriteta | Barva | Predlagana uporaba |
|---|---|---|
| P1 | rdeča | storitev za stranke ne deluje |
| P2 | oranžna | izpad se slabša ali zadeva funkcijo |
| P3 | rumena | poslabšanje, ki ga je treba rešiti v istem dnevu |
| P4 | modra | za načrtovanje |
| P5 | siva | informacija |

## Kanali za obveščanje

**Nastavitve › Kanali za obveščanje** (vloga skrbnika). Vsak kanal ima gumb **Pošlji preizkus**.

| Kanal | Nastavitve |
|---|---|
| E-pošta | en ali več naslovov; preprosto sporočilo HTML s stanjem, vrednostjo, pragom, povezavo na monitor in na razlago ter zadnjimi vrsticami dnevnika gostitelja |
| Potisna obvestila | vsi člani prostora ali izbrani člani; obvestilo na telefonih in računalnikih, ki so jih vklopili, s povezavo na težavo in njeno razlago ter gumbom **Prevzemi** (glejte [Mobilna aplikacija](/sl/docs/mobile-app/)) |
| Spletni klic | naslov in glave; telo JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | naslov dohodnega spletnega klica |
| Telegram | žeton bota in identifikator klepeta |
| ntfy | strežnik, tema, neobvezen žeton |
| PagerDuty | ključ za usmerjanje (Events API v2): sprožitev, nato razrešitev |
| Opsgenie | ključ API in regija (EU ali US): ustvarjanje, nato zaprtje |
| GLPI | naslov API REST, žeton aplikacije in žeton API uporabnika: zahtevek odprt ob alarmu, rešen ob okrevanju (glejte spodaj) |

Vsako pošiljanje ima 10 sekund za uspeh in dva ponovna poskusa. Skrivnosti kanala (žetoni, ključi, glave) se nikoli več ne prikažejo.

Obvestila SMS, načrtovana za pakete Pro in Entreprise (0,10 € brez DDV za vsako), še niso odprta.

### Kanal GLPI

Alarm odpre zahtevek v [GLPI](https://glpi-project.org) prek njegovega API REST (`apirest.php`); okrevanje ga reši.

- **Alarm** (ALERT, WARN, brez podatkov): odpre se zahtevek z naslovom iz monitorja in skupine, ki mu sledi stabilen sklic (`[HYPHA-1a2b3c4d5e]`); njegova nujnost sledi prioriteti monitorja (P1 zelo visoka do P5 zelo nizka). Dokler ta zahtevek ni rešen, mu opomniki, stopnjevanja in poslabšanje dodajo **nadaljevanje** namesto odpiranja drugega zahtevka.
- **Okrevanje**: nadaljevanje, ki sporoča okrevanje, nato **rešitev**: zahtevek dobi stanje rešen (zapiranje ostane pri GLPI in njegovem pravilu odobritve).
- **Pošlji preizkus**: zahtevek, odprt in takoj rešen.

Nastavitve: naslov (`https://your-glpi/apirest.php` ali naslov GLPI, samodejno dopolnjen), **žeton aplikacije** (Setup › General › API: vklopite API REST, nato odjemalec API z njegovim žetonom) in **žeton API uporabnika** (Preferences › Remote access keys), po možnosti storitveni račun s profilom Technician (ki sme ustvarjati zahtevke ter dodajati nadaljevanja in rešitve). Neobvezno: vrsta (incident ali zahteva), entiteta, kategorija ITIL, vir zahteve (številski ID-ji GLPI). API se doseže samo z žetoni: brez prijave ali gesla. Za vsako pošiljanje se seja odpre, nato zapre. GLPI v zasebnem omrežju se doseže samo, kadar prostor dovoljuje zasebne cilje (samostojno gostovanje).

Preizkušeno proti GLPI 12.0.2 (uradna slika, MariaDB 11.4): zahtevek, odprt z zelo visoko nujnostjo za monitor P1, nadaljevanje, dodano z opomnikom, nadaljevanje in rešitev ob okrevanju (stanje rešen), preizkus kanala, zavrnjen žeton (napaka `ERROR_GLPI_LOGIN_USER_TOKEN` prikazana takšna, kot je).

## Stopnjevanja

V možnostih monitorja: če skupina po zamiku (na primer 15 minut) ostane izven OK in neprevzeta, HYPHA obvesti druge kanale, z njihovim lastnim sporočilom. Več korakov lahko sledi drug drugemu.

## Načrtovana poročila

**Nastavitve › Poročila** pošlje po e-pošti, po izbranem urniku:

- **povzetek**: razpoložljivost gostiteljev, alarmi po prioriteti, najbolj hrupni monitorji, trajanje težav, SLO, incidenti, gostitelji, ki so se pojavili ali izginili, čakajoče varnostne posodobitve, certifikati za obnovo v 30 dneh;
- **stanje SLO**;
- **nadzorno ploščo**, upodobljeno kot vrednosti in majhni grafi.

Vsako poročilo ima predogled in gumb za takojšnje pošiljanje.
