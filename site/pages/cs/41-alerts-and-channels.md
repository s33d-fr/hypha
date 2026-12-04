---
id: alerts
path: /cs/docs/alerts-and-channels/
title: Výstrahy, pohled Problémy a kanály oznámení
nav: Výstrahy a kanály
section: Výstrahy a akce
order: 41
updated: 2026-11-21
description: "Pohled Problémy v HYPHA, potvrzení, priority, eskalace a třináct kanálů oznámení: e-mail, push oznámení, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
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
| GLPI | adresa REST API, token aplikace a token API uživatele: tiket otevřený při výstraze, vyřešený při obnovení (viz níže) |

Každé odeslání má 10 sekund na úspěch a dva opakované pokusy. Tajné údaje kanálu (tokeny, klíče, hlavičky) se už nikdy nezobrazí.

Oznámení SMS, plánovaná pro tarify Pro a Entreprise (0,10 € bez DPH za kus), zatím nejsou otevřena.

### Kanál GLPI

Výstraha otevře tiket v [GLPI](https://glpi-project.org) přes jeho REST API (`apirest.php`); obnovení jej vyřeší.

- **Výstraha** (ALERT, WARN, bez dat): otevře se tiket s názvem tvořeným monitorem a skupinou, za nimiž následuje stabilní reference (`[HYPHA-1a2b3c4d5e]`); jeho naléhavost odpovídá prioritě monitoru (P1 velmi vysoká až P5 velmi nízká). Dokud tento tiket není vyřešen, připomenutí, eskalace a zhoršení k němu přidávají **sledování** místo otevření dalšího tiketu.
- **Obnovení**: sledování „obnoveno“, poté **řešení**: tiket se změní na „Vyřešeno“ (uzavření zůstává na GLPI a jeho schvalovacím pravidle).
- **Odeslat test**: tiket otevřený a hned poté vyřešený.

Nastavení: adresa (`https://your-glpi/apirest.php` nebo adresa GLPI, doplněná automaticky), **token aplikace** (Setup › General › API: zapněte REST API, poté klient API s jeho tokenem) a **token API uživatele** (Preferences › Remote access keys), nejlépe servisní účet s profilem Technician (oprávněný vytvářet tikety a přidávat sledování a řešení). Volitelné: typ (incident nebo požadavek), entita, kategorie ITIL, zdroj požadavku (číselné identifikátory GLPI). K API se přistupuje pouze pomocí tokenů: žádné přihlašovací jméno ani heslo. Pro každé odeslání se relace otevře a poté zavře. Na GLPI v privátní síti se dosáhne, jen když prostor povoluje privátní cíle (vlastní hostování).

Vyzkoušeno proti GLPI 12.0.2 (oficiální obraz, MariaDB 11.4): tiket otevřený s naléhavostí „velmi vysoká“ pro monitor P1, sledování přidané připomenutím, sledování a řešení při obnovení (stav „Vyřešeno“), test kanálu, odmítnutý token (chyba `ERROR_GLPI_LOGIN_USER_TOKEN` zobrazená tak, jak je).

## Eskalace

V možnostech monitoru: pokud skupina po prodlevě (například 15 minut) zůstane nikoli OK a nepotvrzená, HYPHA oznámí další kanály s jejich vlastní zprávou. Za sebou může následovat několik kroků.

## Plánované sestavy

**Nastavení › Sestavy** posílá e-mailem podle zvoleného plánu:

- **souhrn**: dostupnost hostitelů, výstrahy podle priority, nejhlučnější monitory, doba trvání problémů, SLO, incidenty, hostitelé, kteří se objevili nebo zmizeli, čekající bezpečnostní aktualizace, certifikáty k obnovení do 30 dní;
- **stav SLO**;
- **řídicí panel** vykreslený jako hodnoty a malé grafy.

Každá sestava má náhled a tlačítko pro okamžité odeslání.
