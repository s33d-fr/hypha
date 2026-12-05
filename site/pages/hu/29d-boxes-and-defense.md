---
id: boxes-defense
path: /hu/docs/boxes-and-defense/
title: "Routerek és gazdagép-védelem: Freebox, Livebox, nyitott portok, hitelesítési hibák, webes szondázás"
nav: Routerek és védelem
section: Integrációk
order: 29
updated: 2026-12-04
description: "A HYPHA csak olvasásra olvassa a Freeboxot vagy a Liveboxot (vonal, átbocsátás, eszközök, minden, amit a router megnyit az internet felé), és felügyeli a gazdagépet: figyelő portok, hitelesítési hibák rohamai, webes szondázás, Suricata-riasztások."
lead: Tudd meg, mit nyit meg a routered az internet felé, és min figyelnek a szervereid, kapj figyelmeztetést, ha ez változik, és lásd a sikertelen bejelentkezések és a webes szondázás rohamait. Csak észlelés, semmit nem blokkol.
---
## Áttekintés

| Rész | Mit olvas az ügynök | Mi megy a HYPHA-ba |
|---|---|---|
| Router | A router helyi felülete, HTTPS-en | Vonal, átbocsátás, hőmérsékletek, az eszközök száma, a router által megnyitottak listája |
| Figyelő portok | A gazdagép socketjei | A hálózati címen figyelő portok a folyamatukkal |
| Hitelesítés | A már gyűjtött naplók | Hibaszámok, a küszöböt meghaladó címek, egy roham után közvetlenül sikeres bejelentkezés fiókja |
| Webes szondázás | Hozzáférési naplók, helyben olvasva | Szondaszámok, a küszöböt meghaladó címek, három mintakérés |

A védelem alapértelmezés szerint be van kapcsolva minden ügynökön a 0.17.0 verziótól. A router a konfigurációban van megadva.

## Routerek

A HYPHA a **Freeboxot** (Freebox OS: Delta, Ultra, Pop, Revolution, és a Pro, ha a helyi felülete nyitva van) és a **Liveboxot** (egy Livebox 7-en ellenőrizve) olvassa. A Bouygues Telecom és az SFR routerei még nem támogatottak. Az ügynök a router hálózatának egy gépén fut: nem a routerre települ.

Az olvasás HTTPS-en megy. A router tanúsítványát nem írja alá nyilvános hitelesítésszolgáltató: az első kapcsolatfelvételkor az ügynök rögzíti az azt aláíró hitelesítésszolgáltató kulcsát (vagy magáét a tanúsítványét) és a nevét, majd minden más tanúsítványt elutasít. Egy, a router tanúsítványának rögzítését jelző esemény mondja ezt.

Ami elhagyja a hálózatodat: a vonal állapota, az átbocsátás, a hőmérsékletek, a csatlakoztatott és aktív eszközök **száma**, valamint a router által az internet felé megnyitottak listája, minden megnyitásnál a porttal, a célzott helyi címmel és a szabály leírásával. Soha nem a router nyilvános címe, sem a csatlakoztatott eszközök listája: a nevük, címük és MAC-címük nálad marad. A már látott eszközök felismeréséhez az ügynök a gazdagépen megőrzi minden MAC-cím sózott hash-ét (az állapotkönyvtár `appareils-<box>.json` fájlja, amely törlődik, ha az eszköz 180 napig nem jelenik meg): egy MAC-cím hash-e nem névtelen, és soha nem hagyja el a gazdagépet. Csak a korábban sosem látott eszközök száma megy el (`box.devices.new`).

**Freebox.** Kérj olvasási tokent, majd hagyd jóvá a routeren (a kijelző jobbra nyila, vagy a Freebox képernyője):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

A Freebox OS-ben (Settings › Access management › Applications) hagyd kikapcsolva a „Modify Freebox settings” jogot: az olvasás elég.

**Livebox.** A felület `admin` fiókja, a jelszava egy 600-as módú fájlban. Elutasított jelszó után az ügynök 15 percet vár az újrapróbálkozás előtt: a Livebox több hiba után zárolja a felületét.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Az ügynök azt tekinti az internet felé nyitottnak: minden aktív porttovábbítást, minden UPnP-leképezést, magát az UPnP-t (a hálózat bármely eszköze ekkor megnyithat egy portot), a kitett gazdagépet (DMZ), a router felületének távoli elérését, a router az internetről elérhető szolgáltatásait (Freebox: távoli elérés, FTP, VPN, BitTorrent), a Livebox IPv6-lyukait (pinhole) és a kikapcsolt IPv6 tűzfalat.

| Metrika vagy ellenőrzés | Jelentés |
|---|---|
| `box.can_connect` | Router olvasása (kritikus: a router nem elérhető, a jelszót vagy a tokent elutasították, a tanúsítvány megváltozott) |
| `box.wan`, `box.wan.up` | Az internetvonal működik |
| `box.wan.rate_in`, `box.wan.rate_out` | Átbocsátás bájt/másodpercben (Freebox) |
| `box.temperature`, `box.fan.speed` | A router szenzorai (Freebox) |
| `box.devices.total`, `box.devices.active` | Az eszközök száma, 5 percenként olvasva |
| `box.devices.new` | Az ügynök által még soha nem látott eszközök, az első megjelenésüktől számított egy órán át számolva; az első olvasás semmit sem számol, csak rögzíti a listát, és az az eszköz, amelyet a router elfelejt, majd újra megtanul, nem számít (0.17.3-as ügynök) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Amit a router megnyit, és ami az elfogadott referencián kívül esik |

## Gazdagép-védelem

Csak észlelés: az ügynök semmit nem blokkol, és egyetlen tűzfalat sem módosít.

**Figyelő portok.** A gazdagép hálózati címén figyelő TCP-portok és nyitott UDP-portok a folyamatukkal. A loopback (127.0.0.1, ::1) nem számít. Az efemer tartományba eső UDP-port kliens (DNS-feloldás, NTP): figyelmen kívül marad. Az efemer tartományba eső TCP-port minden indításkor változik (RPC, NFS, Windows-szolgáltatások): a folyamata neve szerint követjük. A „figyel a hálózaton” nem azt jelenti, hogy „elérhető az internetről”: a gazdagép tűzfala vagy a router lezárhatja. A DHCP (68) és a DHCPv6 (546) kliensportjai szintén figyelmen kívül maradnak. Az efemer tartomány a rendszeré: Linuxon az `ip_local_port_range`, Windowson a TCP- és UDP-beállítások, amelyek miatt jóval 49152 alatt is kezdődhet; egy ilyen gazdagépen egy már figyelő folyamat új portja nem számít, csak egy új figyelő folyamat. Windowson az a két fenntartott UDP-port (512 és 1023 között), amelyet az NFS-kliens System néven nyit meg, minden indításkor változik: a System változó portjaként követjük őket. A 0.17.0 és 0.17.2 közötti ügynökök által rögzített referencia a 0.17.3-as ügynök első olvasásakor átáll ezekre a szabályokra, anélkül hogy bármit jelezne.

**Hitelesítési hibák.** Azokból a naplókból olvassa, amelyeket az ügynök már gyűjt: SSH, Postfix hitelesített SMTP, Dovecot IMAP és POP, Windowson pedig a Security csatorna bejelentkezései (4625 sikertelen, 4624 sikeres). Az ügynök alapértelmezés szerint ezt a két eseményt olvassa, a gazdagépen: egyik sor sem kerül elküldésre. Hogy a HYPHA-ban is megtaláld őket, sorold fel te magad a csatornát (példa lent). Azok a hibák, amelyeket az Exchange forráscím nélkül rögzít (hitelesített SMTP, IMAP és POP), a globális küszöbbe számítanak bele. Figyelmeztetés, ha egy cím átlépi a küszöböt az ablakban, vagy ha az összes együtt átlépi a globális küszöböt (elosztott támadás). Kritikus, ha egy olyan címről sikerül a bejelentkezés, amely közvetlenül előtte hibázott. macOS-en az ügynök nem számolja a hitelesítési hibákat: nem olvassa az egységes naplót.

**Webes szondázás.** Az ügynök az nginx és Apache hozzáférési naplóit helyben olvassa (common, combined és vhost_combined formátum): egyetlen sor sem kerül elküldésre. Egy kérés szondának számít, ha érzékeny fájlt (`.env`, `.git`, konfigurációs mentések) vagy rendszerfájlt (`etc/passwd`) céloz, az OWASP Core Rule Set nyilvános listái szerint, vagy ha feljebb lép a könyvtárfában (`../`, kódolva vagy anélkül). Indításkor az olvasás minden napló végén kezdődik. A `max_read_mb` korlátozza, mennyit olvas egy menet.

**Suricata.** Ha a gazdagépen fut Suricata, minden magas súlyosságú riasztás HYPHA-eseménnyé válik, szignatúra, a folyamatot megnyitó gazdagép és cél szerint csoportosítva, óránként legfeljebb egyszer. A megtartott gazdagép az, amelyik megnyitotta a folyamatot, nem a riasztott csomag küldője: a kéréseidre válaszoló szervert soha nem nevezzük meg eredetként.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Kitettségi referencia

Az első olvasáskor az ügynök referenciát állít be: minden nyitott elfogadott, és egy esemény megadja a teljes listát, hogy semmi, ami már nyitva van, ne maradjon észrevétlen. Ezután a referencián kívüli minden nyitott elem figyelmeztetésbe teszi az ellenőrzést (`box.exposure` vagy `defense.listeners`). A riasztás megszűnik, amint az elem bezárul, vagy amikor elfogadod az ügynök gazdagépén:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Kész monitorok és irányítópultok

Monitorsablonok: „A router nem elérhető vagy az olvasás elutasítva”, „A router internetvonala leállt”, „A router valami újat nyit az internet felé”, „A router túl forró”, „Új eszköz a routeren”, „Új port figyel a hálózaton”, „Hitelesítési hibák rohama”, „Webes szondázás rohama”. Kész irányítópultok: „Internetes router” és „Gazdagép-védelem”. Lásd még: [Biztonság](/hu/docs/security/).

## Korlátok

Valódi routereken olvasva: Freebox Delta (Freebox OS 4.13) és Livebox 7. Valódi routeren még nem tesztelve: egy UPnP-leképezés (az UPnP ki van kapcsolva a routereinken), a Freebox Pop, Ultra és Pro, valamint a `freebox-autoriser` parancs, amelyhez a routeren egy gombnyomás kell (szimulált routeren tesztelve). A védelem jelent; nem garantálja, hogy egyetlen támadás sem jut át.
