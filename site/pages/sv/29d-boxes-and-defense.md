---
id: boxes-defense
path: /sv/docs/boxes-and-defense/
title: "Routrar och värdförsvar: Freebox, Livebox, öppna portar, misslyckade autentiseringar, webbsondering"
nav: Routrar och försvar
section: Integrationer
order: 29
updated: 2026-12-04
description: HYPHA läser Freebox eller Livebox skrivskyddat (linje, genomströmning, enheter, allt som routern öppnar mot internet) och bevakar värden - lyssnande portar, toppar av misslyckade autentiseringar, webbsondering, Suricata-larm.
lead: Ta reda på vad din router öppnar mot internet och vad dina servrar lyssnar på, bli varnad när det ändras, se toppar av misslyckade inloggningar och webbsondering. Bara detektering, ingenting blockeras.
---
## Överblick

| Del | Vad agenten läser | Vad som skickas till HYPHA |
|---|---|---|
| Router | Routerns lokala gränssnitt, över HTTPS | Linje, genomströmning, temperaturer, antal enheter, lista över vad routern öppnar |
| Lyssnande portar | Värdens sockets | Portar som lyssnar på en nätverksadress, med sin process |
| Autentisering | Redan insamlade loggar | Antal misslyckanden, adresser över tröskeln, kontot för en inloggning som lyckas direkt efter en topp |
| Webbsondering | Åtkomstloggar, lästa på plats | Antal sonderingar, adresser över tröskeln, tre exempelförfrågningar |

Försvaret är på som standard på varje agent från 0.17.0. En router deklareras i konfigurationen.

## Routrar

HYPHA läser **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution samt Pro om dess lokala gränssnitt är öppet) och **Livebox** (kontrollerad på en Livebox 7). Routrar från Bouygues Telecom och SFR stöds inte ännu. Agenten körs på en maskin i routerns nätverk: den installeras inte i routern.

Läsningen sker över HTTPS. Routerns certifikat är inte signerat av någon offentlig myndighet: vid första kontakten fäster agenten (pinning) nyckeln för den utfärdare som signerar det (eller för certifikatet självt) och dess namn, och nekar sedan alla andra certifikat. En händelse ”Box certificate pinned” meddelar det.

Det som lämnar ditt nätverk: linjens tillstånd, genomströmning, temperaturer, **antalet** anslutna och aktiva enheter samt listan över vad routern öppnar mot internet, med för varje öppning porten, den lokala adress den pekar på och regelns beskrivning. Aldrig routerns publika adress och inte heller listan över anslutna enheter: deras namn, adresser och MAC-adresser stannar hos dig. För att känna igen en enhet som den redan har sett behåller agenten på värden en saltad hash av varje MAC-adress (filen `appareils-<box>.json` i tillståndskatalogen, glöms bort efter 180 dagar utan att enheten har setts): en hash av en MAC-adress är inte anonym, och den lämnar aldrig värden. Bara antalet enheter som aldrig har setts tidigare skickas (`box.devices.new`).

**Freebox.** Begär en lästoken och godkänn den sedan på routern (högerpilen på displayen, eller Freeboxens skärm):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

I Freebox OS (Settings › Access management › Applications) låter du rättigheten ”Modify Freebox settings” vara avstängd: läsning räcker.

**Livebox.** Gränssnittets konto `admin`, med lösenordet i en fil med läge 600. Efter ett nekat lösenord väntar agenten 15 minuter innan den försöker igen: Livebox spärrar sitt gränssnitt efter flera misslyckanden.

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

Det agenten räknar som öppet mot internet: varje aktiv port forward, varje UPnP-mappning, UPnP självt (vilken enhet som helst i nätverket kan då öppna en port), den exponerade värden (DMZ), fjärråtkomst till routerns gränssnitt, routertjänster som kan nås från internet (Freebox: fjärråtkomst, FTP, VPN, BitTorrent), IPv6-pinholes i Livebox och en avstängd IPv6-brandvägg.

| Mätvärde eller kontroll | Betydelse |
|---|---|
| `box.can_connect` | Routern läst (kritisk: routern onåbar, lösenord eller token nekat, certifikatet ändrat) |
| `box.wan`, `box.wan.up` | Internetlinjen uppe |
| `box.wan.rate_in`, `box.wan.rate_out` | Genomströmning i byte per sekund (Freebox) |
| `box.temperature`, `box.fan.speed` | Routerns sensorer (Freebox) |
| `box.devices.total`, `box.devices.active` | Antal enheter, läst var 5:e minut |
| `box.devices.new` | Enheter som agenten aldrig hade sett, räknade under en timme efter att de först dök upp; den första avläsningen sparar listan utan att räkna något, och en enhet som routern glömmer och lär sig igen räknas inte (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Vad routern öppnar, och vad som ligger utanför den godkända referensen |

## Värdförsvar

Bara detektering: agenten blockerar ingenting och ändrar ingen brandvägg.

**Lyssnande portar.** TCP-portar som lyssnar och UDP-portar som är öppna på en nätverksadress på värden, med sin process. Loopback (127.0.0.1, ::1) räknas inte. En UDP-port i det efemära intervallet är en klient (DNS-uppslag, NTP): ignoreras. En TCP-port i det efemära intervallet ändras vid varje start (RPC, NFS, Windows-tjänster): den följs via sitt processnamn. ”Lyssnar på nätverket” betyder inte ”nåbar från internet”: värdens brandvägg eller routern kan stänga den. Klientportarna för DHCP (68) och DHCPv6 (546) ignoreras också. Det efemära intervallet är systemets: `ip_local_port_range` på Linux, TCP- och UDP-inställningarna på Windows, som kan låta det börja långt under 49152; på en sådan värd räknas inte en ny port hos en process som redan lyssnar, bara en ny lyssnande process. På Windows ändras de två reserverade UDP-portarna (512 till 1023) som NFS-klienten öppnar som System vid varje start: de följs som en variabel port för System. En referens som har satts av agenterna 0.17.0 till 0.17.2 går över till dessa regler vid den första avläsningen från agent 0.17.3, utan att något meddelas.

**Misslyckade autentiseringar.** Läses i de loggar agenten redan samlar in: SSH, autentiserad SMTP i Postfix, IMAP och POP i Dovecot, och på Windows inloggningarna i kanalen Security (4625 misslyckad, 4624 lyckad). Agenten läser dessa två händelser som standard, på värden: ingen av raderna skickas. För att hitta dem även i HYPHA anger du kanalen själv (exempel nedan). Misslyckanden som Exchange registrerar utan källadress (autentiserad SMTP, IMAP och POP) räknas mot den globala tröskeln. Varning när en adress går över tröskeln i fönstret, eller när alla tillsammans går över den globala tröskeln (distribuerad attack). Kritisk när en inloggning lyckas från en adress som just hade misslyckats. På macOS räknar agenten inte misslyckade autentiseringar: den läser inte den enhetliga loggen.

**Webbsondering.** Agenten läser åtkomstloggarna för nginx och Apache på plats (formaten common, combined och vhost_combined): ingen rad skickas. En förfrågan räknas som sondering om den riktar sig mot en känslig fil (`.env`, `.git`, säkerhetskopior av konfigurationer) eller en systemfil (`etc/passwd`), enligt de offentliga listorna i OWASP Core Rule Set, eller om den klättrar uppåt i katalogträdet (`../`, kodat eller inte). Vid start börjar läsningen i slutet av varje logg. `max_read_mb` begränsar hur mycket ett varv läser.

**Suricata.** Om Suricata körs på värden blir varje larm med hög allvarlighetsgrad en händelse i HYPHA, grupperad per signatur, per värd som öppnade flödet och per mål, högst en gång i timmen. Den värd som behålls är den som öppnade flödet, inte avsändaren av paketet som utlöste larmet: en server som svarar på dina förfrågningar pekas aldrig ut som ursprung.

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

## Exponeringsreferens

Vid första avläsningen fastställer agenten en referens: allt som är öppet godkänns, och en händelse ger hela listan så att inget som redan var öppet går obemärkt förbi. Därefter försätter varje öppet objekt utanför referensen kontrollen (`box.exposure` eller `defense.listeners`) i varning. Larmet försvinner så snart objektet stängs, eller när du godkänner det på agentens värd:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Färdiga övervakare och instrumentpaneler

Övervakarmallar: ”Routern onåbar eller läsning nekad”, ”Routerns internetlinje nere”, ”Routern öppnar något nytt mot internet”, ”Routern för varm”, ”Ny enhet på routern”, ”Ny port lyssnar på nätverket”, ”Topp av misslyckade autentiseringar”, ”Topp av webbsondering”. Färdiga instrumentpaneler: ”Internetrouter” och ”Värdförsvar”. Se även [Säkerhet](/sv/docs/security/).

## Begränsningar

Läst på riktiga routrar: Freebox Delta (Freebox OS 4.13) och Livebox 7. Ännu inte testat på en riktig router: en UPnP-mappning (UPnP är avstängt på våra routrar), Freebox Pop, Ultra och Pro samt kommandot `freebox-autoriser`, som kräver ett tryck på routern (testat mot en simulerad router). Försvaret rapporterar; det garanterar inte att ingen attack tar sig igenom.
