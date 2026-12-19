---
id: alerts
path: /hu/docs/alerts-and-channels/
title: Riasztások, Problémák nézet és értesítési csatornák
nav: Riasztások és csatornák
section: Riasztás és beavatkozás
order: 41
updated: 2026-12-19
description: "A HYPHA Problémák nézete, a nyugtázás, a prioritások, az eszkalációk, az értesítési csatornák (e-mail, push-értesítések, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) és a jegykezelő eszközök: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | jegykezelő eszközök, csatlakoztatásuk: Beállítások › Jegykezelés (lásd alább) |

Minden küldésnek 10 másodperce van a sikerre, és két újrapróbálkozása. A csatorna titkai (tokenek, kulcsok, fejlécek) soha többé nem jelennek meg.

Az SMS-értesítések, amelyeket a Pro és az Entreprise csomagokhoz terveztünk (egyenként 0,10 € + ÁFA), még nem nyíltak meg.

### Jegykezelő eszközök

A Beállítások › **Jegykezelés** csatlakoztatja a GLPI-t, a ServiceNow-t, a Jirát (Cloud vagy Data Center, a Jira Service Managementtel együtt), az iTopot, a Znunyt (vagy a közösségi OTRS-t) és a Redmine-t. A HYPHA háromféle jegyet nyit bennük:

- **Problémák**: az eszközt csatornaként kell hozzáadni azokhoz a monitorokhoz, amelyeknek jegyet kell nyitniuk. Monitoronként és csoportonként egy jegy, amíg nincs megoldva. Alapértelmezés szerint csak riasztás nyit jegyet; a „Figyelmeztetés és riasztás” beállítás a figyelmeztetéseket és a hiányzó adatokat is hozzáveszi.
- **Bejelentett incidensek**: egy eszköz **Incidensek** jelölőnégyzete minden bejelentett incidenshez jegyet nyit benne (lásd: [Incidensek](/hu/docs/incidents/)), súlyosságtól függetlenül. Minden állapotváltozás jegyzetet ír bele; az incidens megoldása megoldja a jegyet. Egy incidens jegyei az incidens oldalán jelennek meg.
- **Karbantartások**: a karbantartások jelölőnégyzetével minden ütemezett karbantartásból **változás** lesz (lásd: [Leállások](/hu/docs/downtimes/)), az időablakával együtt. Egy módosítás jegyzetet ír bele; az ablak vége vagy a karbantartás törlése lezárja (ServiceNow és iTop: csak jegyzet, a változás lezárása a változáskezelési folyamatukra marad). A létrehozásakor már véget ért karbantartás semmit sem nyit; az ismétlődő karbantartás egyetlen változást nyit.

A cím stabil hivatkozást hordoz (`[HYPHA-1a2b3c4d5e]`), amely a ServiceNow korrelációs mezőjébe és Jira-címkeként is bekerül. A további értesítések (emlékeztető, eszkaláció, instabilitás, ismétlés) jegyzetet írnak a nyitott jegybe. Helyreálláskor a HYPHA megoldja a jegyet, majd újraolvassa: az eszköz által nem alkalmazott megoldás hibaként jelenik meg.

**Követés**: a HYPHA kétpercenként újraolvas minden nyitott jegyet. A szám, az állapot és a felelős személy megjelenik a problémán, az incidensen és a Beállítások › Jegykezelés oldalon. Az eszközben kézzel lezárt jegy soha nem zárja le a riasztást; az a helyreállás, amelyet nem sikerült továbbítani, ennél az újraolvasásnál pótlódik.

Semmi sem vész el, ha az eszköz nem érhető el: a kérés a HYPHA sorában vár, és 24 órán át újrapróbálkozik 1, 2, 5, 15, 30, majd 60 perc után (vagy az eszköz által kért késleltetés után). Minden létrehozás előtt a HYPHA megkeresi a hivatkozást az eszközben: a létrehozás után megszakadt küldés a meglévő jegyet veszi át, ahelyett hogy egy másodikat nyitna. A **Próbaküldés** jegyet nyit, jegyzetet ír bele, és azonnal megoldja.

| Eszköz | Hozzáférés | Mit tesz a HYPHA |
|---|---|---|
| GLPI | REST API-cím (`apirest.php`), alkalmazás-token, egy felhasználó API-tokenje (Preferences › Remote access keys), lehetőleg egy szolgáltatásfiók Technician profillal | jegy (incidens vagy kérés), nyomon követési bejegyzések, megoldás („Solved” állapot); karbantartás változásként, a végén megoldva. Sürgősség a monitor prioritása szerint. Nem kötelező: entitás, ITIL-kategória, kérés forrása |
| ServiceNow | a példány címe, fiók és jelszó vagy OAuth-kliens; itil szerepkör | incidens, munkajegyzetek, beállítható megoldási állapot és kód (üres kód: a példány egy aktív kódja); karbantartás változási kérelemként (`change_request`, beállítható típus), jegyzet a végén |
| Jira | a webhely címe, API-token (Cloud) vagy személyes hozzáférési token (Data Center), projektkulcs | a választott típusú jegy (nem kötelező típusok incidensekhez és karbantartásokhoz), megjegyzések, átmenet kész állapotba |
| iTop | cím, „REST Services User” profilú fiók, szervezet, csapat és ügyintéző | felhasználói kérés (vagy incidens, beállítható osztály), privát napló; helyreálláskor hozzárendelés a csapathoz és az ügyintézőhöz (az iTop nem old meg új kérést), majd megoldás; karbantartás normál változásként, jegyzet a végén, a lezárás a változáskezelési folyamatra marad |
| Znuny | `/otrs` végű cím, ügyintéző és jelszó, meglévő ügyfélfelhasználó, a GenericTicketConnectorREST sablonból importált webszolgáltatás | jegy a választott sorban egy belső cikkel, utána belső cikkek, beállítható lezárási állapot („closed successful”); karbantartás a választott típusú jegyként. Az újraolvasások Znuny-munkameneten keresztül történnek: a jelszó soha nem jelenik meg címben |
| Redmine | cím, API-kulcs (bekapcsolt REST webszolgáltatás), projekt | a választott tracker feladata, megjegyzések, lezárt állapot; karbantartás az ablak dátumaival ellátott feladatként |

A GLPI, az iTop, a Znuny és a Redmine http-címet is elfogad egy saját hálózaton lévő eszközhöz; a ServiceNow és a Jira https-t követel meg. A privát hálózaton lévő eszközt csak akkor éri el a rendszer, ha a munkaterület engedélyezi a privát célpontokat (saját üzemeltetés).

2026 decemberében kipróbálva a Jira Cloud, egy ServiceNow fejlesztői példány (csak itil szerepkörű fiókkal), a GLPI 12.0.3, az iTop 3.2.2, a Znuny 7.3.8 és a Redmine 6.1.7 ellen: mindegyiknél a csatorna próbája, bejelentett incidens megnyitva, majd megoldva, karbantartás változásként megnyitva, majd lezárva, az eszközben végzett, majd újraolvasott hozzárendelés. Jira: egy valódi riasztás 30 másodperc alatt jegyet nyitott, a kézzel lezárt jegyet pedig újraolvasta a HYPHA a riasztás lezárása nélkül. ServiceNow: a „Solution provided” ezen a példányon már nem létezik; ha a mező üresen marad, a megoldási kód a példány által elfogadott kódok közül kerül ki.

## Eszkalációk

Egy monitor beállításaiban: ha egy csoport egy késleltetés után (például 15 perc) még nem OK és nincs nyugtázva, a HYPHA más csatornákat értesít, azok saját üzenetével. Több lépés követheti egymást.

## Ütemezett jelentések

A **Beállítások › Jelentések** e-mailben küld, a választott ütemezés szerint:

- egy **összefoglalót**: gazdagépek elérhetősége, riasztások prioritás szerint, a leghangosabb monitorok, a probléma időtartama, SLO-k, incidensek, megjelent vagy eltűnt gazdagépek, függőben lévő biztonsági frissítések, 30 napon belül megújítandó tanúsítványok;
- az **SLO-állapotot**;
- egy **irányítópultot**, értékekként és kis grafikonokként megjelenítve.

Minden jelentésnek van előnézete és azonnali küldés gombja.
