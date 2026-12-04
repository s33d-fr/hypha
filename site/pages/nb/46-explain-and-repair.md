---
id: explain
path: /nb/docs/explain-and-repair/
title: Forklaring av en driftsstans og utbedring med ett klikk
nav: Forklar og utbedre
section: Varsle og handle
order: 46
updated: 2026-11-19
description: Slik forklarer HYPHA en driftsstans med bevisene, på ditt språk, med KI-modellen til S33D, og foreslår deretter en navngitt handling som du godkjenner med ett klikk og som agenten kjører.
lead: "HYPHA forteller deg hva som skjer, den sannsynlige årsaken med bevisene og utbedringen. Når utbedringen er en kjent handling, foreslår HYPHA den: et menneske godkjenner, agenten kjører."
---
{{video:4-alerte-expliquee}}

## Forklar

Knappen **Forklar** finnes på en alarm (problemvisningen, oversikten, overvåkerne), på en vertsside, i detaljene til en logglinje, på en sporing og på en applikasjonsfeil.

HYPHA samler deretter, innenfor arbeidsområdet og for objektet det gjelder:

- verten: system, kjerner, minne, tagger, siste kontakt;
- overvåkeren: spørring, terskler, tilstand, verdi og de ti siste endringene;
- vertens kontroller som ikke er OK;
- loggene fra de siste 30 minuttene, feil først, gjentatte meldinger gruppert;
- hendelsene fra de siste 24 timene;
- metrikkene fra de siste 30 minuttene, sammenfattet (CPU, minne, belastning, disker, swap, nettverk);
- de mest krevende prosessene;
- for en sporing, feil-spanene og den kritiske banen.

Modellen svarer i fire deler: **Hva som skjer**, **Sannsynlig årsak** (med bevisene: en logglinje, en målt verdi), **Utbedring** (kommandoer for vertens system), **Hindre at det skjer igjen**. Den skal ikke finne på noe; hvis bevisene ikke rekker, sier den fra og oppgir hva du bør kontrollere. Panelet viser også modellen som ble brukt, varigheten og konteksten som ble lest.

### Hvor modellen kjører

- **Driftet tjeneste**: på GPU-serverne til S33D, i Frankrike. Data som sendes til modellen går ikke til noen tredjepart.
- **Egendriftet**: på din egen modellserver av Ollama-typen (`HYPHA_LLM_URL`). Uten modellserver vises ikke knappen.

Grense: 60 forklaringer per time og arbeidsområde; antallet per måned avhenger av abonnementet (se [priser](/nb/pricing/)).

## Utbedring med ett klikk

HYPHA leser delen **Utbedring** på nytt. Hvis den finner en handling den kjenner (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), foreslår den den som en knapp, for eksempel «Start shop-worker.service på nytt på web-01», på to vilkår: vertens agent godtar handlingen, og enheten eller tjenesten finnes på verten.

1. Et klikk åpner en bekreftelse: handling, vert, begrunnelse.
2. Hvis du er administrator, opprettes og godkjennes handlingen i ett steg. Ellers venter den på godkjenning fra en administrator i **Innstillinger › Handlinger**. Hvis organisasjonen din krever godkjenning fra en annen enn forfatteren, venter handlingen alltid på en annen administrator.
3. Agenten mottar den gjennom kontrollkanalen sin, kontrollerer at den er tillatt, kjører den og returnerer deretter avslutningskoden og utdataene.
4. Oppfølgingen skjer i sanntid: venter, sendt, kjører, vellykket eller mislykket. Agenten sender enhetens tilstand med en gang.

En handling som ikke er godkjent, utløper etter én time; en godkjent handling som agenten ikke har hentet, utløper etter 10 minutter. Alt går til [revisjonsloggen](/nb/docs/accounts-and-roles/#audit-log).

## Godkjenning og signatur

- **Et menneske, ikke en nøkkel.** For å godkjenne eller avvise en handling kreves en økt åpnet i grensesnittet: en applikasjonsnøkkel, selv en opprettet av en administrator, blir avvist.
- **Fire øyne.** **Innstillinger › Handlinger › Krev godkjenning fra en annen enn forfatteren**: av som standard (en enslig administrator utbedrer med ett klikk); når den er på, kan forfatteren av en handling ikke godkjenne den.
- **Signatur.** Hver godkjente handling signeres med godkjenningsnøkkelen til organisasjonen din. Agenten kontrollerer signaturen med nøkkelen den har festet, og kjører deretter bare det som er signert: en usignert handling, en feil signatur eller en handling beregnet på en annen agent blir avvist, med årsaken.

Fest nøkkelen i konfigurasjonen til hver agent (anbefalt): `signing_key: "<public key in base64>"` i blokken `actions`. Den vises, klar til å kopieres, i **Innstillinger › Handlinger**.

Uten `signing_key` fester agenten den første nøkkelen serveren kunngjør, og beholder den i tilstandsmappen sin (`actions_signing_key.json`). En agent med festet nøkkel avviser enhver handling som ikke er signert med den nøkkelen. Ved egendrift krever signering `HYPHA_SECRET`: uten den går handlingene ut usignert, som før.

## Hva agenten godtar

Handlinger er **av som standard**. På hver vert bestemmer du selv:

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

- Ingen fri kommando: bare navngitte handlinger (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- En handling utenfor listen, en forbudt tjeneste eller en utløpt handling blir avvist av agenten, med årsaken.
- Agentens egen tjeneste berøres aldri.
- Et skript angis med navnet sitt; stien kommer fra agentens konfigurasjon, aldri fra serveren. Det kjøres uten argumenter, og utdataene begrenses til 64 KiB.
- Et skript kjøres bare hvis ingen andre enn administratoren kan erstatte det: på Linux eid av root, og verken filen eller noen mappe helt opp til `/` kan skrives av gruppen eller av alle; på Windows kan filen og mappene bare skrives av SYSTEM, Administrators eller TrustedInstaller.
- På Windows forbyr `deny_services` som standard også `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` og `WinRM`, og reglene gjelder det virkelige navnet på tjenesten, selv når den er forespurt med visningsnavnet.
- I en container er ikke handlinger på vertens tjenester tilgjengelige.

En handling kan også foreslås manuelt, gjennom forslagsskjemaet (handling, enhet eller skript, begrunnelse) eller [API-et](/nb/docs/api/). Historikk og ventende handlinger finner du i **Innstillinger › Handlinger**.
