---
id: alerts
path: /hu/docs/alerts-and-channels/
title: Riasztások, Problémák nézet és értesítési csatornák
nav: Riasztások és csatornák
section: Riasztás és beavatkozás
order: 41
updated: 2026-11-21
description: "A HYPHA Problémák nézete, a nyugtázás, a prioritások, az eszkalációk és a tizenhárom értesítési csatorna: e-mail, push-értesítések, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: Egyetlen lista arról, ami nincs rendben, prioritás szerint rendezve, és értesítések, amelyek oda jutnak el, ahol a csapat dolgozik.
---
## A Problémák nézet

Az oldalsáv tetején a **Problémák** felsorolja a munkaterület minden nem OK monitorcsoportját, prioritás, majd életkor szerint rendezve. A nyugtázatlan problémák száma látható marad az oldalsávban.

Soronként: prioritás, állapot, monitor, csoport, gazdagép, érték, futó időtartam, nyugtázás, utolsó értesítés. Műveletek:

- **Nyugtázás**, megjegyzéssel: az újraértesítések és az eszkalációk leállnak; az OK-hoz való visszatérés törli a nyugtázást. Többszörös kijelöléssel tömegesen nyugtázhatsz.
- **Magyarázd el**: az S33D MI-je leírja a valószínű okot (lásd: [Magyarázat és javítás](/hu/docs/explain-and-repair/)).
- **Leállásba helyezés** (lásd: [Leállások](/hu/docs/downtimes/)).
- **Incidens megnyitása**, előtöltve a monitorral, a csoporttal és az előzményeikkel (lásd: [Incidensek](/hu/docs/incidents/)).

Szűrők: prioritás, állapot, nyugtázott vagy nem, leállás vagy függőség által visszatartott, szabad szöveg.

## Prioritások

| Prioritás | Szín | Javasolt használat |
|---|---|---|
| P1 | piros | a szolgáltatás nem elérhető az ügyfeleknek |
| P2 | narancs | romló kiesés vagy egy funkciót érintő kiesés |
| P3 | sárga | a napon belül kezelendő romlás |
| P4 | kék | ütemezendő |
| P5 | szürke | tájékoztatás |

## Értesítési csatornák

**Beállítások › Értesítési csatornák** (rendszergazda szerep). Minden csatornának van **Teszt küldése** gombja.

| Csatorna | Beállítások |
|---|---|
| E-mail | egy vagy több cím; egyszerű HTML-üzenet az állapottal, értékkel, küszöbbel, a monitorra és a magyarázatra mutató hivatkozással, valamint a gazdagép utolsó naplósoraival |
| Push-értesítések | a munkaterület összes tagja vagy kiválasztott tagok; értesítés az általuk engedélyezett telefonokon és számítógépeken, a problémára és a magyarázatára mutató hivatkozással, valamint egy **Nyugtázás** gombbal (lásd: [Mobilalkalmazás](/hu/docs/mobile-app/)) |
| Webhook | cím és fejlécek; JSON-törzs: `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | bejövő webhook címe |
| Telegram | botkulcs (token) és csevegőazonosító |
| ntfy | szerver, téma, opcionális token |
| PagerDuty | útválasztási kulcs (Events API v2): indítás, majd feloldás |
| Opsgenie | API-kulcs és régió (EU vagy US): létrehozás, majd lezárás |
| GLPI | REST API-cím, alkalmazás-token és egy felhasználó API-tokenje: jegy nyílik riasztáskor, megoldódik helyreálláskor (lásd alább) |

Minden küldésnek 10 másodperce van a sikerre, és két újrapróbálkozása. A csatorna titkai (tokenek, kulcsok, fejlécek) soha többé nem jelennek meg.

Az SMS-értesítések, amelyeket a Pro és az Entreprise csomagokhoz terveztünk (egyenként 0,10 € + ÁFA), még nem nyíltak meg.

### GLPI-csatorna

Egy riasztás jegyet nyit a [GLPI](https://glpi-project.org) rendszerben a REST API-ján (`apirest.php`) keresztül; a helyreállás megoldja azt.

- **Riasztás** (ALERT, WARN, nincs adat): jegy nyílik, a címe a monitor és a csoport, majd egy stabil hivatkozás (`[HYPHA-1a2b3c4d5e]`); a sürgőssége a monitor prioritását követi (P1 very high-tól P5 very low-ig). Amíg a jegy nincs megoldva, az emlékeztetők, az eszkalációk és a romlás **nyomon követési bejegyzést** adnak hozzá, ahelyett hogy másik jegyet nyitnának.
- **Helyreállás**: egy „helyreállt” nyomon követési bejegyzés, majd egy **megoldás**: a jegy „Solved” állapotú lesz (a lezárás a GLPI-nál és a jóváhagyási szabályánál marad).
- **Teszt küldése**: egy jegy nyílik, majd azonnal megoldódik.

Beállítások: a cím (`https://your-glpi/apirest.php`, vagy a GLPI címe, automatikusan kiegészítve), az **alkalmazás-token** (Setup › General › API: a REST API bekapcsolása, majd egy API-kliens a tokenjével) és egy **felhasználó API-tokenje** (Preferences › Remote access keys), lehetőleg egy szolgáltatásfiók Technician profillal (jegyet létrehozhat, nyomon követési bejegyzést és megoldást adhat hozzá). Opcionális: típus (incident vagy request), entitás, ITIL-kategória, kérés forrása (GLPI numerikus azonosítók). Az API-t kizárólag tokenekkel éri el a rendszer: nincs bejelentkezés és jelszó. Minden küldéshez egy munkamenet nyílik, majd záródik. A privát hálózaton lévő GLPI-t csak akkor éri el a rendszer, ha a munkaterület engedélyezi a privát célpontokat (saját üzemeltetés).

Tesztelve a GLPI 12.0.2-vel (hivatalos image, MariaDB 11.4): jegy nyílt „very high” sürgősséggel egy P1 monitorhoz, az emlékeztető nyomon követési bejegyzést adott hozzá, nyomon követési bejegyzés és megoldás helyreálláskor („Solved” állapot), csatornateszt, elutasított token (az `ERROR_GLPI_LOGIN_USER_TOKEN` hiba változtatás nélkül megjelenítve).

## Eszkalációk

Egy monitor beállításaiban: ha egy csoport egy késleltetés után (például 15 perc) még nem OK és nincs nyugtázva, a HYPHA más csatornákat értesít, azok saját üzenetével. Több lépés követheti egymást.

## Ütemezett jelentések

A **Beállítások › Jelentések** e-mailben küld, a választott ütemezés szerint:

- egy **összefoglalót**: gazdagépek elérhetősége, riasztások prioritás szerint, a leghangosabb monitorok, a probléma időtartama, SLO-k, incidensek, megjelent vagy eltűnt gazdagépek, függőben lévő biztonsági frissítések, 30 napon belül megújítandó tanúsítványok;
- az **SLO-állapotot**;
- egy **irányítópultot**, értékekként és kis grafikonokként megjelenítve.

Minden jelentésnek van előnézete és azonnali küldés gombja.
