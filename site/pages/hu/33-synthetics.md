---
id: synthetics
path: /hu/docs/synthetics/
title: Szintetikus tesztek
nav: Szintetikus tesztek
section: Megfigyelés
order: 33
updated: 2026-11-19
description: "A HYPHA szintetikus tesztjei: HTTP, TCP, TLS, DNS, ICMP, többlépéses útvonalak, SMTP, IMAP, levelezési körút és levelezési DNS, az S33D-ről vagy a saját ügynökeidről."
lead: A HYPHA rendszeres időközönként próbára teszi a webhelyeidet, API-jaidat és a levelezésedet, az S33D-ről vagy a hálózatodon belülről.
---
## Tesztek típusai

| Típus | Mit ellenőriz |
|---|---|
| `http` | várt státusz, várt szöveg, időtartam, átirányítások, tanúsítvány lejárata |
| `multistep` | több kérésből álló útvonal, állításokkal és az egyik lépésből a következőbe kinyert változókkal |
| `tcp` | egy port nyitva van |
| `ssl` | a bemutatott tanúsítvány (lánc, név, lejárat), a STARTTLS mögött is (SMTP, IMAP, POP3) |
| `dns` | egy rekord válasza (típus, lekérdezett szerver, várt érték) |
| `icmp` | ping-válasz |
| `smtp`, `imap` | üdvözlő sor, képességek, STARTTLS vagy TLS a portól függően, tanúsítvány |
| `mail_roundtrip` | hitelesített küldés, majd az üzenet lehívása IMAP-pal; vagy egy külső visszhangszolgáltatáson át, amelynek SPF- és DKIM-jelentését beolvassa |
| `mail_dns` | MX, SPF (egyetlen, záró minősítő, legfeljebb 10 lekérdezés), DMARC, DKIM a megadott szelektorokra, tiltólisták |

Időköz: 30 másodperctől 24 óráig; a `mail_roundtrip` és a `mail_dns` esetén legalább 5 perc.

## Állítások

A `http` és `ssl` tesztek, valamint a `multistep` minden lépése fogad állításokat:

| Állítás | Példa |
|---|---|
| `status` | egyenlő 200-zal |
| `header` | a `content-type` tartalmazza: `json` |
| `body_contains` | a törzs tartalmazza: `Order confirmed` |
| `json_path` | `$.stock` nagyobb 0-nál |
| `latency_ms` | kisebb 800-nál |

Operátorok: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Többlépéses útvonalak

Minden lépés kinyerhet egy értéket (`json_path`, fejléc vagy reguláris kifejezés), és később `{{name}}` alakban újra felhasználhatja a címben, a fejlécekben vagy a törzsben. Példa: token lekérése, majd az API hívása vele. Az eredmény részletezi az egyes lépések időtartamát, státuszát és állításait.

## Helyszínek

- **S33D**: a teszt az S33D szervereiről fut, kizárólag nyilvános címek felé.
- **A saját ügynökeid** (privát helyszín): a teszt egy gazdagép hálózatáról fut, a belső címeket is beleértve. Kapcsold be a `synthetics.enabled: true` beállítást az ügynökön; az ügynök a vezérlőcsatornán kapja meg a teszteket, és onnan adja vissza az eredményeket. A `max_concurrent` korlátozza az egyidejű teszteket (alapértelmezés szerint 4). A felhős metaadat-címek (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) tiltottak, az átirányításokat is beleértve, hogy egy teszt ne olvashassa ki a gazdagép hitelesítő adatait; az ügynök konfigurációjában a `synthetics.allow_link_local: true` engedélyezi őket.

Egy teszt több helyszínről is futhat; a teszt oldala helyszínenként mutatja az eredményeket, a monitor pedig csak adott számú hibázó helyszín esetén riaszthat. A `mail_roundtrip` és a `mail_dns` tesztek kizárólag az S33D-ről futnak.

## Levelezés

A végponttól végpontig megfigyelt levelezéshez:

1. `smtp` minden MX-en (25-ös port) és a beküldésen (587);
2. `imap` a 993-as porton;
3. `ssl` STARTTLS-sel a tanúsítvány lejáratához;
4. `mail_roundtrip`: egy dedikált postafiók üzenetet küld saját magának, és lehívja azt; minden futás csak a saját üzenetét törli;
5. `mail_dns` minden domainedre: SPF, DMARC, DKIM és tiltólisták.

A tesztpostafiók jelszavát az API maszkolva adja vissza, és soha nem jeleníti meg.

## Riasztás

A **Szintetikus teszt hibázik** sablon N egymást követő hiba után riaszt (alapértelmezés szerint 2). A tesztek által gyűjtött tanúsítványok a **Tanúsítványok** oldalon is megjelennek.

## Mit számolnak a csomagok

Az S33D-ről futtatott teszteket csomagonként számoljuk; a saját ügynökeidről futtatottakat soha nem korlátozzuk. Lásd: [árak](/hu/pricing/).
