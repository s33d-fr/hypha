---
id: alerts
path: /cs/docs/alerts-and-channels/
title: Výstrahy, pohled Problémy a kanály oznámení
nav: Výstrahy a kanály
section: Výstrahy a akce
order: 41
updated: 2026-12-19
description: "Pohled Problémy v HYPHA, potvrzení, priority, eskalace, kanály oznámení (e-mail, push oznámení, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) a nástroje pro správu tiketů: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
lead: Jediný seznam toho, co je špatně, seřazený podle priority, a oznámení, která dorazí tam, kde tým pracuje.
---
## Pohled Problémy

Nahoře v postranním panelu **Problémy** uvádí každou skupinu monitorů prostoru, která není OK, seřazenou podle priority a poté stáří. Počet nepotvrzených problémů zůstává viditelný v postranním panelu.

Pro každý řádek: priorita, stav, monitor, skupina, hostitel, hodnota, doba trvání, potvrzení, poslední oznámení. Akce:

- **Potvrdit**, s komentářem: opakovaná oznámení a eskalace se zastaví; návrat do OK potvrzení zruší. Vícenásobný výběr potvrzuje hromadně.
- **Vysvětlit**: AI od S33D popíše pravděpodobnou příčinu (viz [Vysvětlení a oprava](/cs/docs/explain-and-repair/)).
- **Uvést do výpadku** (viz [Výpadky](/cs/docs/downtimes/)).
- **Otevřít incident**, předvyplněný monitorem, skupinou a jejich historií (viz [Incidenty](/cs/docs/incidents/)).

Filtry: priorita, stav, potvrzeno či nikoli, pozdrženo výpadkem nebo závislostí, volný text.

## Priority

| Priorita | Barva | Doporučené použití |
|---|---|---|
| P1 | červená | služba nefunguje pro zákazníky |
| P2 | oranžová | výpadek se zhoršuje nebo zasahuje funkci |
| P3 | žlutá | zhoršení k vyřešení během dne |
| P4 | modrá | k naplánování |
| P5 | šedá | informace |

## Kanály oznámení

**Nastavení › Kanály oznámení** (role Správce). Každý kanál má tlačítko **Odeslat test**.

| Kanál | Nastavení |
|---|---|
| E-mail | jedna nebo více adres; zpráva v prostém HTML se stavem, hodnotou, prahovou hodnotou, odkazem na monitor a na vysvětlení a posledními řádky záznamu hostitele |
| Push oznámení | všichni členové prostoru nebo vybraní členové; oznámení na telefonech a počítačích, které povolili, s odkazem na problém a jeho vysvětlení a tlačítkem **Potvrdit** (viz [Mobilní aplikace](/cs/docs/mobile-app/)) |
| Webhook | adresa a hlavičky; tělo JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adresa příchozího webhooku |
| Telegram | token bota a identifikátor chatu |
| ntfy | server, téma, volitelný token |
| PagerDuty | směrovací klíč (Events API v2): spuštění a poté vyřešení |
| Opsgenie | klíč API a region (EU nebo US): vytvoření a poté uzavření |
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | nástroje pro správu tiketů, připojené v Nastavení › Správa tiketů (viz níže) |

Každé odeslání má 10 sekund na úspěch a dva opakované pokusy. Tajné údaje kanálu (tokeny, klíče, hlavičky) se už nikdy nezobrazí.

Oznámení SMS, plánovaná pro tarify Pro a Entreprise (0,10 € bez DPH za kus), zatím nejsou otevřena.

### Nástroje pro správu tiketů

Nastavení › **Správa tiketů** připojí GLPI, ServiceNow, Jiru (Cloud nebo Data Center, včetně Jira Service Management), iTop, Znuny (nebo komunitní OTRS) a Redmine. HYPHA v nich otevírá tři druhy tiketů:

- **Problémy**: nástroj se přidá jako kanál k monitorům, které mají otevírat tikety. Jeden tiket na monitor a skupinu, dokud není vyřešen. Ve výchozím nastavení ho otevře jen výstraha; nastavení „Varování a výstraha“ přidá varování a chybějící data.
- **Nahlášené incidenty**: políčko **Incidenty** u nástroje v něm otevře tiket pro každý nahlášený incident (viz [Incidenty](/cs/docs/incidents/)), bez ohledu na jeho závažnost. Každá změna stavu do něj zapíše poznámku; vyřešení incidentu vyřeší tiket. Tikety incidentu se zobrazují na jeho stránce.
- **Údržby**: s políčkem údržeb se každá plánovaná údržba stane **změnou** (viz [Výpadky](/cs/docs/downtimes/)), s jejím časovým oknem. Úprava do ní zapíše poznámku; konec okna nebo smazání údržby změnu uzavře (ServiceNow a iTop: jen poznámka, uzavření změny zůstává na jejich procesu řízení změn). Údržba, která už při vytvoření skončila, neotevře nic; opakovaná údržba otevře jedinou změnu.

Název nese stabilní referenci (`[HYPHA-1a2b3c4d5e]`), zapsanou také do korelačního pole ServiceNow a jako štítek Jira. Další oznámení (připomenutí, eskalace, nestabilita, opakování) zapíší poznámku do otevřeného tiketu. Při obnovení HYPHA tiket vyřeší a poté ho znovu načte: řešení, které nástroj nepřijal, se zobrazí jako chyba.

**Průběžná kontrola**: každé dvě minuty HYPHA znovu načte každý otevřený tiket. Číslo, stav a přiřazená osoba se zobrazují u problému, u incidentu a v Nastavení › Správa tiketů. Tiket ručně uzavřený v nástroji nikdy neuzavře výstrahu; obnovení, které se nepodařilo předat, se při tomto načtení dožene.

Nic se neztratí, když je nástroj nedostupný: požadavek čeká ve frontě HYPHA a po dobu 24 hodin se opakuje po 1, 2, 5, 15, 30 a poté 60 minutách (nebo po prodlevě, kterou si nástroj vyžádá). Před každým vytvořením HYPHA hledá referenci v nástroji: odeslání přerušené po vytvoření převezme existující tiket místo otevření druhého. **Odeslat zkoušku** otevře tiket, zapíše do něj poznámku a hned ho vyřeší.

| Nástroj | Přístup | Co HYPHA dělá |
|---|---|---|
| GLPI | adresa REST API (`apirest.php`), token aplikace, token API uživatele (Preferences › Remote access keys), nejlépe servisní účet s profilem Technician | tiket (incident nebo požadavek), sledování, řešení (stav „Vyřešeno“); údržba jako změna, vyřešená na konci. Naléhavost podle priority monitoru. Volitelně: entita, kategorie ITIL, zdroj požadavku |
| ServiceNow | adresa instance, účet a heslo nebo klient OAuth; role itil | incident, pracovní poznámky, nastavitelný stav a kód řešení (prázdný kód: aktivní kód instance); údržba jako žádost o změnu (`change_request`, nastavitelný typ), poznámka na konci |
| Jira | adresa webu, token API (Cloud) nebo osobní přístupový token (Data Center), klíč projektu | tiket zvoleného typu (volitelné typy pro incidenty a údržby), komentáře, přechod do stavu dokončeno |
| iTop | adresa, účet s profilem „REST Services User“, organizace, tým a agent | uživatelský požadavek (nebo incident, nastavitelná třída), soukromý deník; při obnovení přiřazení týmu a agentovi (iTop nový požadavek nevyřeší) a poté vyřešení; údržba jako normální změna, poznámka na konci, uzavření ponecháno procesu řízení změn |
| Znuny | adresa končící na `/otrs`, agent a heslo, existující zákaznický uživatel, webová služba importovaná ze šablony GenericTicketConnectorREST | tiket ve zvolené frontě s interním článkem, poté interní články, nastavitelný stav uzavření („closed successful“); údržba jako tiket zvoleného typu. Opakovaná načtení probíhají přes relaci Znuny: heslo se nikdy neobjeví v adrese |
| Redmine | adresa, klíč API (zapnutá webová služba REST), projekt | úkol zvoleného trackeru, poznámky, uzavřený stav; údržba jako úkol s daty okna |

GLPI, iTop, Znuny a Redmine přijmou adresu http pro nástroj ve vaší síti; ServiceNow a Jira vyžadují https. Na nástroj v privátní síti se dosáhne, jen když prostor povoluje privátní cíle (vlastní hostování).

Ověřeno v prosinci 2026 proti Jira Cloud, vývojářské instanci ServiceNow (účet jen s rolí itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 a Redmine 6.1.7: u každého zkouška kanálu, nahlášený incident otevřený a poté vyřešený, údržba otevřená jako změna a poté uzavřená, přiřazení provedené v nástroji a znovu načtené. Jira: skutečná výstraha otevřela tiket do 30 sekund a tiket zavřený ručně byl znovu načten, aniž by se výstraha zavřela. ServiceNow: „Solution provided“ na této instanci už neexistuje; když pole zůstane prázdné, kód řešení se vezme z kódů, které instance přijímá.

## Eskalace

V možnostech monitoru: pokud skupina po prodlevě (například 15 minut) zůstane nikoli OK a nepotvrzená, HYPHA oznámí další kanály s jejich vlastní zprávou. Za sebou může následovat několik kroků.

## Plánované sestavy

**Nastavení › Sestavy** posílá e-mailem podle zvoleného plánu:

- **souhrn**: dostupnost hostitelů, výstrahy podle priority, nejhlučnější monitory, doba trvání problémů, SLO, incidenty, hostitelé, kteří se objevili nebo zmizeli, čekající bezpečnostní aktualizace, certifikáty k obnovení do 30 dní;
- **stav SLO**;
- **řídicí panel** vykreslený jako hodnoty a malé grafy.

Každá sestava má náhled a tlačítko pro okamžité odeslání.
