---
id: alerts
path: /sl/docs/alerts-and-channels/
title: Alarmi, pogled Težave in kanali za obveščanje
nav: Alarmi in kanali
section: Alarmi in ukrepanje
order: 41
updated: 2026-12-19
description: "Pogled Težave HYPHA, prevzem, prioritete, stopnjevanja, kanali za obveščanje (e-pošta, potisna obvestila, spletni klic, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) in orodja za zahtevke: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | orodja za zahtevke, povezana v Nastavitve › Upravljanje zahtevkov (glejte spodaj) |

Vsako pošiljanje ima 10 sekund za uspeh in dva ponovna poskusa. Skrivnosti kanala (žetoni, ključi, glave) se nikoli več ne prikažejo.

Obvestila SMS, načrtovana za pakete Pro in Entreprise (0,10 € brez DDV za vsako), še niso odprta.

### Orodja za zahtevke

Nastavitve › **Upravljanje zahtevkov** poveže GLPI, ServiceNow, Jiro (Cloud ali Data Center, vključno z Jira Service Management), iTop, Znuny (ali skupnostno različico OTRS) in Redmine. HYPHA v njih odpira tri vrste zahtevkov:

- **Težave**: orodje se doda kot kanal monitorjem, ki naj odpirajo zahtevke. En zahtevek na monitor in skupino, dokler ni rešen. Privzeto ga odpre le alarm; nastavitev „Opozorilo in alarm“ doda opozorila in odsotnost podatkov.
- **Razglašeni incidenti**: polje **Incidenti** pri orodju v njem odpre zahtevek za vsak razglašeni incident (glejte [Incidenti](/sl/docs/incidents/)), ne glede na njegovo resnost. Vsaka sprememba stanja vanj zapiše opombo; rešen incident reši zahtevek. Zahtevki incidenta so prikazani na njegovi strani.
- **Vzdrževanja**: s poljem za vzdrževanja vsako načrtovano vzdrževanje postane **sprememba** (glejte [Časi nedelovanja](/sl/docs/downtimes/)), s svojim časovnim oknom. Urejanje vanjo zapiše opombo; konec okna ali izbris vzdrževanja spremembo zapre (ServiceNow in iTop: le opomba, zapiranje spremembe ostane pri njunem procesu upravljanja sprememb). Vzdrževanje, ki je ob ustvarjanju že končano, ne odpre ničesar; ponavljajoče se vzdrževanje odpre eno samo spremembo.

Naslov nosi stabilen sklic (`[HYPHA-1a2b3c4d5e]`), zapisan tudi v polje korelacije ServiceNow in kot oznaka Jira. Nadaljnja obvestila (opomnik, stopnjevanje, nestabilnost, ponovitev) zapišejo opombo na odprti zahtevek. Ob okrevanju HYPHA zahtevek reši in ga nato znova prebere: rešitev, ki je orodje ni uveljavilo, se prikaže kot napaka.

**Spremljanje**: vsaki dve minuti HYPHA znova prebere vsak odprt zahtevek. Številka, stanje in dodeljena oseba se prikažejo pri težavi, pri incidentu in v Nastavitve › Upravljanje zahtevkov. Zahtevek, ki ga v orodju zaprete ročno, nikoli ne zapre alarma; okrevanje, ki ga ni bilo mogoče posredovati, se nadoknadi ob tem ponovnem branju.

Nič se ne izgubi, ko orodje ni dosegljivo: zahteva čaka v vrsti HYPHA in se 24 ur ponavlja po 1, 2, 5, 15, 30, nato 60 minutah (ali po zamiku, ki ga zahteva orodje). Pred vsakim ustvarjanjem HYPHA poišče sklic v orodju: pošiljanje, prekinjeno po ustvarjanju, prevzame obstoječi zahtevek namesto odpiranja drugega. **Pošlji preizkus** odpre zahtevek, vanj zapiše opombo in ga takoj reši.

| Orodje | Dostop | Kaj naredi HYPHA |
|---|---|---|
| GLPI | naslov API REST (`apirest.php`), žeton aplikacije, žeton API uporabnika (Preferences › Remote access keys), po možnosti storitveni račun s profilom Technician | zahtevek (incident ali zahteva), nadaljevanja, rešitev (stanje „rešen“); vzdrževanje kot sprememba, rešena ob koncu. Nujnost glede na prioriteto monitorja. Neobvezno: entiteta, kategorija ITIL, vir zahteve |
| ServiceNow | naslov instance, račun in geslo ali odjemalec OAuth; vloga itil | incident, delovne opombe, nastavljivo stanje in koda rešitve (prazna koda: aktivna koda instance); vzdrževanje kot zahteva za spremembo (`change_request`, nastavljiva vrsta), opomba ob koncu |
| Jira | naslov spletnega mesta, žeton API (Cloud) ali osebni žeton za dostop (Data Center), ključ projekta | zahtevek izbrane vrste (neobvezne vrste za incidente in vzdrževanja), komentarji, prehod v dokončano stanje |
| iTop | naslov, račun s profilom „REST Services User“, organizacija, ekipa in agent | uporabniška zahteva (ali incident, nastavljiv razred), zasebni dnevnik; ob okrevanju dodelitev ekipi in agentu (iTop nove zahteve ne reši), nato rešitev; vzdrževanje kot običajna sprememba, opomba ob koncu, zapiranje prepuščeno procesu upravljanja sprememb |
| Znuny | naslov, ki se konča z `/otrs`, agent in geslo, obstoječi uporabnik stranke, spletna storitev, uvožena iz predloge GenericTicketConnectorREST | zahtevek v izbrani čakalni vrsti z notranjim člankom, nato notranji članki, nastavljivo stanje zaprtja („closed successful“); vzdrževanje kot zahtevek izbrane vrste. Ponovna branja potekajo prek seje Znuny: geslo se nikoli ne pojavi v naslovu |
| Redmine | naslov, ključ API (vklopljena spletna storitev REST), projekt | zadeva izbranega trackerja, opombe, zaprto stanje; vzdrževanje kot zadeva z datumi okna |

GLPI, iTop, Znuny in Redmine sprejmejo naslov http za orodje v vašem omrežju; ServiceNow in Jira zahtevata https. Orodje v zasebnem omrežju se doseže samo, kadar prostor dovoljuje zasebne cilje (samostojno gostovanje).

Preizkušeno decembra 2026 z Jira Cloud, razvijalsko instanco ServiceNow (račun samo z vlogo itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 in Redmine 6.1.7: pri vsakem preizkus kanala, razglašeni incident odprt in nato rešen, vzdrževanje odprto kot sprememba in nato zaprto, dodelitev, opravljena v orodju in nato znova prebrana. Jira: pravi alarm je v 30 sekundah odprl zahtevek, ročno zaprt zahtevek pa je bil znova prebran, ne da bi se alarm zaprl. ServiceNow: „Solution provided“ na tej instanci ne obstaja več; če polje ostane prazno, se koda rešitve vzame izmed kod, ki jih instanca sprejme.

## Stopnjevanja

V možnostih monitorja: če skupina po zamiku (na primer 15 minut) ostane izven OK in neprevzeta, HYPHA obvesti druge kanale, z njihovim lastnim sporočilom. Več korakov lahko sledi drug drugemu.

## Načrtovana poročila

**Nastavitve › Poročila** pošlje po e-pošti, po izbranem urniku:

- **povzetek**: razpoložljivost gostiteljev, alarmi po prioriteti, najbolj hrupni monitorji, trajanje težav, SLO, incidenti, gostitelji, ki so se pojavili ali izginili, čakajoče varnostne posodobitve, certifikati za obnovo v 30 dneh;
- **stanje SLO**;
- **nadzorno ploščo**, upodobljeno kot vrednosti in majhni grafi.

Vsako poročilo ima predogled in gumb za takojšnje pošiljanje.
