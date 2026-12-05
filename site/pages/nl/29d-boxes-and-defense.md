---
id: boxes-defense
path: /nl/docs/boxes-and-defense/
title: "Routers en hostverdediging: Freebox, Livebox, open poorten, mislukte authenticaties, webprobing"
nav: Routers en verdediging
section: Integraties
order: 29
updated: 2026-12-04
description: HYPHA leest de Freebox of Livebox alleen-lezen (lijn, doorvoer, apparaten, alles wat de router naar het internet openzet) en bewaakt de host - luisterende poorten, pieken in mislukte authenticaties, webprobing, Suricata-alarmen.
lead: Weet wat je router naar het internet openzet en waarop je servers luisteren, krijg een waarschuwing wanneer dat verandert, zie pieken in mislukte aanmeldingen en webprobing. Alleen detectie, er wordt niets geblokkeerd.
---
## In één oogopslag

| Onderdeel | Wat de agent leest | Wat naar HYPHA wordt gestuurd |
|---|---|---|
| Router | De lokale interface van de router, via HTTPS | Lijn, doorvoer, temperaturen, aantal apparaten, lijst van wat de router openzet |
| Luisterende poorten | De sockets van de host | Poorten die op een netwerkadres luisteren, met hun proces |
| Authenticatie | Reeds verzamelde logboeken | Aantallen mislukkingen, adressen boven de drempel, account van een aanmelding die direct na een piek slaagt |
| Webprobing | Toegangslogboeken, ter plaatse gelezen | Aantallen probes, adressen boven de drempel, drie voorbeeldverzoeken |

De verdediging staat standaard aan op elke agent vanaf 0.17.0. Een router declareer je in de configuratie.

## Routers

HYPHA leest de **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution en de Pro als de lokale interface openstaat) en de **Livebox** (gecontroleerd op een Livebox 7). Routers van Bouygues Telecom en SFR worden nog niet ondersteund. De agent draait op een machine van het netwerk van de router: hij wordt niet in de router geïnstalleerd.

Er wordt gelezen via HTTPS. Het certificaat van de router is door geen enkele openbare autoriteit ondertekend: bij het eerste contact pint de agent de sleutel van de autoriteit die het ondertekent (of van het certificaat zelf) en de naam ervan, en weigert daarna elk ander certificaat. Een gebeurtenis “Box certificate pinned” meldt dat.

Wat je netwerk verlaat: de status van de lijn, doorvoer, temperaturen, het **aantal** verbonden en actieve apparaten en de lijst van wat de router naar het internet openzet, met per opening de poort, het lokale adres waarop ze gericht is en de beschrijving van de regel. Nooit het openbare adres van de router en ook niet de lijst van verbonden apparaten: hun namen, adressen en MAC-adressen blijven bij jou. Om een apparaat te herkennen dat hij al eerder zag, bewaart de agent op de host een gezouten hash van elk MAC-adres (bestand `appareils-<box>.json` in de statusmap, vergeten na 180 dagen zonder het apparaat te zien): een hash van een MAC-adres is niet anoniem en verlaat de host nooit. Alleen het aantal nooit eerder geziene apparaten wordt verstuurd (`box.devices.new`).

**Freebox.** Vraag een leestoken aan en keur het daarna goed op de router (rechterpijl van het display, of het scherm van de Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Laat in Freebox OS (Settings › Access management › Applications) het recht “Modify Freebox settings” uit: lezen volstaat.

**Livebox.** Het account `admin` van de interface, met het wachtwoord in een bestand met modus 600. Na een geweigerd wachtwoord wacht de agent 15 minuten voordat hij het opnieuw probeert: de Livebox vergrendelt zijn interface na meerdere mislukkingen.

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

Wat de agent als openstaand naar het internet telt: elke actieve port forward, elke UPnP-mapping, UPnP zelf (elk apparaat op het netwerk kan dan een poort openen), de blootgestelde host (DMZ), toegang op afstand tot de interface van de router, diensten van de router die vanaf het internet bereikbaar zijn (Freebox: toegang op afstand, FTP, VPN, BitTorrent), IPv6-pinholes van de Livebox en een uitgeschakelde IPv6-firewall.

| Metriek of controle | Betekenis |
|---|---|
| `box.can_connect` | Router gelezen (kritiek: router onbereikbaar, wachtwoord of token geweigerd, certificaat gewijzigd) |
| `box.wan`, `box.wan.up` | Internetlijn actief |
| `box.wan.rate_in`, `box.wan.rate_out` | Doorvoer in bytes per seconde (Freebox) |
| `box.temperature`, `box.fan.speed` | Sensoren van de router (Freebox) |
| `box.devices.total`, `box.devices.active` | Aantal apparaten, elke 5 minuten gelezen |
| `box.devices.new` | Apparaten die de agent nog nooit had gezien, geteld gedurende een uur na hun eerste verschijning; de eerste uitlezing legt de lijst vast zonder iets te tellen, en een apparaat dat de router vergeet en opnieuw leert, telt niet mee (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Wat de router openzet, en wat buiten de geaccepteerde referentie valt |

## Hostverdediging

Alleen detectie: de agent blokkeert niets en wijzigt geen firewall.

**Luisterende poorten.** TCP-poorten die luisteren en UDP-poorten die openstaan op een netwerkadres van de host, met hun proces. Loopback (127.0.0.1, ::1) telt niet mee. Een UDP-poort in het efemere bereik is een client (DNS-resolutie, NTP): genegeerd. Een TCP-poort in het efemere bereik verandert bij elke start (RPC, NFS, Windows-diensten): ze wordt gevolgd op de naam van haar proces. “Luisteren op het netwerk” betekent niet “bereikbaar vanaf het internet”: de firewall van de host of de router kan ze sluiten. Ook de clientpoorten van DHCP (68) en DHCPv6 (546) worden genegeerd. Het efemere bereik is dat van het systeem: `ip_local_port_range` op Linux, de TCP- en UDP-instellingen op Windows, die het ver onder 49152 kunnen laten beginnen; op zo’n host telt een nieuwe poort van een proces dat al luistert niet mee, alleen een nieuw luisterend proces telt. Op Windows veranderen de twee gereserveerde UDP-poorten (512 tot 1023) die de NFS-client als System opent bij elke start: ze worden gevolgd als variabele poort van System. Een referentie die agents 0.17.0 tot 0.17.2 hebben vastgelegd, gaat bij de eerste uitlezing van agent 0.17.3 over op deze regels, zonder iets te melden.

**Mislukte authenticaties.** Gelezen in de logboeken die de agent al verzamelt: SSH, geauthenticeerde SMTP van Postfix, IMAP en POP van Dovecot, en op Windows de aanmeldingen van het Security-kanaal (4625 mislukt, 4624 geslaagd). De agent leest deze twee gebeurtenissen standaard, op de host: geen van deze regels wordt verstuurd. Om ze ook in HYPHA terug te vinden, vermeld je het kanaal zelf (voorbeeld hieronder). Mislukkingen die Exchange zonder bronadres registreert (geauthenticeerde SMTP, IMAP en POP) tellen mee voor de globale drempel. Waarschuwing wanneer één adres in het venster boven de drempel komt, of wanneer alle samen boven de globale drempel komen (gedistribueerde aanval). Kritiek wanneer een aanmelding slaagt vanaf een adres dat zojuist had gefaald. Op macOS telt de agent geen mislukte authenticaties: hij leest het uniforme logboek niet.

**Webprobing.** De agent leest de toegangslogboeken van nginx en Apache ter plaatse (formaten common, combined en vhost_combined): er wordt geen regel verstuurd. Een verzoek telt als probe als het gericht is op een gevoelig bestand (`.env`, `.git`, back-ups van configuraties) of een systeembestand (`etc/passwd`), volgens de openbare lijsten van de OWASP Core Rule Set, of als het de mappenboom omhoog klimt (`../`, al dan niet gecodeerd). Bij de start begint het lezen aan het einde van elk logboek. `max_read_mb` begrenst hoeveel één ronde leest.

**Suricata.** Als Suricata op de host draait, wordt elk alarm met hoge ernst een gebeurtenis in HYPHA, gegroepeerd per signatuur, per host die de stroom opende en per doel, hooguit eenmaal per uur. De bewaarde host is degene die de stroom opende, niet de afzender van het pakket dat het alarm veroorzaakte: een server die op je verzoeken antwoordt, wordt nooit als oorsprong genoemd.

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

## Blootstellingsreferentie

Bij de eerste uitlezing stelt de agent een referentie vast: alles wat openstaat wordt geaccepteerd en een gebeurtenis geeft de volledige lijst, zodat niets wat al openstond onopgemerkt blijft. Daarna zet elk open item buiten de referentie de controle (`box.exposure` of `defense.listeners`) op waarschuwing. Het alarm verdwijnt zodra het item sluit, of wanneer je het accepteert op de host van de agent:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Kant-en-klare monitoren en dashboards

Monitorsjablonen: “Router onbereikbaar of lezen geweigerd”, “Internetlijn van de router uitgevallen”, “De router opent iets nieuws naar het internet”, “Router te heet”, “Nieuw apparaat op de router”, “Nieuwe poort luistert op het netwerk”, “Piek in mislukte authenticaties”, “Piek in webprobing”. Kant-en-klare dashboards: “Internetrouter” en “Hostverdediging”. Zie ook [Beveiliging](/nl/docs/security/).

## Beperkingen

Gelezen op echte routers: Freebox Delta (Freebox OS 4.13) en Livebox 7. Nog niet getest op een echte router: een UPnP-mapping (UPnP staat uit op onze routers), de Freebox Pop, Ultra en Pro, en de opdracht `freebox-autoriser`, die een druk op de router vereist (getest tegen een gesimuleerde router). De verdediging meldt; ze garandeert niet dat er geen aanval doorheen komt.
