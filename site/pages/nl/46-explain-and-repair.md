---
id: explain
path: /nl/docs/explain-and-repair/
title: Uitleg bij een storing en herstel met één klik
nav: Uitleggen en herstellen
section: Alarmeren en handelen
order: 46
updated: 2026-11-19
description: Hoe HYPHA een storing uitlegt met het bewijs erbij, in jouw taal, met het AI-model van S33D, en daarna een benoemde actie voorstelt die je met één klik goedkeurt en die de agent uitvoert.
lead: "HYPHA vertelt je wat er gebeurt, de waarschijnlijke oorzaak met het bewijs, de oplossing. Is de oplossing een bekende actie, dan stelt HYPHA die voor: een mens keurt goed, de agent voert uit."
---
{{video:4-alerte-expliquee}}

## Uitleggen

De knop **Uitleggen** staat bij een alarm (weergave Problemen, overzicht, monitoren), op de pagina van een host, in de details van een logregel, bij een trace en bij een applicatiefout.

HYPHA verzamelt dan, binnen de omgeving en voor het betreffende object:

- de host: systeem, cores, geheugen, tags, laatste contact;
- de monitor: query, drempels, status, waarde en de tien laatste wijzigingen;
- de controles van de host die niet OK zijn;
- de logboeken van de afgelopen 30 minuten, fouten eerst, herhaalde berichten gegroepeerd;
- de gebeurtenissen van de afgelopen 24 uur;
- de metrieken van de afgelopen 30 minuten, samengevat (CPU, geheugen, load, schijven, swap, netwerk);
- de zwaarst belastende processen;
- bij een trace de spans met fouten en het kritieke pad.

Het model antwoordt in vier delen: **Wat er gebeurt**, **Waarschijnlijke oorzaak** (met het bewijs: een logregel, een gemeten waarde), **Oplossing** (opdrachten voor het systeem van de host), **Voorkomen**. Het mag niets verzinnen; als het bewijs niet volstaat, zegt het dat en geeft het aan wat je moet nagaan. Het paneel toont ook het gebruikte model, de duur en de gelezen context.

### Waar het model draait

- **Gehoste dienst**: op de GPU-servers van S33D, in Frankrijk. Gegevens die naar het model gaan, belanden bij geen enkele derde partij.
- **Zelf hosten**: op je eigen modelserver in Ollama-stijl (`HYPHA_LLM_URL`). Zonder modelserver verschijnt de knop niet.

Limiet: 60 uitleggen per uur per omgeving; het aantal per maand hangt af van het abonnement (zie [prijzen](/nl/pricing/)).

## Herstellen met één klik

HYPHA leest het onderdeel **Oplossing** opnieuw. Vindt het een actie die het kent (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), dan stelt het die voor als knop, bijvoorbeeld “shop-worker.service herstarten op web-01”, onder twee voorwaarden: de agent van de host accepteert die actie, en de unit of service bestaat op de host.

1. Een klik opent een bevestiging: actie, host, reden.
2. Ben je beheerder, dan wordt de actie in dezelfde stap aangemaakt en goedgekeurd. Anders wacht ze op de goedkeuring van een beheerder in **Instellingen › Acties**. Vereist je organisatie goedkeuring door iemand anders dan de auteur, dan wacht de actie altijd op een tweede beheerder.
3. De agent ontvangt de actie via zijn controlekanaal, controleert of ze is toegestaan, voert ze uit en stuurt daarna de exitcode en de uitvoer terug.
4. De opvolging is live: in afwachting, verzonden, bezig, geslaagd of mislukt. De agent stuurt meteen de status van de unit.

Een niet-goedgekeurde actie vervalt na een uur; een goedgekeurde actie die de agent niet heeft opgehaald, vervalt na 10 minuten. Alles gaat naar het [auditlogboek](/nl/docs/accounts-and-roles/#audit-log).

## Goedkeuring en handtekening

- **Een persoon, geen sleutel.** Een actie goedkeuren of afwijzen vereist een in de interface geopende sessie: een applicatiesleutel, zelfs een die door een beheerder is aangemaakt, wordt geweigerd.
- **Vier ogen.** **Instellingen › Acties › Goedkeuring door iemand anders dan de auteur vereisen**: standaard uit (een alleenstaande beheerder herstelt met één klik); als het aan staat, kan de auteur van een actie die niet zelf goedkeuren.
- **Handtekening.** Elke goedgekeurde actie wordt ondertekend met de goedkeuringssleutel van je organisatie. De agent controleert de handtekening met de sleutel die hij heeft vastgezet en voert alleen uit wat is ondertekend: een niet-ondertekende actie, een onjuiste handtekening of een actie voor een andere agent wordt geweigerd, met de reden.

Zet de sleutel vast in de configuratie van elke agent (aanbevolen): `signing_key: "<public key in base64>"` in het blok `actions`. Hij staat, kant-en-klaar om te kopiëren, in **Instellingen › Acties**.

Zonder `signing_key` zet de agent de eerste sleutel vast die de server aankondigt en bewaart die in zijn statusmap (`actions_signing_key.json`). Een agent met een vastgezette sleutel weigert elke actie die die sleutel niet heeft ondertekend. Bij zelf hosten vereist ondertekenen `HYPHA_SECRET`: zonder die waarde gaan acties ongetekend de deur uit, zoals voorheen.

## Wat de agent accepteert

Acties staan **standaard uit**. Op elke host bepaal je zelf:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Geen vrije opdracht: alleen benoemde acties (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Een actie buiten de lijst, een verboden service of een verlopen actie worden door de agent geweigerd, met de reden.
- De eigen service van de agent wordt nooit aangeraakt.
- Een script wordt aangeduid met zijn naam; het pad komt uit de configuratie van de agent, nooit van de server. Het draait zonder argumenten, de uitvoer is beperkt tot 64 KiB.
- Een script draait alleen als niemand behalve de beheerder het kan vervangen: op Linux in bezit van root, en noch het bestand noch een map tot aan `/` beschrijfbaar voor de groep of voor iedereen; op Windows zijn het bestand en zijn mappen alleen beschrijfbaar voor SYSTEM, Administrators of TrustedInstaller.
- Op Windows verbiedt `deny_services` standaard ook `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` en `WinRM`, en de regels gelden voor de echte naam van de service, ook als die met zijn weergavenaam wordt opgevraagd.
- In een container zijn acties op de services van de host niet beschikbaar.

Een actie kan ook met de hand worden voorgesteld, via het voorstelformulier (actie, unit of script, reden) of de [API](/nl/docs/api/). Geschiedenis en openstaande acties staan in **Instellingen › Acties**.
