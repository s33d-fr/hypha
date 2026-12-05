---
id: boxes-defense
path: /cs/docs/boxes-and-defense/
title: "Routery a obrana hostitele: Freebox, Livebox, otevřené porty, selhání ověření, web probing"
nav: Routery a obrana
section: Integrace
order: 29
updated: 2026-12-04
description: "HYPHA čte Freebox nebo Livebox pouze pro čtení (linka, propustnost, zařízení, vše, co router otevírá do internetu) a hlídá hostitele - naslouchající porty, nárazy selhání ověření, web probing, výstrahy Suricata."
lead: Zjistěte, co váš router otevírá do internetu a na čem naslouchají vaše servery, nechte se upozornit, když se to změní, a sledujte nárazy neúspěšných přihlášení a web probingu. Pouze detekce, nic se neblokuje.
---
## Přehled

| Část | Co agent čte | Co se posílá do HYPHA |
|---|---|---|
| Router | Místní rozhraní routeru přes HTTPS | Linka, propustnost, teploty, počet zařízení, seznam toho, co router otevírá |
| Naslouchající porty | Sockety hostitele | Porty naslouchající na síťové adrese, s jejich procesem |
| Ověřování | Již shromážděné záznamy | Počty selhání, adresy nad prahem, účet přihlášení, které uspěje hned po nárazu |
| Web probing | Přístupové záznamy, čtené na místě | Počty sond, adresy nad prahem, tři ukázkové požadavky |

Obrana je ve výchozím stavu zapnutá na každém agentu od verze 0.17.0. Router se deklaruje v konfiguraci.

## Routery

HYPHA čte **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution a Pro, pokud je jeho místní rozhraní otevřené) a **Livebox** (ověřeno na Livebox 7). Routery Bouygues Telecom a SFR zatím nejsou podporovány. Agent běží na stroji v síti routeru: neinstaluje se do routeru.

Čtení probíhá přes HTTPS. Certifikát routeru nepodepsala žádná veřejná autorita: při prvním kontaktu si agent připne klíč autority, která jej podepisuje (nebo samotného certifikátu) a jeho název, a poté odmítne jakýkoli jiný certifikát. Oznámí to událost „Certifikát routeru připnut“.

Co opouští vaši síť: stav linky, propustnost, teploty, **počet** připojených a aktivních zařízení a seznam toho, co router otevírá do internetu, s portem, místní adresou, na kterou míří, a popisem pravidla u každého otevření. Nikdy veřejná adresa routeru ani seznam připojených zařízení: jejich názvy, adresy a adresy MAC zůstávají u vás. Aby agent poznal již viděné zařízení, uchovává na hostiteli solený hash každé adresy MAC (soubor `appareils-<box>.json` v adresáři stavu, zapomenutý po 180 dnech, kdy zařízení nebylo vidět): hash adresy MAC není anonymní a nikdy neopouští hostitele. Odesílá se jen počet nikdy neviděných zařízení (`box.devices.new`).

**Freebox.** Požádejte o token pro čtení a poté jej schvalte na routeru (pravá šipka displeje nebo obrazovka Freeboxu):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Ve Freebox OS (Settings › Access management › Applications) nechte právo „Modify Freebox settings“ vypnuté: čtení stačí.

**Livebox.** Účet `admin` rozhraní, jeho heslo v souboru s režimem 600. Po odmítnutém hesle agent čeká 15 minut, než to zkusí znovu: Livebox po několika selháních své rozhraní zamkne.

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

Co agent považuje za otevřené do internetu: každé aktivní přesměrování portu, každé mapování UPnP, samotné UPnP (jakékoli zařízení v síti pak může otevřít port), exponovaný hostitel (DMZ), vzdálený přístup k rozhraní routeru, služby routeru dostupné z internetu (Freebox: vzdálený přístup, FTP, VPN, BitTorrent), otvory IPv6 (pinholes) Liveboxu a vypnutá brána firewall IPv6.

| Metrika nebo kontrola | Význam |
|---|---|
| `box.can_connect` | Router přečten (kritická: router nedostupný, heslo nebo token odmítnut, certifikát změněn) |
| `box.wan`, `box.wan.up` | Internetová linka funguje |
| `box.wan.rate_in`, `box.wan.rate_out` | Propustnost v bajtech za sekundu (Freebox) |
| `box.temperature`, `box.fan.speed` | Senzory routeru (Freebox) |
| `box.devices.total`, `box.devices.active` | Počet zařízení, čtený každých 5 minut |
| `box.devices.new` | Zařízení, která agent nikdy neviděl, počítaná jednu hodinu od svého prvního objevení; první čtení zaznamená seznam, aniž by cokoli počítalo, a zařízení, které router zapomene a znovu se naučí, se nepočítá (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Co router otevírá a co je mimo přijatou referenci |

## Obrana hostitele

Pouze detekce: agent nic neblokuje a nemění žádnou bránu firewall.

**Naslouchající porty.** Porty TCP v naslouchání a porty UDP otevřené na síťové adrese hostitele, s jejich procesem. Loopback (127.0.0.1, ::1) se nepočítá. Port UDP v efemérním rozsahu je klient (překlad DNS, NTP): ignoruje se. Port TCP v efemérním rozsahu se mění při každém spuštění (RPC, NFS, služby Windows): sleduje se podle názvu svého procesu. „Naslouchá v síti“ neznamená „dostupný z internetu“: firewall hostitele nebo router jej může uzavřít. Klientské porty DHCP (68) a DHCPv6 (546) se také ignorují. Efemérní rozsah je ten systémový: `ip_local_port_range` v Linuxu, nastavení TCP a UDP ve Windows, kvůli kterým může začínat hluboko pod 49152; na takovém hostiteli se nový port procesu, který už naslouchá, nepočítá, počítá se jen nový naslouchající proces. Ve Windows se dva rezervované porty UDP (512 až 1023), které klient NFS otevírá jako System, mění při každém spuštění: sledují se jako proměnný port procesu System. Reference nastavená agenty 0.17.0 až 0.17.2 přejde na tato pravidla při prvním čtení agenta 0.17.3, aniž by cokoli oznámila.

**Selhání ověření.** Čtou se v záznamech, které agent již shromažďuje: SSH, ověřený SMTP Postfixu, IMAP a POP Dovecotu a ve Windows přihlášení kanálu Security (4625 neúspěšné, 4624 úspěšné). Agent čte tyto dvě události ve výchozím stavu na hostiteli: žádný z těchto řádků se neposílá. Chcete-li je najít i v HYPHA, uveďte kanál sami (příklad níže). Selhání, která Exchange zaznamenává bez zdrojové adresy (ověřený SMTP, IMAP a POP), se započítávají do celkového prahu. Upozornění, když jedna adresa překročí práh v okně nebo když všechny dohromady překročí celkový práh (distribuovaný útok). Kritická, když se přihlášení podaří z adresy, která právě selhala. V macOS agent selhání ověření nepočítá: nečte sjednocený záznam.

**Web probing.** Agent čte přístupové záznamy nginx a Apache na místě (formáty common, combined a vhost_combined): žádný řádek se neposílá. Požadavek se počítá jako sonda, pokud míří na citlivý soubor (`.env`, `.git`, zálohy konfigurace) nebo systémový soubor (`etc/passwd`), podle veřejných seznamů OWASP Core Rule Set, nebo pokud stoupá po stromu adresářů (`../`, kódované či nikoli). Při spuštění čtení začíná na konci každého záznamu. `max_read_mb` omezuje, kolik přečte jeden průchod.

**Suricata.** Pokud na hostiteli běží Suricata, každá výstraha s vysokou závažností se stane událostí HYPHA, seskupenou podle signatury, podle hostitele, který otevřel tok, a podle cíle, nejvýše jednou za hodinu. Zachovaný hostitel je ten, který otevřel tok, nikoli odesílatel paketu, na který se výstraha vztahuje: server odpovídající na vaše požadavky není nikdy označen jako původce.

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

## Reference expozice

Při prvním čtení agent stanoví referenci: vše otevřené je přijato a událost podá úplný seznam, aby nic, co je již otevřené, nezůstalo nepovšimnuto. Poté každá otevřená položka mimo referenci převede kontrolu (`box.exposure` nebo `defense.listeners`) do upozornění. Výstraha se zruší, jakmile se položka uzavře, nebo když ji přijmete na hostiteli agenta:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Hotové monitory a řídicí panely

Šablony monitorů: „Router nedostupný nebo čtení odmítnuto“, „Internetová linka routeru nefunguje“, „Router otevírá do internetu něco nového“, „Router je příliš horký“, „Nové zařízení na routeru“, „Nový port naslouchá v síti“, „Náraz selhání ověření“, „Náraz web probingu“. Hotové řídicí panely: „Internetový router“ a „Obrana hostitele“. Viz také [Zabezpečení](/cs/docs/security/).

## Omezení

Čteno na skutečných routerech: Freebox Delta (Freebox OS 4.13) a Livebox 7. Dosud neotestováno na skutečném routeru: mapování UPnP (UPnP je na našich routerech vypnuté), Freebox Pop, Ultra a Pro a příkaz `freebox-autoriser`, který vyžaduje stisk na routeru (testováno proti simulovanému routeru). Obrana hlásí; nezaručuje, že žádný útok neprojde.
