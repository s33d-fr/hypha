---
id: mobile
path: /cs/docs/mobile-app/
title: "HYPHA v telefonu: instalovatelná aplikace a push oznámení"
nav: Mobilní aplikace
section: Výstrahy a akce
order: 47
updated: 2026-12-30
description: "Nainstalujte si HYPHA jako aplikaci na Androidu, iPhonu (iOS 16.4 nebo novější) nebo počítači, povolte push oznámení, přijměte výstrahu, přečtěte si příčinu a potvrďte přímo z oznámení."
lead: Pohotovostní aplikace, z obchodů nebo přímo z prohlížeče. HYPHA se instaluje z prohlížeče, zvoní v telefonu, otevře problém s vysvětlením jeho příčiny a potvrdí se jedním klepnutím.
---
## Z App Store nebo Google Play

Aplikace HYPHA je v [App Store](https://apps.apple.com/app/id6844237104) (iPhone) a na [Google Play](https://play.google.com/store/apps/details?id=fr.s33d.hypha) (Android). Ukazuje problémy, jejich příčinu a hostitele, potvrzuje upozornění a přijímá oznámení šifrovaná jen pro váš telefon. Od verze 1.1 karta **Prozkoumat** otevírá ostatní stránky vaší HYPHA: metriky, záznamy, monitory, incidenty, řídicí panely a nastavení.

Při prvním spuštění ponechte hypha.s33d.fr, nebo klepněte na **Jiný server** a zadejte adresu vlastního serveru, a přihlaste se. Zbytek této stránky popisuje instalaci z prohlížeče.

## Instalace HYPHA

Rozhraní HYPHA se instaluje jako aplikace: ikona na domovské obrazovce, vlastní okno, otevření rovnou na **Problémy**, zkratky na Problémy a Incidenty (dlouhé stisknutí ikony, na Androidu a na počítačích).

### Android

1. Otevřete https://hypha.s33d.fr v Chromu (nebo v Edge, Samsung Internet) a přihlaste se.
2. Nabídka **⋮** › **Nainstalovat aplikaci** (podle verze: **Přidat na plochu**). Tlačítko **Nainstalovat HYPHA** v **Nastavení › Profil** dělá totéž, když ho prohlížeč nabízí.
3. Otevřete HYPHA z její ikony.

### iPhone a iPad (iOS 16.4 nebo novější)

Na iPhonu a iPadu oznámení fungují jen v aplikaci přidané na domovskou obrazovku, ne na kartě Safari.

1. Otevřete https://hypha.s33d.fr v **Safari**.
2. Tlačítko **Sdílet** › **Přidat na plochu** › **Přidat**.
3. Otevřete HYPHA z nové ikony, přihlaste se a poté povolte oznámení (viz níže).

### Počítač

V Chromu nebo Edge se ikona instalace zobrazí na konci adresního řádku (nebo nabídka › **Nainstalovat HYPHA**). Firefox a Safari na počítači přijímají push oznámení také na kartě, bez instalace.

## Povolení oznámení na zařízení

V **Nastavení › Profil**, v bloku **Push oznámení na tomto zařízení**:

1. **Povolit oznámení na tomto zařízení**: prohlížeč požádá o oprávnění; potvrďte je.
2. **Odeslat test**: během několika sekund dorazí zkušební oznámení HYPHA.

**Moje zařízení** uvádí zařízení přihlášená k odběru pro váš účet (poslední úspěšné odeslání, poslední chyba); **Odebrat** odběr zařízení zruší. Nejvýše deset zařízení na osobu. Zařízení patří osobě, ne prostoru: přijímá kanály každého prostoru, který tuto osobu uvádí. **Odhlášení** z HYPHA zruší odběr zařízení, aby sdílené zařízení už nepřijímalo vaše výstrahy.

Pokud byla oznámení jednou odmítnuta, prohlížeč se znovu neptá: povolte je v nastavení webu (zámek v adresním řádku, nebo v telefonu Nastavení › Oznámení) a poté se vraťte do svého profilu.

## Kanál „Push oznámení“

Správce kanál vytvoří v **Nastavení › Kanály oznámení** › **Nový kanál**, typ **Push oznámení**:

- **Všichni členové prostoru**, nebo **Vybraní členové**;
- každý příjemce přijímá na zařízeních, která povolil; člen odebraný z prostoru už nedostane nic;
- kanál připojte k monitorům (nebo eskalacím) jako každý jiný kanál; **Odeslat test** vám řekne, na kolik zařízení test šel.

## Oznámení

- **Název**: stav, priorita a monitor, například výstraha, P1 a monitor zaplněného disku; opakované oznámení, eskalace nebo kolísající monitor to uvedou na prvním místě.
- **Text**: hostitel a zpráva monitoru (nejvýše 400 znaků).
- **Klepnutí na oznámení** otevře HYPHA na **Problémy**, v prostoru daného problému, s **vysvětlením příčiny** od AI S33D (když je pro prostor zapnuto).
- **Potvrdit** (Android a počítače) potvrdí problém bez otevření aplikace, relací vašeho prohlížeče: do oznámení se nevkládá žádný token. Potřebujete v prostoru alespoň roli **Člen**. Pokud vaše relace vypršela, oznámení to uvede: otevřete HYPHA, přihlaste se znovu a potvrďte. iPhone a iPad u těchto oznámení tlačítka nezobrazují: klepněte na oznámení a potvrďte v **Problémech**.
- Návrat do OK nahradí oznámení o výstraze; opakované oznámení zařízení znovu rozezvučí.

## Soukromí a omezení

- Zpráva je pro zařízení zašifrována (RFC 8291), než odejde: push služba prohlížeče (Google pro Chrome a Android, Apple, Mozilla, Microsoft) ji přenáší, aniž by ji mohla přečíst.
- Push služba uchovává zprávu 24 hodin, dokud je zařízení offline. Pokud se v tuto dobu stane výstraha i její obnovení, doručí se jen poslední stav.
- Na Androidu vyžaduje spolehlivá pohotovost, aby šetření baterie prohlížeč nebrzdilo (Nastavení › Aplikace › Chrome › Baterie › Bez omezení).
- Bez sítě aplikace zobrazí stránku o tom, že HYPHA je offline; v zařízení neuchovává žádná data, jen soubory rozhraní, obnovované při každé aktualizaci HYPHA.

## Vlastní hostování

Push oznámení potřebují klíč VAPID specifický pro váš server:

```bash
docker compose exec api python -m hypha vapid-key
```

Vypsaný řádek (`HYPHA_VAPID_PRIVATE_KEY=…`) přidejte do souboru `.env` a poté spusťte `docker compose up -d`. Změna tohoto klíče donutí všechny uživatele znovu povolit oznámení na svých zařízeních. `HYPHA_VAPID_SUBJECT` (volitelné) sděluje push službám kontakt provozovatele (`mailto:` nebo `https:`); ve výchozím stavu veřejnou adresu HYPHA.

Rozhraní musí být poskytováno přes HTTPS s certifikátem, kterému zařízení důvěřují (certifikát podepsaný sám sebou službě service worker zabrání), a server musí dosáhnout na push služby prohlížečů přes HTTPS (`fcm.googleapis.com`, `web.push.apple.com`, `updates.push.services.mozilla.com`, `*.notify.windows.com`).
