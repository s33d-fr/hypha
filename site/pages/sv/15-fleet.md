---
id: fleet
path: /sv/docs/fleet/
title: Agentserverpark och signerade uppdateringar
nav: Serverpark och uppdateringar
section: Installera agenten
order: 15
updated: 2026-11-19
description: Följ versionen och tillståndet för varje agent och uppdatera en hel serverpark från gränssnittet, med signerade och verifierade binärfiler.
lead: Välj en målversion i gränssnittet, så uppdaterar sig varje agent själv efter att ha kontrollerat binärfilens signatur.
---
## Sidan Agenter

**Inställningar › Agenter** listar varje agent: värd, version (färgad när den ligger efter), system, senaste kontakt, tillstånd för varje insamlare och integration, förmågor (åtgärder, privata syntetiska tester, automatisk uppdatering, SNMP-enheter) och senaste fel.

## Kontrollkanalen

Agenten frågar servern var 30:e sekund (`control.interval`). Den läser sin målversion, godkända åtgärder och de syntetiska tester som tilldelats den. Servern ansluter aldrig till agenten: ingen port öppnas på dina maskiner.

## Uppdatera en serverpark

1. Ange `auto_update: true` i konfigurationen för de berörda agenterna.
2. I **Inställningar › Agenter** väljer du en agent, flera eller hela serverparken för ett system och väljer sedan målversionen.
3. Följ tillståndet live: nedladdning, verifiering, installation och sedan den nya versionen vid nästa kontakt.

Vid varje uppdatering gör agenten följande:

1. den laddar ned `SHA256SUMS` och dess signatur `SHA256SUMS.sig` från `<url>/install/`;
2. den kontrollerar **ed25519**-signaturen med den publika nyckel som är inbyggd i agenten;
3. den laddar ned binärfilen för sin plattform och kontrollerar dess SHA-256-summa;
4. den kör den nya binärfilen för att kontrollera dess version och den aktuella konfigurationen;
5. den installerar den och startar sedan om: på Linux via systemd, på Windows via en fristående process.

En saknad eller felaktig signatur stoppar allt: agenten behåller sin binärfil och rapporterar misslyckandet. Den signerade `SHA256SUMS` måste lista `version.txt`: en release utan den raden vägras. Ett misslyckande försöks igen en timme senare, högst tre gånger.

Automatiska uppdateringar går aldrig tillbaka till en äldre version: ett mål som är lägre än den körande versionen vägras (”downgrade refused” i kolumnen Uppdatering). För att gå tillbaka föreslår och godkänner du åtgärden **Uppdatera agenten** mot den versionen.

Att ange en målversion kräver en session som är öppnad i gränssnittet: en applikationsnyckel vägras (403).

På Linux förblir `/usr` skrivskyddad för agenten: den förbereder den verifierade binärfilen under `/var/lib/hypha`, och nästa start av enheten kontrollerar signaturen igen och installerar den.

I en container uppdaterar agenten aldrig sig själv: ändra avbildens version.

## Antivirus och automatiska uppdateringar

Innan en ny version installeras kör agenten den nedladdade binärfilen en gång (`version`, sedan `check-config`). Vissa antivirusprodukter håller kvar den första starten av en okänd körbar fil (ungefär en minut för Norton 360), vägrar den (”Åtkomst nekad”) eller sätter filen i karantän.

Agenten väntar högst 3 minuter. Därefter, eller om starten vägras, behåller den sin binärfil och rapporterar tillståndet **blockerad av antivirus** (kod `blocked_by_security_software`), med hela meddelandet. Sidan Agenter visar det högst upp, med listan över berörda agenter.

Åtgärd, antingen:

1. tillåt mappen `C:\ProgramData\Hypha\update\` i antivirusprogrammet (på Linux `/var/lib/hypha/update/`: montering med `noexec`, SELinux eller fapolicyd);
2. eller kör den nya binärfilen en gång som administratör, så att antivirusprogrammet lär sig den.

Starta sedan om tjänsten **HyphaAgent**: ett nytt försök startar vid nästa kontakt, utan att vänta på timmen. Annars försöker agenten igen en timme senare, högst tre gånger.

## Varje agents egen identitet

Vid sin första kontakt får varje agent av servern en hemlighet som bara tillhör den. Den behåller den i sin tillståndsmapp (`/var/lib/hypha/agent_secret`, läsbar bara för root; på Windows `C:\ProgramData\Hypha\agent_secret`, bara SYSTEM och Administrators) och visar upp den vid varje förfrågan. Servern behåller bara dess fingeravtryck. När agenten väl har visat upp den vägrar servern varje förfrågan som bär dess identifierare utan den hemligheten: en annan maskin som har inmatningsnyckeln kan inte längre utge sig för att vara den eller ta över dess åtgärder. En agent byter inte längre organisation utan att visa upp sin hemlighet.

En ominstallerad agent som har tappat sin tillståndsmapp vägras (”agent identity refused” i dess senaste fel). Välj den på sidan Agenter och sedan **Återställ identitet** (administratör, öppen session): den får en ny hemlighet vid nästa kontakt.

Agenter 0.15 och äldre har ingen egen hemlighet och fortsätter fungera som förut.

## Egen drift

Kitet för egen drift serverar de signerade binärfilerna och deras signatur under `/install/` på din server: dina agenter uppdaterar sig från dina egna lokaler, utan att nå S33D.
