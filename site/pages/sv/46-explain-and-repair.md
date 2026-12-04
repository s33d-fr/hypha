---
id: explain
path: /sv/docs/explain-and-repair/
title: Förklaring av ett avbrott och reparation med ett klick
nav: Förklara och reparera
section: Larma och agera
order: 46
updated: 2026-11-19
description: Så förklarar HYPHA ett avbrott med sina belägg, på ditt språk, med S33D:s AI-modell, och föreslår sedan en namngiven åtgärd som du godkänner med ett klick och som agenten kör.
lead: "HYPHA berättar vad som händer, den troliga orsaken med belägg och åtgärden. När åtgärden är en känd åtgärd föreslår HYPHA den: en människa godkänner, agenten kör."
---
{{video:4-alerte-expliquee}}

## Förklara

Knappen **Förklara** finns på ett larm (vyn Problem, översikten, övervakarna), på en värds sida, i detaljerna för en loggrad, på en spårning och på ett programfel.

HYPHA samlar då, inom miljön och för det aktuella objektet:

- värden: system, kärnor, minne, taggar, senaste kontakt;
- övervakaren: fråga, tröskelvärden, tillstånd, värde och de tio senaste ändringarna;
- värdens kontroller som inte är OK;
- dess loggar från de senaste 30 minuterna, fel först, upprepade meddelanden grupperade;
- dess händelser från de senaste 24 timmarna;
- dess mätvärden från de senaste 30 minuterna, sammanfattade (CPU, minne, belastning, diskar, swap, nätverk);
- dess mest krävande processer;
- för en spårning, felspannen och den kritiska vägen.

Modellen svarar i fyra delar: **Vad som händer**, **Trolig orsak** (med belägg: en loggrad, ett uppmätt värde), **Åtgärd** (kommandon för värdens system), **Förebygga det**. Den får inte hitta på något; räcker inte beläggen säger den det och anger vad du bör kontrollera. Panelen visar också vilken modell som användes, varaktigheten och den inlästa kontexten.

### Var modellen körs

- **Hostad tjänst**: på S33D:s GPU-servrar, i Frankrike. Data som skickas till modellen går inte till någon tredje part.
- **Egen drift**: på din egen modellserver av Ollama-typ (`HYPHA_LLM_URL`). Utan modellserver visas inte knappen.

Gräns: 60 förklaringar per timme och miljö; antalet per månad beror på planen (se [priser](/sv/pricing/)).

## Reparera med ett klick

HYPHA läser delen **Åtgärd** igen. Hittar den en åtgärd den känner till (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`) föreslår den den som en knapp, till exempel ”Starta om shop-worker.service på web-01”, på två villkor: värdens agent godtar åtgärden, och enheten eller tjänsten finns på värden.

1. Ett klick öppnar en bekräftelse: åtgärd, värd, orsak.
2. Är du administratör skapas och godkänns åtgärden i samma steg. Annars väntar den på en administratörs godkännande i **Inställningar › Åtgärder**. Kräver din organisation godkännande av någon annan än upphovspersonen väntar åtgärden alltid på en andra administratör.
3. Agenten tar emot den via sin kontrollkanal, kontrollerar att den är tillåten, kör den och returnerar sedan slutkoden och utdata.
4. Uppföljningen är live: väntande, skickad, pågående, lyckad eller misslyckad. Agenten skickar enhetens tillstånd direkt.

En ogodkänd åtgärd upphör att gälla efter en timme; en godkänd åtgärd som agenten inte har hämtat upphör att gälla efter 10 minuter. Allt hamnar i [granskningsloggen](/sv/docs/accounts-and-roles/#audit-log).

## Godkännande och signatur

- **En person, inte en nyckel.** Att godkänna eller avslå en åtgärd kräver en session som är öppnad i gränssnittet: en programnyckel, även en som skapats av en administratör, avvisas.
- **Fyra ögon.** **Inställningar › Åtgärder › Kräv godkännande av någon annan än upphovspersonen**: avstängt som standard (en ensam administratör reparerar med ett klick); när det är på kan upphovspersonen till en åtgärd inte godkänna den.
- **Signatur.** Varje godkänd åtgärd signeras med din organisations godkännandenyckel. Agenten kontrollerar signaturen med den nyckel den har fäst och kör bara det som är signerat: en osignerad åtgärd, en felaktig signatur eller en åtgärd avsedd för en annan agent avvisas, med orsaken.

Fäst nyckeln i varje agents konfiguration (rekommenderas): `signing_key: "<public key in base64>"` i blocket `actions`. Den visas, färdig att kopiera, i **Inställningar › Åtgärder**.

Utan `signing_key` fäster agenten den första nyckel som servern tillkännager och sparar den i sin tillståndsmapp (`actions_signing_key.json`). En agent med en fäst nyckel avvisar varje åtgärd som den nyckeln inte har signerat. Vid egen drift kräver signering `HYPHA_SECRET`: utan det går åtgärder ut osignerade, som tidigare.

## Vad agenten godtar

Åtgärder är **avstängda som standard**. På varje värd bestämmer du själv:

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

- Inget fritt kommando: bara namngivna åtgärder (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- En åtgärd utanför listan, en förbjuden tjänst eller en utgången åtgärd avvisas av agenten, med orsaken.
- Agentens egen tjänst rörs aldrig.
- Ett skript anges med sitt namn; sökvägen kommer från agentens konfiguration, aldrig från servern. Det körs utan argument och dess utdata begränsas till 64 KiB.
- Ett skript körs bara om ingen utom administratören kan ersätta det: på Linux ägt av root, och varken filen eller någon mapp ända upp till `/` skrivbar för gruppen eller för alla; på Windows är filen och dess mappar skrivbara bara för SYSTEM, Administrators eller TrustedInstaller.
- På Windows förbjuder `deny_services` som standard också `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` och `WinRM`, och reglerna gäller tjänstens verkliga namn, även när den begärs med sitt visningsnamn.
- I en container är åtgärder på värdens tjänster inte tillgängliga.

En åtgärd kan också föreslås manuellt, via förslagsformuläret (åtgärd, enhet eller skript, orsak) eller [API:et](/sv/docs/api/). Historik och väntande åtgärder finns i **Inställningar › Åtgärder**.
