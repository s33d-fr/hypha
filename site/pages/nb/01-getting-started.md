---
id: getting-started
path: /nb/docs/getting-started/
title: Kom i gang med HYPHA
nav: Kom i gang
section: Kom i gang
order: 2
updated: 2026-11-19
description: Opprett en HYPHA-konto, installer den første agenten og motta det første alarmvarselet, på ti minutter.
lead: Én konto, én agent, og de første dataene dine kommer inn i løpet av et minutt. Sett av ti minutter.
---
## 1. Opprett en konto

1. Åpne [hypha.s33d.fr](https://hypha.s33d.fr) og velg **Logg på**.
2. Logg på med S33D-kontoen din, eller opprett en: e-postadresse, eller en Google-, Microsoft-, Apple-, Facebook- eller GitHub-konto.
3. Ved første pålogging oppretter HYPHA **arbeidsområdet** ditt med abonnementet Découverte, gratis og uten kredittkort.

Et nytt arbeidsområde kommer med:

- en varslingskanal for e-post til kontoens adresse;
- seks overvåkere knyttet til den kanalen: vert som ikke rapporterer, disk nesten full, minne mettet, systemd-enhet som har feilet, Windows-tjeneste stoppet, sertifikat som snart utløper (navnene er foreløpig på fransk; gi dem nytt navn som du vil).

Du blir varslet om et vanlig avbrudd uten å sette opp noe.

> Må dataene dine bli i egne lokaler? Installer den samme programvaren på din egen server: se [Egendrift](/nb/docs/self-hosting/).

## 2. Installer agenten

Åpne **Innstillinger › Installer agenten**. Siden gir deg kommandoen for systemet ditt og kan opprette innsamlingsnøkkelen for deg (knappen **Opprett en nøkkel og sett den inn**).

På Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

På Windows, i PowerShell kjørt som administrator:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Detaljer per system: [Linux](/nb/docs/agent-linux/), [Windows](/nb/docs/agent-windows/), [macOS](/nb/docs/agent-macos/), [Docker](/nb/docs/agent-docker/), [Kubernetes](/nb/docs/kubernetes/).

## 3. Se dataene dine

I løpet av et minutt dukker verten opp under **Infrastruktur**. Oversikten viser metrikkene til verten; vertssiden viser prosesser, logger, kontroller og inventar.

Så lenge ingen agent er tilkoblet, viser oversikten tre trinn som veileder deg.

## 4. Motta et alarmvarsel

De seks standardovervåkerne overvåker allerede verten. For å gå videre:

- **Overvåkere › Ny overvåker › Fra en mal** tilbyr mer enn 90 maler: CPU, minne, disk full innen 48 timer, sertifikater, databaser, skyer, Kubernetes;
- **Innstillinger › Varslingskanaler** legger til Slack, Teams, Telegram, Discord, PagerDuty, en webhook og andre kanaler;
- knappen **Send en test** på hver kanal sjekker at varselet når fram til mottakeren.

## 5. Inviter teamet ditt

**Innstillinger › Medlemmer** inviterer en person med e-postadresse og en rolle: kun lesing, medlem, administrator eller eier. Invitasjonen blir aktiv ved personens første pålogging. Se [Kontoer og roller](/nb/docs/accounts-and-roles/).

## Neste steg

- Koble til programvaren på verten: [Integrasjoner](/nb/docs/integrations/) og [Databaser](/nb/docs/databases/).
- Overvåk nettverksenheter: [SNMP](/nb/docs/snmp/).
- Les en AWS-, Azure-, Google Cloud-, OVHcloud- eller Scaleway-konto: [Skyer](/nb/docs/cloud/).
- Forstå et avbrudd og utbedre det: [Forklar og utbedre](/nb/docs/explain-and-repair/).
