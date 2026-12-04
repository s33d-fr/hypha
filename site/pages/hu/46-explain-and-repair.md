---
id: explain
path: /hu/docs/explain-and-repair/
title: Leállás magyarázata és javítás egy kattintással
nav: Magyarázat és javítás
section: Riasztás és beavatkozás
order: 46
updated: 2026-11-19
description: "Így magyarázza el a HYPHA a leállást a bizonyítékaival együtt, a te nyelveden, az S33D MI-modelljével, majd javasol egy megnevezett műveletet, amelyet egy kattintással jóváhagysz, és az ügynök lefuttat."
lead: A HYPHA megmondja, mi történik, mi a valószínű ok és a bizonyítékai, és mi a javítás. Ha a javítás ismert művelet, felajánlja; egy ember jóváhagyja, az ügynök lefuttatja.
---
{{video:4-alerte-expliquee}}

## Magyarázd el

A **Magyarázd el** gomb egy riasztáson (Problémák nézet, áttekintés, monitorok), egy gazdagép oldalán, egy naplósor részletein, egy nyomkövetésen és egy alkalmazáshibán található.

A HYPHA ilyenkor összegyűjti a munkaterületen belül az érintett objektumra vonatkozó adatokat:

- a gazdagép: rendszer, magok, memória, címkék, utolsó kapcsolatfelvétel;
- a monitor: lekérdezés, küszöbök, állapot, érték és az utolsó tíz változása;
- a gazdagép nem OK ellenőrzései;
- a naplói az utolsó 30 percből, a hibák elöl, az ismétlődő üzenetek csoportosítva;
- az eseményei az utolsó 24 órából;
- a metrikái az utolsó 30 percből, összegezve (CPU, memória, terhelés, lemezek, swap, hálózat);
- a legnagyobb erőforrásigényű folyamatai;
- nyomkövetésnél a hibás span-ek és a kritikus út.

A modell négy részben válaszol: **Mi történik**, **Valószínű ok** (a bizonyítékaival: egy naplósor, egy mért érték), **Javítás** (parancsok a gazdagép rendszeréhez), **Megelőzés**. Nem találhat ki semmit; ha a bizonyíték nem elég, azt mondja, és megnevezi, mit érdemes ellenőrizni. A panel megmutatja a használt modellt, az időtartamot és az elolvasott környezetet is.

### Hol fut a modell

- **Üzemeltetett szolgáltatás**: az S33D GPU-szervereken Franciaországban. A modellnek küldött adatok egyetlen harmadik félhez sem kerülnek.
- **Saját üzemeltetés**: a saját, Ollama-típusú modellszervereden (`HYPHA_LLM_URL`). Modellszerver nélkül a gomb nem jelenik meg.

Korlát: munkaterületenként óránként 60 magyarázat; a havi szám a csomagtól függ (lásd az [árak](/hu/pricing/) oldalt).

## Javítás egy kattintással

A HYPHA újra elolvassa a **Javítás** részt. Ha ismert műveletet talál benne (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), gombként felajánlja, például „A shop-worker.service újraindítása a web-01 gépen”, két feltétellel: a gazdagép ügynöke elfogadja ezt a műveletet, és az egység vagy szolgáltatás létezik a gazdagépen.

1. Egy kattintás megerősítést nyit: művelet, gazdagép, indok.
2. Ha rendszergazda vagy, a művelet ugyanabban a lépésben jön létre és kerül jóváhagyásra. Egyébként egy rendszergazda jóváhagyására vár a **Beállítások › Műveletek** alatt. Ha a szervezeted a szerzőtől eltérő személy jóváhagyását írja elő, a művelet mindig egy második rendszergazdára vár.
3. Az ügynök a vezérlőcsatornáján kapja meg, ellenőrzi, hogy engedélyezett-e, lefuttatja, majd visszaküldi a kilépési kódot és a kimenetet.
4. A követés élőben zajlik: függőben, elküldve, fut, sikeres vagy sikertelen. Az ügynök azonnal elküldi az egység állapotát.

A jóvá nem hagyott művelet egy óra után lejár; a jóváhagyott, de az ügynök által fel nem vett művelet 10 perc után lejár. Minden bekerül az [auditnaplóba](/hu/docs/accounts-and-roles/#audit-log).

## Jóváhagyás és aláírás

- **Egy ember, nem egy kulcs.** Egy művelet jóváhagyásához vagy elutasításához a felületen megnyitott munkamenet kell: az alkalmazáskulcsot, még a rendszergazda által létrehozottat is, elutasítja.
- **Négy szem.** **Beállítások › Műveletek › Jóváhagyás a szerzőtől eltérő személytől megkövetelése**: alapértelmezés szerint kikapcsolva (egy magányos rendszergazda egy kattintással javít); bekapcsolva a művelet szerzője nem hagyhatja jóvá.
- **Aláírás.** Minden jóváhagyott műveletet a szervezeted jóváhagyási kulcsával ír alá a rendszer. Az ügynök a rögzített kulccsal ellenőrzi az aláírást, és csak azt futtatja, ami alá van írva: az aláíratlan, a hibás aláírású vagy másik ügynöknek szánt műveletet elutasítja, az indok megadásával.

Rögzítsd a kulcsot minden ügynök konfigurációjában (ajánlott): `signing_key: "<public key in base64>"` az `actions` blokkban. A **Beállítások › Műveletek** alatt másolásra készen látható.

Ha nincs `signing_key`, az ügynök az első kulcsot rögzíti, amelyet a szerver közöl, és az állapotmappájában tartja (`actions_signing_key.json`). A rögzített kulcsú ügynök minden olyan műveletet elutasít, amelyet az a kulcs nem ír alá. Saját üzemeltetésnél az aláíráshoz `HYPHA_SECRET` kell: nélküle a műveletek aláíratlanul mennek ki, mint korábban.

## Mit fogad el az ügynök

A műveletek **alapértelmezés szerint ki vannak kapcsolva**. Minden gazdagépen te döntesz:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Nincs szabad parancs: csak megnevezett műveletek (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- A listán kívüli műveletet, a tiltott szolgáltatást és a lejárt műveletet az ügynök elutasítja, az indok megadásával.
- Az ügynök saját szolgáltatásához soha nem nyúl.
- A szkriptet a neve jelöli ki; az útvonala az ügynök konfigurációjából jön, soha nem a szerverről. Argumentumok nélkül fut, a kimenete 64 KiB-ra korlátozott.
- A szkript csak akkor fut le, ha a rendszergazdán kívül senki sem cserélheti le: Linuxon root tulajdonában van, és sem a fájl, sem a `/` felé haladva egyetlen mappa sem írható a csoport vagy mindenki számára; Windowson a fájl és a mappái csak a SYSTEM, az Administrators vagy a TrustedInstaller számára írhatók.
- Windowson a `deny_services` alapértelmezés szerint a `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` és `WinRM` szolgáltatást is tiltja, és a szabályok a szolgáltatás valódi nevére vonatkoznak, akkor is, ha a megjelenített nevén kérik.
- Konténerben a gazdagép szolgáltatásain végzett műveletek nem érhetők el.

Egy művelet kézzel is javasolható a javaslatűrlapon (művelet, egység vagy szkript, indok) vagy az [API](/hu/docs/api/) segítségével. Az előzmények és a függő műveletek a **Beállítások › Műveletek** alatt vannak.
