---
id: alerts
path: /sk/docs/alerts-and-channels/
title: Výstrahy, pohľad Problémy a kanály oznámení
nav: Výstrahy a kanály
section: Výstrahy a akcie
order: 41
updated: 2026-11-21
description: "Pohľad Problémy v HYPHA, potvrdenie, priority, eskalácie a trinásť kanálov oznámení: e-mail, push oznámenia, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Jediný zoznam toho, čo je zle, zoradený podľa priority, a oznámenia, ktoré dorazia tam, kde tím pracuje.
---
## Pohľad Problémy

Hore v bočnom paneli **Problémy** uvádza každú skupinu monitorov priestoru, ktorá nie je OK, zoradenú podľa priority a potom veku. Počet nepotvrdených problémov zostáva viditeľný v bočnom paneli.

Pre každý riadok: priorita, stav, monitor, skupina, hostiteľ, hodnota, doba trvania, potvrdenie, posledné oznámenie. Akcie:

- **Potvrdiť**, s komentárom: opakované oznámenia a eskalácie sa zastavia; návrat do OK potvrdenie zruší. Viacnásobný výber potvrdzuje hromadne.
- **Vysvetliť**: AI od S33D popíše pravdepodobnú príčinu (pozrite [Vysvetlenie a oprava](/sk/docs/explain-and-repair/)).
- **Uviesť do výpadku** (pozrite [Výpadky](/sk/docs/downtimes/)).
- **Otvoriť incident**, predvyplnený monitorom, skupinou a ich históriou (pozrite [Incidenty](/sk/docs/incidents/)).

Filtre: priorita, stav, potvrdené či nie, pozdržané výpadkom alebo závislosťou, voľný text.

## Priority

| Priorita | Farba | Odporúčané použitie |
|---|---|---|
| P1 | červená | služba nefunguje pre zákazníkov |
| P2 | oranžová | výpadok sa zhoršuje alebo zasahuje funkciu |
| P3 | žltá | zhoršenie na vyriešenie počas dňa |
| P4 | modrá | na naplánovanie |
| P5 | sivá | informácia |

## Kanály oznámení

**Nastavenia › Kanály oznámení** (rola Správca). Každý kanál má tlačidlo **Odoslať test**.

| Kanál | Nastavenia |
|---|---|
| E-mail | jedna alebo viac adries; správa v čistom HTML so stavom, hodnotou, prahovou hodnotou, odkazom na monitor a na vysvetlenie a posledné riadky záznamu hostiteľa |
| Push oznámenia | všetci členovia priestoru alebo vybraní členovia; oznámenie na telefónoch a počítačoch, ktoré povolili, s odkazom na problém a jeho vysvetlenie a tlačidlom **Potvrdiť** (pozrite [Mobilná aplikácia](/sk/docs/mobile-app/)) |
| Webhook | adresa a hlavičky; telo JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adresa prichádzajúceho webhooku |
| Telegram | token bota a identifikátor chatu |
| ntfy | server, téma, voliteľný token |
| PagerDuty | smerovací kľúč (Events API v2): spustenie a potom vyriešenie |
| Opsgenie | kľúč API a región (EU alebo US): vytvorenie a potom uzavretie |
| GLPI | adresa REST API, token aplikácie a token API používateľa: tiket otvorený pri výstrahe, vyriešený pri obnovení (pozrite nižšie) |

Každé odoslanie má 10 sekúnd na úspech a dva opakované pokusy. Tajné údaje kanála (tokeny, kľúče, hlavičky) sa už nikdy nezobrazia.

Oznámenia SMS, plánované pre plány Pro a Entreprise (0,10 € bez DPH za kus), zatiaľ nie sú otvorené.

### Kanál GLPI

Výstraha otvorí tiket v [GLPI](https://glpi-project.org) cez jeho REST API (`apirest.php`); obnovenie ho vyrieši.

- **Výstraha** (ALERT, WARN, bez údajov): otvorí sa tiket s názvom tvoreným monitorom a skupinou, za ktorými nasleduje stabilná referencia (`[HYPHA-1a2b3c4d5e]`); jeho naliehavosť zodpovedá priorite monitora (P1 veľmi vysoká až P5 veľmi nízka). Kým tento tiket nie je vyriešený, pripomenutia, eskalácie a zhoršenia k nemu pridávajú **sledovanie** namiesto otvorenia ďalšieho tiketu.
- **Obnovenie**: sledovanie „obnovené“, potom **riešenie**: tiket sa zmení na „Vyriešené“ (uzavretie zostáva na GLPI a jeho schvaľovacom pravidle).
- **Odoslať test**: tiket otvorený a hneď potom vyriešený.

Nastavenia: adresa (`https://your-glpi/apirest.php` alebo adresa GLPI, doplnená automaticky), **token aplikácie** (Setup › General › API: zapnite REST API, potom klient API s jeho tokenom) a **token API používateľa** (Preferences › Remote access keys), najlepšie servisný účet s profilom Technician (oprávnený vytvárať tikety a pridávať sledovania a riešenia). Voliteľné: typ (incident alebo požiadavka), entita, kategória ITIL, zdroj požiadavky (číselné identifikátory GLPI). K API sa pristupuje iba pomocou tokenov: žiadne prihlasovacie meno ani heslo. Pre každé odoslanie sa relácia otvorí a potom zatvorí. Na GLPI v privátnej sieti sa dosiahne, iba keď priestor povoľuje privátne ciele (vlastné hostovanie).

Vyskúšané proti GLPI 12.0.2 (oficiálny obraz, MariaDB 11.4): tiket otvorený s naliehavosťou „veľmi vysoká“ pre monitor P1, sledovanie pridané pripomenutím, sledovanie a riešenie pri obnovení (stav „Vyriešené“), test kanála, odmietnutý token (chyba `ERROR_GLPI_LOGIN_USER_TOKEN` zobrazená tak, ako je).

## Eskalácie

V možnostiach monitora: ak skupina po prestávke (napríklad 15 minút) zostane nie OK a nepotvrdená, HYPHA oznámi ďalšie kanály s ich vlastnou správou. Za sebou môže nasledovať niekoľko krokov.

## Plánované zostavy

**Nastavenia › Zostavy** posiela e-mailom podľa zvoleného plánu:

- **súhrn**: dostupnosť hostiteľov, výstrahy podľa priority, najhlučnejšie monitory, doba trvania problémov, SLO, incidenty, hostitelia, ktorí sa objavili alebo zmizli, čakajúce bezpečnostné aktualizácie, certifikáty na obnovenie do 30 dní;
- **stav SLO**;
- **prístrojový panel** vykreslený ako hodnoty a malé grafy.

Každá zostava má náhľad a tlačidlo na okamžité odoslanie.
