---
id: privacy
kind: page
path: /sk/privacy/
title: Zásady ochrany osobných údajov HYPHA
updated: 2026-12-19
description: "Ako S33D spracúva osobné údaje v službe HYPHA: údaje o účte a fakturácii, monitorovacie údaje zákazníkov, doby uchovávania, sprostredkovatelia, hostovanie vo Francúzsku, práva dotknutých osôb."
lead: "HYPHA je hostovaná spoločnosťou S33D na jej vlastnej infraštruktúre vo Francúzsku. Táto stránka hovorí, aké údaje spracúvame, prečo, ako dlho, s kým a ako uplatniť svoje práva. Znenie z 17. decembra 2026. Tento preklad sa poskytuje pre pohodlie; rozhodujúca je francúzska verzia."
---

> Tento preklad má informatívny charakter. Právne záväzná je iba francúzska verzia.

## 1. Kto spracúva vaše údaje

**S33D**, francúzska spoločnosť s ručením obmedzeným (SARL) so základným imaním 1 000 €, obchodný register v Douai 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Francúzsko. Kontakt pre akúkoľvek otázku k vašim údajom: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D koná v dvoch úlohách:

| Údaje | Úloha S33D |
|---|---|
| Účty, členovia, fakturácia, podpora, bezpečnosť a meranie webu a rozhrania | **prevádzkovateľ** |
| Monitorovacie údaje odosielané zákazníkmi (metriky, záznamy, trasy, inventár, udalosti) | **sprostredkovateľ** pre zákazníka, ktorý je prevádzkovateľom |

Pri vlastnom hostovaní (plán Libre) S33D neprijíma žiadne údaje: všetko zostáva na serveri zákazníka.

## 2. Údaje, pri ktorých je S33D prevádzkovateľom

| Údaje | Účel | Právny základ | Uchovávanie |
|---|---|---|---|
| Účet: identifikátor, e-mailová adresa, meno, dátum posledného prihlásenia | vytvorenie a zabezpečenie prístupu, prepojenie s priestormi | plnenie zmluvy | kým účet existuje; vymazanie na žiadosť, alebo do 25 hodín po vymazaní vášho účtu S33D |
| Priestory: členstvo, rola, pozvania | správa práv v rámci priestoru | plnenie zmluvy | kým priestor existuje; vaše členstvo zaniká s vaším účtom |
| Relácia: cookie `__Host-hypha_session`, adresa IP a prehliadač relácie | udržanie vášho prihlásenia | plnenie zmluvy | 7 dní |
| Relácia aplikácií pre iOS a Android: prihlasovací token uložený v kľúčenke (iOS) alebo v šifrovanom úložisku (Android) zariadenia, IP adresa a verzia aplikácie | udržať aplikáciu prihlásenú | plnenie zmluvy | 90 dní, obnovované, kým sa aplikácia používa; vymazané pri odhlásení |
| Upozornenia v zariadení: token zariadenia (aplikácia) alebo adresa odberu (prehliadač), kľúče na šifrovanie upozornení, jazyk | posielať upozornenia, ktoré ste si zvolili | plnenie zmluvy | kým sú upozornenia zapnuté; vymazané, hneď ako Apple, Google alebo vydavateľ prehliadača oznámi, že zariadenie zaniklo |
| Protokol auditu: autor, akcia, objekt, dátum, adresa IP, prehliadač | bezpečnosť, dôkaz o zmenách | oprávnený záujem | 13 mesiacov; po vymazaní účtu vaše záznamy stratia vaše meno, adresu IP a prehliadač |
| Fakturácia: názov firmy, e-mail na fakturáciu, krajina, číslo DPH, predplatné, spotreba, faktúry | fakturácia platených plánov | plnenie zmluvy, zákonná povinnosť | 10 rokov pre účtovné doklady |
| Komunikácia s podporou | vybavovanie žiadostí | plnenie zmluvy, oprávnený záujem | 3 roky po poslednej komunikácii |
| Technické záznamy servera: adresa IP, dátum, požadovaná stránka, prehliadač | bezpečnosť a riadne fungovanie služby | oprávnený záujem, zákonná povinnosť | najviac 1 rok |
| Meranie rozhrania: zobrazenia stránok, doby načítania, chyby JavaScriptu, bez parametrov adresy | oprava pomalosti a chýb v rozhraní | oprávnený záujem | 30 dní |
| Meranie aplikácie pre iOS a Android, po vašom súhlase: otvorené obrazovky, gestá, chyby a pády, volania na hypha.s33d.fr (adresa bez parametrov, stav, trvanie), číslo vášho účtu, model zariadenia a verzia systému | oprava problémov aplikácie | súhlas, ktorý môžete kedykoľvek odvolať v Nastaveniach aplikácie | 30 dní |

Účet S33D slúži na prihlásenie do niekoľkých služieb S33D. Ak sa prihlásite cez Google, Microsoft, Apple, Facebook alebo GitHub, S33D od tohto poskytovateľa získa len váš identifikátor, overenú e-mailovú adresu a meno; k vášmu heslu nemá nikdy prístup.

S33D údaje nepredáva a nepoužíva ich na reklamu.

## 3. Monitorovacie údaje

Údaje, ktoré zákazník odosiela Službe, môžu obsahovať osobné údaje: používateľské mená alebo adresy IP v záznamoch, e-mailové adresy, názvy strojov, atribúty trás, adresy stránok zobrazených návštevníkmi webu sledovaného pomocou RUM. Pri týchto údajoch:

- **zákazník je prevádzkovateľom**: volí, čo odosiela, informuje dotknuté osoby a vybavuje ich žiadosti;
- **S33D je sprostredkovateľ**: tieto údaje spracúva len na poskytovanie Služby, podľa konfigurácie zákazníka, na základe článku 13 [všeobecných obchodných podmienok](/sk/terms/); plán Entreprise zahŕňa podpísanú zmluvu o spracúvaní osobných údajov;
- vysvetlenia a postmortemy píše model AI od S33D na jej vlastných serveroch vo Francúzsku. Údaje odoslané modelu nejdú žiadnemu poskytovateľovi AI a nepoužívajú sa na trénovanie modelu;
- zákazník má nástroje na obmedzenie toho, čo odosiela: maskovanie pri príchode (pravidlo `secrets` je predvolene zapnuté; karty, IBAN, e-maily, telefónne čísla, verejné adresy IP, rodné čísla podľa voľby), vylučovacie filtre, riadky zahodené agentom pred akýmkoľvek odoslaním.

### Doby uchovávania

Doba zobrazenia závisí od plánu; údaje sa potom vymažú pri pravidelnom čistení databázy, uvedenom v poslednom stĺpci.

| Údaje | Découverte | Pro a Entreprise | Vymazané najneskôr |
|---|---|---|---|
| Záznamy a trasy | 3 dni | 15 dní; 30 alebo 90 dní s voľbou predĺženého uchovávania | 16 dní po prijatí; s voľbou 31 alebo 91 dní |
| Metriky v plnom rozlíšení | 1 deň | 15 dní | 16 dní |
| Metriky 5 minút | 30 dní | 92 dní | 93 dní |
| Metriky jednej hodiny | nezobrazujú sa | 15 mesiacov | 16 mesiacov |
| Databázové dopyty (DBM) | 15 dní | 15 dní | 16 dní |
| Udalosti RUM sledovaných webov | 30 dní | 30 dní | 31 dní |
| Relácie používateľov sledovaných webov a aplikácií | 30 dní po poslednej návšteve | 30 dní po poslednej návšteve | 31 dní po poslednej návšteve |
| Procesy, sieťové spojenia, kontajnery | 3 dni | 3 dni | 4 dni |
| Výsledky kontrol | 30 dní | 30 dní | 31 dní |
| Výsledky syntetických testov | 92 dní | 92 dní | 93 dní |
| Udalosti a zmeny stavu výstrah | 13 mesiacov | 13 mesiacov | 14 mesiacov |
| Inventár hardvéru a softvéru | posledné hlásenie každého hostiteľa | posledné hlásenie každého hostiteľa | pri odstránení hostiteľa alebo priestoru |

Nastavenia priestoru (monitory, prístrojové panely, kanály, incidenty) sa uchovávajú, kým priestor existuje. Na žiadosť vlastníka sa priestor a jeho údaje vymažú, bez čakania na tieto lehoty, s výhradou fakturačných dokladov.

Keď vymažete svoj účet S33D, HYPHA za bežných podmienok do 25 hodín vymaže váš účet a každý priestor, ktorého ste boli jediným členom, aj s jeho údajmi. Zdieľaný priestor zostáva ostatným členom: ak ste boli jeho jediným vlastníkom, vlastníkom sa stane najdlhšie pôsobiaci správca; kľúče API, ktoré ste vytvorili, sa vymažú a vaša adresa sa v incidentoch a v protokole auditu nahradí neutrálnym označením. Kanály oznámení zostanú tak, ako ich priestor nastavil. Fakturačné doklady sa uchovávajú 10 rokov, bez obchodného mena, fakturačného e-mailu a IČ DPH.

## 4. Príjemcovia a sprostredkovatelia

Údaje sú prístupné len zamestnancom S33D, ktorí ich pre Službu potrebujú, a členom priestoru podľa ich roly. S33D využíva týchto sprostredkovateľov:

| Sprostredkovateľ | Úloha | Údaje | Umiestnenie |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | platba a fakturácia platených plánov | fakturačná identita, e-mail, krajina, číslo DPH, platobná metóda (zadaná u Stripe), sumy | Írsko; možné prenosy do Spojených štátov, kryté štandardnými zmluvnými doložkami Európskej komisie |
| OVH SAS | hostovanie dvoch poštových prenosových serverov S33D | e-maily s oznámeniami a zostavami (adresa príjemcu, obsah výstrahy) | Francúzsko |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) a vydavateľ prehliadača (Google, Mozilla, Apple, Microsoft) | doručovanie upozornení do iPhonu, iPadu, telefónu s Androidom alebo prehliadača | token zariadenia a end-to-end šifrované upozornenie, ktoré nemôžu prečítať; na iPhone a iPade sa zobrazí všeobecný text („Nové oznámenie. Otvorte HYPHA a prečítajte si ho.“), ak ho zariadenie nedokáže dešifrovať | Spojené štáty; prenosy kryté štandardnými zmluvnými doložkami Európskej komisie |

Žiadny iný sprostredkovateľ neprijíma údaje zo Služby: žiadny nástroj merania návštevnosti, žiadna reklamná sieť, žiadny poskytovateľ AI. Oznámenia SMS, oznámené ako pripravované, povedú pred svojím otvorením k aktualizácii tohto zoznamu.

Kanály oznámení, ktoré zákazník nastaví (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhooky), a jeho nástroje na správu tiketov (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) prijímajú výstrahy, a ak si to zákazník želá, aj jeho nahlásené incidenty a údržby, na pokyn zákazníka; sú to vlastní poskytovatelia zákazníka. HYPHA v týchto nástrojoch na správu tiketov tiež znova načítava stav a priradenú osobu tiketov, ktoré otvoril. Rovnako cloudové konektory čítajú účty, ktoré zákazník určí, zo svojich vlastných agentov.

S33D môže sprístupniť údaje orgánom, ktoré o ne žiadajú v zákonnom rámci.

## 5. Hostovanie a prenosy

Služba a jej údaje sú hostované na vlastnej infraštruktúre S33D vo Francúzsku. Jediné možné prenosy mimo Európskej únie sú prenosy spoločnosti Stripe, opísané vyššie, a tie, ktoré zákazník vyvolá voľbou kanála oznámení umiestneného mimo Únie.

## 6. Bezpečnosť

S33D šifruje komunikáciu (HTTPS), uchováva len odtlačok kľúčov API, zapisuje každú zmenu do protokolu auditu, oddeľuje údaje podľa priestorov a uplatňuje opatrenia opísané na stránke [Bezpečnosť](/sk/docs/security/). Žiadne opatrenie neodstráni všetko riziko: S33D informuje zákazníka o každom porušení ochrany osobných údajov, ktoré sa ho týka, bez zbytočného odkladu.

## 7. Cookies a úložisko prehliadača

| Názov | Typ | Účel | Doba |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` na vlastnom serveri bez HTTPS) | cookie, nevyhnutné | prihlásenie do rozhrania | 7 dní |
| `__Host-hypha_oidc` (`hypha_oidc` bez HTTPS) | cookie, nevyhnutné | ochrana prihlásenia účtom S33D | 10 minút |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | miestne úložisko | zvolený jazyk, motív, ponuka a obnovovanie | kým ich nezmažete |
| `hypha_rum_sid` | úložisko relácie | meranie výkonu rozhrania | 30 minút nečinnosti a zatvorenie karty |
| `hypha_sid` | cookie, meranie návštevnosti (po vašom súhlase) | prepojenie stránok rozhrania, ktoré si prezeráte, s požiadavkami prijatými serverom | 30 minút nečinnosti |

Žiadne reklamné cookie ani cookie sociálnych sietí. Platobná stránka Stripe nastavuje vlastné cookies, ktoré sa riadia zásadami Stripe.

Skript RUM, ktorý zákazník umiestni na svoje vlastné weby, nastavuje cookie `hypha_sid`: náhodne vygenerovaný identifikátor relácie, mazaný po 30 minútach nečinnosti, ktorý znovu nachádzajú prístupové záznamy servera zákazníka (voľba `data-cookie="false"` toto cookie vypne). Zaznamenáva zobrazené stránky, kliknutia (názov prvku, nikdy zadanú hodnotu) a sieťové volania (adresa bez parametrov, stav, trvanie) a predvolene odstraňuje parametre adresy. SDK pre Android a iOS zaznamenávajú rovnaké údaje v aplikáciách zákazníka. Relácie zrekonštruované z prístupových záznamov nikdy neuchovávajú hodnotu cookie: iba odtlačok vypočítaný pomocou tajomstva vlastného danému priestoru. Zákazník svojich návštevníkov o tomto meraní informuje a tam, kde to zákon vyžaduje, získava ich súhlas. Keď zákazník odosiela protokoly prístupu svojich serverov, stránka návštevnosti počíta aj návštevy jeho webov a ich pôvod: odtlačok adresy a prehliadača, vypočítaný s tým istým tajomstvom, na to slúži najviac štyri dni, potom zostávajú iba denné čísla. S33D takto počíta aj návštevy hypha.s33d.fr.

## 8. Vaše práva

Máte právo na prístup, opravu, vymazanie, obmedzenie spracúvania a prenosnosť, právo namietať a právo stanoviť pokyny k osudu svojich údajov po svojej smrti. Napíšte na [contact@s33d.fr](mailto:contact@s33d.fr); odpovieme do jedného mesiaca. V prípade pochybností o vašej totožnosti môže byť požadovaný doklad totožnosti.

Pri monitorovacích údajoch sa najprv obráťte na zákazníka, ktorý HYPHA používa: je prevádzkovateľom. S33D každú žiadosť, ktorú dostane, odovzdá zákazníkovi.

Môžete podať sťažnosť úradu CNIL, francúzskemu úradu na ochranu osobných údajov (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), alebo na úrade svojej krajiny.

### Odstránenie účtu

Váš účet HYPHA je váš účet S33D. Odstránite ho v prehliadači alebo v aplikácii HYPHA (Nastavenia, „Odstrániť môj účet“):

1. otvorte [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) a prihláste sa;
2. potvrďte odstránenie.

Do 25 hodín HYPHA vymaže váš účet, vaše relácie v prehliadači a v aplikáciách, vaše zariadenia registrované na upozornenia, vaše kľúče API a každý priestor, ktorého ste boli jediným členom, aj s jeho údajmi. Zostávajú účtovné doklady, 10 rokov, bez obchodného mena, fakturačného e-mailu a IČ DPH, a riadky auditného denníka, najviac 13 mesiacov, bez vášho mena, IP adresy a prehliadača. Ak chcete vymazať časť svojich údajov bez odstránenia účtu, napíšte na [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Zmeny

Tieto zásady sa môžu meniť, najmä s novými funkciami. Dátum znenia je v hornej časti stránky; dôležité zmeny sa vlastníkom priestorov oznamujú e-mailom.
