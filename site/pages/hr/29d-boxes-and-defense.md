---
id: boxes-defense
path: /hr/docs/boxes-and-defense/
title: "Routeri i obrana hosta: Freebox, Livebox, otvoreni portovi, neuspjele autentifikacije, web sondiranje"
nav: Routeri i obrana
section: Integracije
order: 29
updated: 2026-12-04
description: HYPHA čita Freebox ili Livebox samo za čitanje (linija, propusnost, uređaji, sve što router otvara prema internetu) i prati host - portove koji slušaju, provale neuspjelih autentifikacija, web sondiranje, Suricata alarme.
lead: Znajte što vaš router otvara prema internetu i na čemu slušaju vaši poslužitelji, primite upozorenje kad se to promijeni i gledajte provale neuspjelih prijava i web sondiranja. Samo detekcija, ništa se ne blokira.
---
## Ukratko

| Dio | Što agent čita | Što se šalje u HYPHA-u |
|---|---|---|
| Router | Lokalno sučelje routera, preko HTTPS-a | Linija, propusnost, temperature, broj uređaja, popis onoga što router otvara |
| Portovi koji slušaju | Socketi hosta | Portovi koji slušaju na mrežnoj adresi, s pripadajućim procesom |
| Autentifikacija | Već prikupljeni dnevnici | Brojevi neuspjeha, adrese iznad praga, račun prijave koja uspije odmah nakon provale |
| Web sondiranje | Pristupni dnevnici, čitani na mjestu | Brojevi sondiranja, adrese iznad praga, tri uzorka zahtjeva |

Obrana je prema zadanim postavkama uključena na svakom agentu od 0.17.0. Router se deklarira u konfiguraciji.

## Routeri

HYPHA čita **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution i Pro ako je njegovo lokalno sučelje otvoreno) i **Livebox** (provjeren na Livebox 7). Routeri Bouygues Telecoma i SFR-a još nisu podržani. Agent radi na računalu u mreži routera: ne instalira se u router.

Čitanja idu preko HTTPS-a. Certifikat routera ne potpisuje nijedno javno tijelo: pri prvom kontaktu agent prikvači ključ tijela koje ga potpisuje (ili samog certifikata) i njegovo ime, a zatim odbija svaki drugi certifikat. To javlja događaj „Box certificate pinned”.

Što napušta vašu mrežu: stanje linije, propusnost, temperature, **broj** povezanih i aktivnih uređaja te popis onoga što router otvara prema internetu, s portom, lokalnom adresom koju cilja i opisom pravila za svaki otvor. Nikad javna adresa routera niti popis povezanih uređaja: njihova imena, adrese i MAC adrese ostaju kod vas. Kako bi prepoznao već viđeni uređaj, agent na hostu čuva posoljeni hash svake MAC adrese (datoteka `appareils-<box>.json` u direktoriju stanja, zaboravlja se nakon 180 dana u kojima uređaj nije viđen): hash MAC adrese nije anoniman i nikad ne napušta host. Šalje se samo broj nikad viđenih uređaja (`box.devices.new`).

**Freebox.** Zatražite token za čitanje, a zatim ga odobrite na routeru (desna strelica na zaslonu ili Freebox zaslon):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

U Freebox OS-u (Settings › Access management › Applications) pravo „Modify Freebox settings” ostavite isključeno: čitanje je dovoljno.

**Livebox.** Račun `admin` sučelja, njegova lozinka u datoteci s načinom 600. Nakon odbijene lozinke agent čeka 15 minuta prije novog pokušaja: Livebox zaključava svoje sučelje nakon nekoliko neuspjeha.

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

Što agent smatra otvorenim prema internetu: svako aktivno prosljeđivanje porta, svako UPnP mapiranje, sam UPnP (svaki uređaj u mreži tada može otvoriti port), izloženi host (DMZ), udaljeni pristup sučelju routera, servisi routera dostupni s interneta (Freebox: udaljeni pristup, FTP, VPN, BitTorrent), IPv6 pinholeovi na Liveboxu i isključena IPv6 vatrozida.

| Metrika ili provjera | Značenje |
|---|---|
| `box.can_connect` | Router pročitan (kritično: router nedostupan, lozinka ili token odbijeni, certifikat promijenjen) |
| `box.wan`, `box.wan.up` | Internetska linija radi |
| `box.wan.rate_in`, `box.wan.rate_out` | Propusnost u bajtovima u sekundi (Freebox) |
| `box.temperature`, `box.fan.speed` | Senzori routera (Freebox) |
| `box.devices.total`, `box.devices.active` | Broj uređaja, čita se svakih 5 minuta |
| `box.devices.new` | Uređaji koje agent nikad nije vidio, broje se sat vremena nakon prvog pojavljivanja; prvo čitanje bilježi popis bez brojanja, a uređaj koji router zaboravi pa ponovno nauči ne računa se (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Što router otvara i što je izvan prihvaćene reference |

## Obrana hosta

Samo detekcija: agent ništa ne blokira i ne mijenja nijedan vatrozid.

**Portovi koji slušaju.** TCP portovi koji slušaju i otvoreni UDP portovi na mrežnoj adresi hosta, s pripadajućim procesom. Loopback (127.0.0.1, ::1) se ne računa. UDP port u rasponu efemernih portova je klijent (DNS razrješavanje, NTP): zanemaruje se. TCP port u rasponu efemernih portova mijenja se pri svakom pokretanju (RPC, NFS, Windows servisi): prati se po imenu procesa. „Sluša na mreži” ne znači „dostupno s interneta”: vatrozid hosta ili router mogu ga zatvoriti. Zanemaruju se i klijentski portovi DHCP-a (68) i DHCPv6-a (546). Raspon efemernih portova je onaj sustava: `ip_local_port_range` na Linuxu, postavke TCP-a i UDP-a na Windowsu, zbog kojih može počinjati znatno ispod 49152; na takvom hostu novi port procesa koji već sluša ne računa se, računa se samo novi proces koji sluša. Na Windowsu se dva rezervirana UDP porta (512 do 1023) koja NFS klijent otvara kao System mijenjaju pri svakom pokretanju: prate se kao promjenjivi port procesa System. Referenca koju su postavili agenti 0.17.0 do 0.17.2 prelazi na ova pravila pri prvom čitanju agenta 0.17.3, bez ikakve obavijesti.

**Neuspjele autentifikacije.** Čitaju se u dnevnicima koje agent već prikuplja: SSH, autentificirani SMTP Postfixa, IMAP i POP Dovecota, a na Windowsu prijave kanala Security (4625 neuspjela, 4624 uspjela). Agent ta dva događaja prema zadanim postavkama čita na hostu: nijedan od tih redaka ne šalje se. Da ih nađete i u HYPHA-i, sami navedite kanal (primjer u nastavku). Neuspjesi koje Exchange bilježi bez izvorne adrese (autentificirani SMTP, IMAP i POP) računaju se u globalni prag. Upozorenje kad jedna adresa prijeđe prag u prozoru ili kad svi zajedno prijeđu globalni prag (distribuirani napad). Kritično kad prijava uspije s adrese koja je malo prije neuspjela. Na macOS-u agent ne broji neuspjele autentifikacije: ne čita objedinjeni dnevnik.

**Web sondiranje.** Agent čita nginx i Apache pristupne dnevnike na mjestu (formati common, combined i vhost_combined): nijedan redak ne šalje se. Zahtjev se računa kao sondiranje ako cilja osjetljivu datoteku (`.env`, `.git`, sigurnosne kopije konfiguracije) ili sistemsku datoteku (`etc/passwd`), prema javnim popisima OWASP Core Rule Seta, ili ako se penje po stablu direktorija (`../`, kodirano ili ne). Pri pokretanju čitanje počinje na kraju svakog dnevnika. `max_read_mb` ograničava koliko pročita jedan prolaz.

**Suricata.** Ako na hostu radi Suricata, svaki alarm visoke ozbiljnosti postaje HYPHA događaj, grupiran po potpisu, po hostu koji je otvorio tok i po cilju, najviše jednom na sat. Zadržani host je onaj koji je otvorio tok, a ne pošiljatelj paketa koji je izazvao alarm: poslužitelj koji odgovara na vaše zahtjeve nikad se ne imenuje kao izvor.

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

## Referenca izloženosti

Pri prvom čitanju agent postavlja referencu: sve otvoreno je prihvaćeno, a događaj daje cjelovit popis, da ništa već otvoreno ne ostane neprimijećeno. Nakon toga svaka otvorena stavka izvan reference stavlja provjeru (`box.exposure` ili `defense.listeners`) u upozorenje. Alarm nestaje čim se stavka zatvori ili kad je prihvatite na hostu agenta:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Gotovi monitori i nadzorne ploče

Predlošci monitora: „Router nedostupan ili čitanje odbijeno”, „Internetska linija routera pala”, „Router otvara nešto novo prema internetu”, „Router pretopao”, „Novi uređaj na routeru”, „Novi port sluša na mreži”, „Provala neuspjelih autentifikacija”, „Provala web sondiranja”. Gotove nadzorne ploče: „Internetski router” i „Obrana hosta”. Vidi i [Sigurnost](/hr/docs/security/).

## Ograničenja

Čitano na pravim routerima: Freebox Delta (Freebox OS 4.13) i Livebox 7. Na pravom routeru još nije testirano: UPnP mapiranje (UPnP je na našim routerima isključen), Freebox Pop, Ultra i Pro te naredba `freebox-autoriser`, koja traži pritisak na routeru (testirana prema simuliranom routeru). Obrana javlja; ne jamči da nijedan napad neće proći.
