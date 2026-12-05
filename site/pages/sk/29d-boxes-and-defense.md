---
id: boxes-defense
path: /sk/docs/boxes-and-defense/
title: "Routery a obrana hostiteľa: Freebox, Livebox, otvorené porty, zlyhania overenia, web probing"
nav: Routery a obrana
section: Integrácie
order: 29
updated: 2026-12-04
description: "HYPHA číta Freebox alebo Livebox iba na čítanie (linka, priepustnosť, zariadenia, všetko, čo router otvára do internetu) a stráži hostiteľa - počúvajúce porty, nárazy zlyhaní overenia, web probing, výstrahy Suricata."
lead: Zistite, čo váš router otvára do internetu a na čom počúvajú vaše servery, nechajte sa upozorniť, keď sa to zmení, a sledujte nárazy neúspešných prihlásení a web probingu. Iba detekcia, nič sa neblokuje.
---
## Prehľad

| Časť | Čo agent číta | Čo sa posiela do HYPHA |
|---|---|---|
| Router | Miestne rozhranie routera cez HTTPS | Linka, priepustnosť, teploty, počet zariadení, zoznam toho, čo router otvára |
| Počúvajúce porty | Sockety hostiteľa | Porty počúvajúce na sieťovej adrese, s ich procesom |
| Overovanie | Už zhromaždené záznamy | Počty zlyhaní, adresy nad prahom, účet prihlásenia, ktoré uspeje hneď po údere |
| Web probing | Prístupové záznamy, čítané na mieste | Počty sond, adresy nad prahom, tri ukážkové požiadavky |

Obrana je predvolene zapnutá na každom agentovi od verzie 0.17.0. Router sa deklaruje v konfigurácii.

## Routery

HYPHA číta **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution a Pro, ak je jeho miestne rozhranie otvorené) a **Livebox** (overené na Livebox 7). Routery Bouygues Telecom a SFR zatiaľ nie sú podporované. Agent beží na stroji v sieti routera: neinštaluje sa do routera.

Čítanie prebieha cez HTTPS. Certifikát routera nepodpísala žiadna verejná autorita: pri prvom kontakte si agent pripne kľúč autority, ktorá ho podpisuje (alebo samotného certifikátu) a jeho názov, a potom odmietne akýkoľvek iný certifikát. Oznámi to udalosť „Certifikát routera pripnutý“.

Čo opúšťa vašu sieť: stav linky, priepustnosť, teploty, **počet** pripojených a aktívnych zariadení a zoznam toho, čo router otvára do internetu, s portom, miestnou adresou, na ktorú mieri, a popisom pravidla pri každom otvorení. Nikdy verejná adresa routera ani zoznam pripojených zariadení: ich názvy, adresy a adresy MAC zostávajú u vás. Aby agent rozpoznal už videné zariadenie, uchováva na hostiteľovi solený hash každej adresy MAC (súbor `appareils-<box>.json` v adresári stavu, zabudnutý po 180 dňoch, keď zariadenie nebolo vidieť): hash adresy MAC nie je anonymný a nikdy neopúšťa hostiteľa. Odosiela sa len počet nikdy nevidených zariadení (`box.devices.new`).

**Freebox.** Požiadajte o token na čítanie a potom ho schváľte na routeri (pravá šípka displeja alebo obrazovka Freeboxu):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Vo Freebox OS (Settings › Access management › Applications) nechajte právo „Modify Freebox settings“ vypnuté: čítanie stačí.

**Livebox.** Účet `admin` rozhrania, jeho heslo v súbore s režimom 600. Po odmietnutom hesle agent čaká 15 minút, kým to skúsi znova: Livebox po niekoľkých zlyhaniach svoje rozhranie zamkne.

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

Čo agent považuje za otvorené do internetu: každé aktívne presmerovanie portu, každé mapovanie UPnP, samotné UPnP (akékoľvek zariadenie v sieti potom môže otvoriť port), exponovaný hostiteľ (DMZ), vzdialený prístup k rozhraniu routera, služby routera dostupné z internetu (Freebox: vzdialený prístup, FTP, VPN, BitTorrent), otvory IPv6 (pinholes) Liveboxu a vypnutá brána firewall IPv6.

| Metrika alebo kontrola | Význam |
|---|---|
| `box.can_connect` | Router prečítaný (kritická: router nedostupný, heslo alebo token odmietnuté, certifikát zmenený) |
| `box.wan`, `box.wan.up` | Internetová linka funguje |
| `box.wan.rate_in`, `box.wan.rate_out` | Priepustnosť v bajtoch za sekundu (Freebox) |
| `box.temperature`, `box.fan.speed` | Senzory routera (Freebox) |
| `box.devices.total`, `box.devices.active` | Počet zariadení, čítaný každých 5 minút |
| `box.devices.new` | Zariadenia, ktoré agent nikdy nevidel, počítané jednu hodinu od ich prvého objavenia; prvé čítanie zaznamená zoznam bez toho, aby čokoľvek počítalo, a zariadenie, ktoré router zabudne a znova sa naučí, sa nepočíta (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Čo router otvára a čo je mimo prijatej referencie |

## Obrana hostiteľa

Iba detekcia: agent nič neblokuje a nemení žiadnu bránu firewall.

**Počúvajúce porty.** Porty TCP v počúvaní a porty UDP otvorené na sieťovej adrese hostiteľa, s ich procesom. Loopback (127.0.0.1, ::1) sa nepočíta. Port UDP v efemérnom rozsahu je klient (preklad DNS, NTP): ignoruje sa. Port TCP v efemérnom rozsahu sa mení pri každom spustení (RPC, NFS, služby Windows): sleduje sa podľa názvu svojho procesu. „Počúva v sieti“ neznamená „dostupný z internetu“: firewall hostiteľa alebo router ho môže uzavrieť. Klientske porty DHCP (68) a DHCPv6 (546) sa tiež ignorujú. Efemérny rozsah je ten systémový: `ip_local_port_range` v Linuxe, nastavenia TCP a UDP vo Windows, kvôli ktorým môže začínať hlboko pod 49152; na takom hostiteľovi sa nový port procesu, ktorý už počúva, nepočíta, počíta sa len nový počúvajúci proces. Vo Windows sa dva rezervované porty UDP (512 až 1023), ktoré klient NFS otvára ako System, menia pri každom spustení: sledujú sa ako premenlivý port procesu System. Referencia nastavená agentmi 0.17.0 až 0.17.2 prejde na tieto pravidlá pri prvom čítaní agenta 0.17.3 bez toho, aby čokoľvek oznámila.

**Zlyhania overenia.** Čítajú sa v záznamoch, ktoré agent už zhromažďuje: SSH, overený SMTP Postfixu, IMAP a POP Dovecotu a vo Windows prihlásenia kanála Security (4625 neúspešné, 4624 úspešné). Agent číta tieto dve udalosti predvolene na hostiteľovi: žiadny z týchto riadkov sa neposiela. Ak ich chcete nájsť aj v HYPHA, uveďte kanál sami (príklad nižšie). Zlyhania, ktoré Exchange zaznamenáva bez zdrojovej adresy (overený SMTP, IMAP a POP), sa započítavajú do celkového prahu. Upozornenie, keď jedna adresa prekročí prah v okne alebo keď všetky dokopy prekročia celkový prah (distribuovaný útok). Kritická, keď sa prihlásenie podarí z adresy, ktorá práve zlyhala. V macOS agent zlyhania overenia nepočíta: nečíta zjednotený záznam.

**Web probing.** Agent číta prístupové záznamy nginx a Apache na mieste (formáty common, combined a vhost_combined): žiadny riadok sa neposiela. Požiadavka sa počíta ako sonda, ak mieri na citlivý súbor (`.env`, `.git`, zálohy konfigurácie) alebo systémový súbor (`etc/passwd`), podľa verejných zoznamov OWASP Core Rule Set, alebo ak stúpa po strome adresárov (`../`, kódované či nie). Pri spustení čítanie začína na konci každého záznamu. `max_read_mb` obmedzuje, koľko prečíta jeden prechod.

**Suricata.** Ak na hostiteľovi beží Suricata, každá výstraha s vysokou závažnosťou sa stane udalosťou HYPHA, zoskupenou podľa signatúry, podľa hostiteľa, ktorý otvoril tok, a podľa cieľa, najviac raz za hodinu. Zachovaný hostiteľ je ten, ktorý otvoril tok, nie odosielateľ paketu, na ktorý sa výstraha vzťahuje: server odpovedajúci na vaše požiadavky nie je nikdy označený ako pôvodca.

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

## Referencia expozície

Pri prvom čítaní agent stanoví referenciu: všetko otvorené je prijaté a udalosť poskytne úplný zoznam, aby nič, čo je už otvorené, nezostalo nepovšimnuté. Potom každá otvorená položka mimo referencie prevedie kontrolu (`box.exposure` alebo `defense.listeners`) do upozornenia. Výstraha sa zruší, hneď ako sa položka uzavrie, alebo keď ju prijmete na hostiteľovi agenta:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Hotové monitory a prístrojové panely

Šablóny monitorov: „Router nedostupný alebo čítanie odmietnuté“, „Internetová linka routera nefunguje“, „Router otvára do internetu niečo nové“, „Router je príliš horúci“, „Nové zariadenie na routeri“, „Nový port počúva v sieti“, „Náraz zlyhaní overenia“, „Náraz web probingu“. Hotové prístrojové panely: „Internetový router“ a „Obrana hostiteľa“. Pozrite aj [Zabezpečenie](/sk/docs/security/).

## Obmedzenia

Čítané na skutočných routeroch: Freebox Delta (Freebox OS 4.13) a Livebox 7. Doteraz neotestované na skutočnom routeri: mapovanie UPnP (UPnP je na našich routeroch vypnuté), Freebox Pop, Ultra a Pro a príkaz `freebox-autoriser`, ktorý vyžaduje stlačenie na routeri (testované proti simulovanému routeru). Obrana hlási; nezaručuje, že žiadny útok neprejde.
