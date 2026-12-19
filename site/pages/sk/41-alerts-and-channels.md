---
id: alerts
path: /sk/docs/alerts-and-channels/
title: Výstrahy, pohľad Problémy a kanály oznámení
nav: Výstrahy a kanály
section: Výstrahy a akcie
order: 41
updated: 2026-12-19
description: "Pohľad Problémy v HYPHA, potvrdenie, priority, eskalácie, kanály oznámení (e-mail, push oznámenia, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) a nástroje na správu tiketov: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | nástroje na správu tiketov, pripojené v Nastavenia › Správa tiketov (pozrite nižšie) |

Každé odoslanie má 10 sekúnd na úspech a dva opakované pokusy. Tajné údaje kanála (tokeny, kľúče, hlavičky) sa už nikdy nezobrazia.

Oznámenia SMS, plánované pre plány Pro a Entreprise (0,10 € bez DPH za kus), zatiaľ nie sú otvorené.

### Nástroje na správu tiketov

Nastavenia › **Správa tiketov** pripojí GLPI, ServiceNow, Jiru (Cloud alebo Data Center, vrátane Jira Service Management), iTop, Znuny (alebo komunitné OTRS) a Redmine. HYPHA v nich otvára tri druhy tiketov:

- **Problémy**: nástroj sa pridá ako kanál k monitorom, ktoré majú otvárať tikety. Jeden tiket na monitor a skupinu, kým nie je vyriešený. Predvolene ho otvorí iba výstraha; nastavenie „Upozornenie a výstraha“ pridá upozornenia a chýbajúce údaje.
- **Nahlásené incidenty**: políčko **Incidenty** pri nástroji v ňom otvorí tiket pre každý nahlásený incident (pozrite [Incidenty](/sk/docs/incidents/)), bez ohľadu na jeho závažnosť. Každá zmena stavu doň zapíše poznámku; vyriešenie incidentu vyrieši tiket. Tikety incidentu sa zobrazujú na jeho stránke.
- **Údržby**: s políčkom údržieb sa každá plánovaná údržba stane **zmenou** (pozrite [Výpadky](/sk/docs/downtimes/)), s jej časovým oknom. Úprava doň zapíše poznámku; koniec okna alebo vymazanie údržby zmenu uzavrie (ServiceNow a iTop: iba poznámka, uzavretie zmeny zostáva na ich procese riadenia zmien). Údržba, ktorá sa pri vytvorení už skončila, neotvorí nič; opakovaná údržba otvorí jedinú zmenu.

Názov nesie stabilnú referenciu (`[HYPHA-1a2b3c4d5e]`), zapísanú aj do korelačného poľa ServiceNow a ako štítok Jira. Ďalšie oznámenia (pripomenutie, eskalácia, nestabilita, opakovanie) zapíšu poznámku do otvoreného tiketu. Pri obnovení HYPHA tiket vyrieši a potom ho znova načíta: riešenie, ktoré nástroj neprijal, sa zobrazí ako chyba.

**Priebežná kontrola**: každé dve minúty HYPHA znova načíta každý otvorený tiket. Číslo, stav a priradená osoba sa zobrazujú pri probléme, pri incidente a v Nastavenia › Správa tiketov. Tiket ručne uzavretý v nástroji nikdy neuzavrie výstrahu; obnovenie, ktoré sa nepodarilo odovzdať, sa pri tomto načítaní dobehne.

Nič sa nestratí, keď je nástroj nedostupný: požiadavka čaká vo fronte HYPHA a počas 24 hodín sa opakuje po 1, 2, 5, 15, 30 a potom 60 minútach (alebo po prestávke, ktorú si nástroj vyžiada). Pred každým vytvorením HYPHA hľadá referenciu v nástroji: odoslanie prerušené po vytvorení prevezme existujúci tiket namiesto otvorenia druhého. **Odoslať skúšku** otvorí tiket, zapíše doň poznámku a hneď ho vyrieši.

| Nástroj | Prístup | Čo HYPHA robí |
|---|---|---|
| GLPI | adresa REST API (`apirest.php`), token aplikácie, token API používateľa (Preferences › Remote access keys), najlepšie servisný účet s profilom Technician | tiket (incident alebo požiadavka), sledovania, riešenie (stav „Vyriešené“); údržba ako zmena, vyriešená na konci. Naliehavosť podľa priority monitora. Voliteľne: entita, kategória ITIL, zdroj požiadavky |
| ServiceNow | adresa inštancie, účet a heslo alebo klient OAuth; rola itil | incident, pracovné poznámky, nastaviteľný stav a kód riešenia (prázdny kód: aktívny kód inštancie); údržba ako žiadosť o zmenu (`change_request`, nastaviteľný typ), poznámka na konci |
| Jira | adresa webu, token API (Cloud) alebo osobný prístupový token (Data Center), kľúč projektu | tiket zvoleného typu (voliteľné typy pre incidenty a údržby), komentáre, prechod do stavu dokončené |
| iTop | adresa, účet s profilom „REST Services User“, organizácia, tím a agent | používateľská požiadavka (alebo incident, nastaviteľná trieda), súkromný denník; pri obnovení priradenie tímu a agentovi (iTop novú požiadavku nevyrieši) a potom vyriešenie; údržba ako normálna zmena, poznámka na konci, uzavretie ponechané procesu riadenia zmien |
| Znuny | adresa končiaca na `/otrs`, agent a heslo, existujúci zákaznícky používateľ, webová služba importovaná zo šablóny GenericTicketConnectorREST | tiket vo zvolenom fronte s interným článkom, potom interné články, nastaviteľný stav uzavretia („closed successful“); údržba ako tiket zvoleného typu. Opakované načítania prebiehajú cez reláciu Znuny: heslo sa nikdy neobjaví v adrese |
| Redmine | adresa, kľúč API (zapnutá webová služba REST), projekt | úloha zvoleného trackera, poznámky, uzavretý stav; údržba ako úloha s dátumami okna |

GLPI, iTop, Znuny a Redmine prijmú adresu http pre nástroj vo vašej sieti; ServiceNow a Jira vyžadujú https. Na nástroj v privátnej sieti sa dosiahne, iba keď priestor povoľuje privátne ciele (vlastné hostovanie).

Overené v decembri 2026 proti Jira Cloud, vývojárskej inštancii ServiceNow (účet iba s rolou itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 a Redmine 6.1.7: pri každom skúška kanála, nahlásený incident otvorený a potom vyriešený, údržba otvorená ako zmena a potom uzavretá, priradenie urobené v nástroji a znova načítané. Jira: skutočná výstraha otvorila tiket do 30 sekúnd a tiket zatvorený ručne bol znova načítaný bez zatvorenia výstrahy. ServiceNow: „Solution provided“ na tejto inštancii už neexistuje; keď pole zostane prázdne, kód riešenia sa vezme z kódov, ktoré inštancia prijíma.

## Eskalácie

V možnostiach monitora: ak skupina po prestávke (napríklad 15 minút) zostane nie OK a nepotvrdená, HYPHA oznámi ďalšie kanály s ich vlastnou správou. Za sebou môže nasledovať niekoľko krokov.

## Plánované zostavy

**Nastavenia › Zostavy** posiela e-mailom podľa zvoleného plánu:

- **súhrn**: dostupnosť hostiteľov, výstrahy podľa priority, najhlučnejšie monitory, doba trvania problémov, SLO, incidenty, hostitelia, ktorí sa objavili alebo zmizli, čakajúce bezpečnostné aktualizácie, certifikáty na obnovenie do 30 dní;
- **stav SLO**;
- **prístrojový panel** vykreslený ako hodnoty a malé grafy.

Každá zostava má náhľad a tlačidlo na okamžité odoslanie.
