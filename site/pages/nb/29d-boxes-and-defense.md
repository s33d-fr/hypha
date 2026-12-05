---
id: boxes-defense
path: /nb/docs/boxes-and-defense/
title: "Rutere og vertsforsvar: Freebox, Livebox, åpne porter, mislykkede autentiseringer, web-proving"
nav: Rutere og forsvar
section: Integrasjoner
order: 29
updated: 2026-12-04
description: HYPHA leser Freebox eller Livebox skrivebeskyttet (linje, gjennomstrømning, enheter, alt ruteren åpner mot Internett) og overvåker verten - lyttende porter, byger av mislykkede autentiseringer, web-proving, Suricata-alarmer.
lead: "Vit hva ruteren din åpner mot Internett og hva serverne dine lytter på, bli varslet når det endrer seg, se byger av mislykkede pålogginger og web-proving. Bare deteksjon, ingenting blokkeres."
---
## Oversikt

| Del | Hva agenten leser | Hva som sendes til HYPHA |
|---|---|---|
| Ruter | Ruterens lokale grensesnitt, over HTTPS | Linje, gjennomstrømning, temperaturer, antall enheter, liste over det ruteren åpner |
| Lyttende porter | Vertens sockets | Porter som lytter på en nettverksadresse, med prosessen deres |
| Autentisering | Logger som allerede er samlet inn | Antall feil, adresser over terskelen, kontoen til en pålogging som lykkes rett etter en byge |
| Web-proving | Tilgangslogger, lest på stedet | Antall prober, adresser over terskelen, tre eksempelforespørsler |

Forsvaret er slått på som standard på hver agent fra 0.17.0. En ruter deklareres i konfigurasjonen.

## Rutere

HYPHA leser **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, og Pro hvis det lokale grensesnittet er åpent) og **Livebox** (kontrollert på en Livebox 7). Rutere fra Bouygues Telecom og SFR støttes ikke ennå. Agenten kjører på en maskin i ruterens nettverk: den installeres ikke i ruteren.

Lesingene går over HTTPS. Ruterens sertifikat er signert av ingen offentlig autoritet: ved første kontakt fester agenten nøkkelen til autoriteten som signerer det (eller til selve sertifikatet) og navnet, og avviser deretter alle andre sertifikater. En hendelse som melder at ruterens sertifikat er festet, forteller det.

Det som forlater nettverket ditt: linjetilstand, gjennomstrømning, temperaturer, **antallet** tilkoblede og aktive enheter, og listen over det ruteren åpner mot Internett, med port, lokal adresse den peker på og regelens beskrivelse for hver åpning. Aldri ruterens offentlige adresse, heller ikke listen over tilkoblede enheter: navnene, adressene og MAC-adressene deres blir hos deg. For å kjenne igjen en enhet den allerede har sett, beholder agenten på verten en saltet hash av hver MAC-adresse (filen `appareils-<box>.json` i tilstandsmappen, glemt etter 180 dager uten at enheten er sett): en hash av en MAC-adresse er ikke anonym, og den forlater aldri verten. Bare antallet enheter som aldri er sett før, sendes (`box.devices.new`).

**Freebox.** Be om en lesetoken, og godkjenn den deretter på ruteren (høyre pil på displayet, eller Freebox-skjermen):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

La rettigheten «Modify Freebox settings» stå av i Freebox OS (Settings › Access management › Applications): lesing er nok.

**Livebox.** Kontoen `admin` i grensesnittet, med passordet i en fil med modus 600. Etter et avvist passord venter agenten 15 minutter før den prøver på nytt: Livebox låser grensesnittet sitt etter flere feil.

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

Det agenten teller som åpent mot Internett: hver aktive portviderekobling, hver UPnP-tilordning, UPnP selv (alle enheter i nettverket kan da åpne en port), den eksponerte verten (DMZ), fjerntilgang til ruterens grensesnitt, ruterens tjenester som kan nås fra Internett (Freebox: fjerntilgang, FTP, VPN, BitTorrent), IPv6-pinholes i Livebox, og en deaktivert IPv6-brannmur.

| Metrikk eller kontroll | Betydning |
|---|---|
| `box.can_connect` | Ruteren lest (kritisk: ruter utilgjengelig, passord eller token avvist, sertifikat endret) |
| `box.wan`, `box.wan.up` | Internettlinjen er oppe |
| `box.wan.rate_in`, `box.wan.rate_out` | Gjennomstrømning i byte per sekund (Freebox) |
| `box.temperature`, `box.fan.speed` | Ruterens sensorer (Freebox) |
| `box.devices.total`, `box.devices.active` | Antall enheter, lest hvert 5. minutt |
| `box.devices.new` | Enheter agenten aldri hadde sett, telt i én time etter at de først dukket opp; den første avlesningen registrerer listen uten å telle noe, og en enhet som ruteren glemmer og lærer på nytt, teller ikke (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Det ruteren åpner, og det som ligger utenfor den godtatte referansen |

## Vertsforsvar

Bare deteksjon: agenten blokkerer ingenting og endrer ingen brannmur.

**Lyttende porter.** TCP-porter som lytter og UDP-porter som er åpne på en nettverksadresse på verten, med prosessen deres. Loopback (127.0.0.1, ::1) teller ikke. En UDP-port i det efemere området er en klient (DNS-oppslag, NTP): ignorert. En TCP-port i det efemere området endres ved hver start (RPC, NFS, Windows-tjenester): den følges etter prosessnavnet. «Lytter på nettverket» betyr ikke «nåbar fra Internett»: vertens brannmur eller ruteren kan stenge den. Klientportene for DHCP (68) og DHCPv6 (546) ignoreres også. Det efemere området er systemets: `ip_local_port_range` på Linux, TCP- og UDP-innstillingene på Windows, som kan la det starte godt under 49152; på en slik vert teller ikke en ny port for en prosess som allerede lytter, bare en ny lyttende prosess. På Windows endres de to reserverte UDP-portene (512 til 1023) som NFS-klienten åpner som System, ved hver start: de følges som en variabel port for System. En referanse satt av agentene 0.17.0 til 0.17.2 går over til disse reglene ved den første avlesningen fra agent 0.17.3, uten å varsle noe.

**Mislykkede autentiseringer.** Leses i loggene agenten allerede samler inn: SSH, autentisert SMTP i Postfix, IMAP og POP i Dovecot, og på Windows pålogginger i Security-kanalen (4625 mislykket, 4624 vellykket). Agenten leser disse to hendelsene som standard, på verten: ingen av disse linjene sendes. For å finne dem i HYPHA også, list kanalen selv (eksempel nedenfor). Feil som Exchange registrerer uten kildeadresse (autentisert SMTP, IMAP og POP) teller mot den globale terskelen. Advarsel når én adresse går over terskelen i vinduet, eller når alle til sammen går over den globale terskelen (distribuert angrep). Kritisk når en pålogging lykkes fra en adresse som nettopp hadde feilet. På macOS teller ikke agenten mislykkede autentiseringer: den leser ikke den enhetlige loggen.

**Web-proving.** Agenten leser tilgangsloggene til nginx og Apache på stedet (formatene common, combined og vhost_combined): ingen linje sendes. En forespørsel teller som en probe hvis den peker på en sensitiv fil (`.env`, `.git`, sikkerhetskopier av konfigurasjon) eller en systemfil (`etc/passwd`), etter de offentlige listene til OWASP Core Rule Set, eller hvis den klatrer opp i mappetreet (`../`, kodet eller ikke). Ved start begynner lesingen på slutten av hver logg. `max_read_mb` begrenser hvor mye ett gjennomløp leser.

**Suricata.** Hvis Suricata kjører på verten, blir hver alarm med høy alvorlighetsgrad en HYPHA-hendelse, gruppert etter signatur, etter verten som åpnet flyten og etter mål, høyst én gang i timen. Verten som beholdes er den som åpnet flyten, ikke avsenderen av den alarmerte pakken: en server som svarer på forespørslene dine, blir aldri nevnt som opphav.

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

## Referanse for eksponering

Ved første avlesning fastsetter agenten en referanse: alt som er åpent godtas, og en hendelse gir hele listen, slik at ingenting som allerede er åpent går usett. Deretter setter alle åpne elementer utenfor referansen kontrollen (`box.exposure` eller `defense.listeners`) i advarsel. Alarmen forsvinner så snart elementet lukkes, eller når du godtar det på agentens vert:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Ferdige overvåkere og dashbord

Overvåkingsmaler: «Ruter utilgjengelig eller lesing avvist», «Ruterens Internettlinje nede», «Ruteren åpner noe nytt mot Internett», «Ruter for varm», «Ny enhet på ruteren», «Ny port lytter på nettverket», «Byge av mislykkede autentiseringer», «Byge av web-proving». Ferdige dashbord: «Ruter» og «Vertsforsvar». Se også [Sikkerhet](/nb/docs/security/).

## Begrensninger

Lest på ekte rutere: Freebox Delta (Freebox OS 4.13) og Livebox 7. Ennå ikke testet på en ekte ruter: en UPnP-tilordning (UPnP er av på ruterne våre), Freebox Pop, Ultra og Pro, og kommandoen `freebox-autoriser`, som krever et trykk på ruteren (testet mot en simulert ruter). Forsvaret rapporterer; det garanterer ikke at ingen angrep kommer gjennom.
