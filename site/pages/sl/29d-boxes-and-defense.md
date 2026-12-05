---
id: boxes-defense
path: /sl/docs/boxes-and-defense/
title: "Internetni usmerjevalniki in obramba gostitelja: Freebox, Livebox, odprta vrata, neuspešne prijave, spletno tipanje"
nav: Usmerjevalniki in obramba
section: Integracije
order: 29
updated: 2026-12-04
description: HYPHA bere Freebox ali Livebox samo za branje (linija, prepustnost, naprave, vse, kar usmerjevalnik odpre proti internetu) in spremlja gostitelja - vrata, ki poslušajo, izbruhe neuspešnih overitev, spletno tipanje, alarme Suricata.
lead: Vedite, kaj vaš usmerjevalnik odpre proti internetu in na čem poslušajo vaši strežniki, prejmite opozorilo, ko se to spremeni, in glejte izbruhe neuspešnih prijav in spletnega tipanja. Samo zaznavanje, nič se ne blokira.
---
## Na kratko

| Del | Kaj agent bere | Kaj se pošlje v HYPHA |
|---|---|---|
| Usmerjevalnik | Lokalni vmesnik usmerjevalnika prek HTTPS | Linija, prepustnost, temperature, število naprav, seznam tega, kar usmerjevalnik odpira |
| Vrata, ki poslušajo | Vtiči gostitelja | Vrata, ki poslušajo na omrežnem naslovu, s pripadajočim procesom |
| Overjanje | Že zbrani dnevniki | Števila neuspehov, naslovi nad pragom, račun prijave, ki uspe tik po izbruhu |
| Spletno tipanje | Dnevniki dostopa, prebrani na mestu | Števila tipanj, naslovi nad pragom, tri vzorčne zahteve |

Obramba je privzeto vklopljena na vsakem agentu od 0.17.0. Usmerjevalnik se deklarira v nastavitvi.

## Internetni usmerjevalniki

HYPHA bere **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution in Pro, če je njegov lokalni vmesnik odprt) in **Livebox** (preverjen na Livebox 7). Usmerjevalniki Bouygues Telecom in SFR še niso podprti. Agent teče na računalniku v omrežju usmerjevalnika: v usmerjevalnik se ne namesti.

Branje poteka prek HTTPS. Certifikat usmerjevalnika ne podpiše nobena javna overiteljica: ob prvem stiku agent pripne ključ overiteljice, ki ga podpiše (ali samega certifikata), in njegovo ime, nato zavrne vsak drug certifikat. To sporoči dogodek „Box certificate pinned“.

Kar zapusti vaše omrežje: stanje linije, prepustnost, temperature, **število** povezanih in dejavnih naprav ter seznam tega, kar usmerjevalnik odpira proti internetu, s vrati, lokalnim naslovom, na katerega cilja, in opisom pravila za vsako odprtino. Nikoli javni naslov usmerjevalnika in ne seznam povezanih naprav: njihova imena, naslovi in naslovi MAC ostanejo pri vas. Da bi prepoznal že videno napravo, agent na gostitelju hrani soljeno zgoščeno vrednost vsakega naslova MAC (datoteka `appareils-<box>.json` v imeniku stanja, pozabljena po 180 dneh, ko naprave ni videl): zgoščena vrednost naslova MAC ni anonimna in nikoli ne zapusti gostitelja. Pošlje se samo število naprav, ki jih še nikoli ni videl (`box.devices.new`).

**Freebox.** Zahtevajte žeton za branje, nato ga odobrite na usmerjevalniku (desna puščica na zaslonu ali zaslon Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

V Freebox OS (Settings › Access management › Applications) pustite pravico „Modify Freebox settings“ izklopljeno: branje zadošča.

**Livebox.** Račun `admin` vmesnika, njegovo geslo v datoteki z načinom 600. Po zavrnjenem geslu agent počaka 15 minut, preden poskusi znova: Livebox po več neuspehih zaklene svoj vmesnik.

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

Kar agent šteje za odprto proti internetu: vsako dejavno posredovanje vrat, vsaka preslikava UPnP, sam UPnP (vsaka naprava v omrežju lahko tedaj odpre vrata), izpostavljeni gostitelj (DMZ), oddaljeni dostop do vmesnika usmerjevalnika, storitve usmerjevalnika, dosegljive z interneta (Freebox: oddaljeni dostop, FTP, VPN, BitTorrent), odprtine IPv6 pri Livebox in izklopljen požarni zid IPv6.

| Metrika ali preverjanje | Pomen |
|---|---|
| `box.can_connect` | Usmerjevalnik prebran (kritično: usmerjevalnik nedosegljiv, geslo ali žeton zavrnjen, certifikat spremenjen) |
| `box.wan`, `box.wan.up` | Internetna linija deluje |
| `box.wan.rate_in`, `box.wan.rate_out` | Prepustnost v bajtih na sekundo (Freebox) |
| `box.temperature`, `box.fan.speed` | Tipala usmerjevalnika (Freebox) |
| `box.devices.total`, `box.devices.active` | Število naprav, prebrano vsakih 5 minut |
| `box.devices.new` | Naprave, ki jih agent še nikoli ni videl, štete eno uro po prvem pojavu; prvo branje zabeleži seznam, ne da bi kar koli štelo, naprava, ki jo usmerjevalnik pozabi in znova spozna, pa se ne šteje (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Kaj usmerjevalnik odpira in kaj je zunaj sprejete reference |

## Obramba gostitelja

Samo zaznavanje: agent ničesar ne blokira in ne spreminja nobenega požarnega zidu.

**Vrata, ki poslušajo.** Vrata TCP, ki poslušajo, in odprta vrata UDP na omrežnem naslovu gostitelja, s pripadajočim procesom. Povratna zanka (127.0.0.1, ::1) se ne šteje. Vrata UDP v razponu začasnih vrat so odjemalec (razreševanje DNS, NTP): prezrta. Vrata TCP v razponu začasnih vrat se spremenijo ob vsakem zagonu (RPC, NFS, storitve Windows): spremljajo se po imenu procesa. „Posluša v omrežju“ ne pomeni „dosegljivo z interneta“: požarni zid gostitelja ali usmerjevalnik jih lahko zapre. Prezrta so tudi odjemalska vrata DHCP (68) in DHCPv6 (546). Razpon začasnih vrat je sistemski: `ip_local_port_range` v Linuxu, nastavitve TCP in UDP v Windows, zaradi katerih se lahko začne precej pod 49152; na takem gostitelju se nova vrata procesa, ki že posluša, ne štejejo, šteje se samo nov proces, ki posluša. V Windows se dvoje rezerviranih vrat UDP (od 512 do 1023), ki jih odjemalec NFS odpre kot System, spremeni ob vsakem zagonu: spremljajo se kot spremenljiva vrata procesa System. Referenca, ki so jo postavili agenti od 0.17.0 do 0.17.2, ob prvem branju agenta 0.17.3 preide na ta pravila, ne da bi kar koli sporočila.

**Neuspešne overitve.** Berejo se v dnevnikih, ki jih agent že zbira: SSH, overjeni SMTP Postfix, IMAP in POP Dovecot, v Windows pa prijave kanala Security (4625 neuspešna, 4624 uspešna). Agent ta dva dogodka privzeto bere na gostitelju: nobena od teh vrstic se ne pošlje. Če jih želite najti tudi v HYPHA, kanal navedite sami (primer spodaj). Neuspehi, ki jih Exchange beleži brez izvornega naslova (overjeni SMTP, IMAP in POP), štejejo k skupnemu pragu. Opozorilo, ko en naslov preseže prag v oknu ali ko vsi skupaj presežejo skupni prag (porazdeljen napad). Kritično, ko prijava uspe z naslova, ki je tik prej odpovedal. V macOS agent neuspešnih overitev ne šteje: ne bere poenotenega dnevnika.

**Spletno tipanje.** Agent bere dnevnike dostopa nginx in Apache na mestu (oblike common, combined in vhost_combined): nobena vrstica se ne pošlje. Zahteva se šteje za tipanje, če cilja na občutljivo datoteko (`.env`, `.git`, varnostne kopije nastavitev) ali sistemsko datoteko (`etc/passwd`), po javnih seznamih OWASP Core Rule Set, ali če se vzpenja po drevesu map (`../`, kodirano ali ne). Ob zagonu se branje začne na koncu vsakega dnevnika. `max_read_mb` omeji, koliko prebere en prehod.

**Suricata.** Če na gostitelju teče Suricata, vsak alarm visoke resnosti postane dogodek HYPHA, združen po podpisu, po gostitelju, ki je odprl tok, in po cilju, največ enkrat na uro. Ohranjeni gostitelj je tisti, ki je odprl tok, ne pošiljatelj paketa, ki je sprožil alarm: strežnik, ki odgovarja na vaše zahteve, se nikoli ne imenuje kot izvor.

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

## Referenca izpostavljenosti

Ob prvem branju agent določi referenco: vse odprto je sprejeto in dogodek poda celoten seznam, da nič že odprtega ne ostane neopaženo. Po tem vsaka odprta postavka zunaj reference postavi preverjanje (`box.exposure` ali `defense.listeners`) v opozorilo. Alarm izgine, takoj ko se postavka zapre ali ko jo sprejmete na gostitelju agenta:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Že pripravljeni monitorji in nadzorne plošče

Predloge monitorjev: „Usmerjevalnik nedosegljiv ali branje zavrnjeno“, „Internetna linija usmerjevalnika izpadla“, „Usmerjevalnik odpira nekaj novega proti internetu“, „Usmerjevalnik pregret“, „Nova naprava na usmerjevalniku“, „Nova vrata poslušajo v omrežju“, „Izbruh neuspešnih overitev“, „Izbruh spletnega tipanja“. Že pripravljeni nadzorni plošči: „Internetni usmerjevalnik“ in „Obramba gostitelja“. Glejte tudi [Varnost](/sl/docs/security/).

## Omejitve

Prebrano na pravih usmerjevalnikih: Freebox Delta (Freebox OS 4.13) in Livebox 7. Na pravem usmerjevalniku še ni preizkušeno: preslikava UPnP (UPnP je na naših usmerjevalnikih izklopljen), Freebox Pop, Ultra in Pro ter ukaz `freebox-autoriser`, ki zahteva pritisk na usmerjevalniku (preizkušen proti simuliranemu usmerjevalniku). Obramba poroča; ne jamči, da noben napad ne pride skozi.
