---
id: getting-started
path: /sv/docs/getting-started/
title: Kom igång med HYPHA
nav: Kom igång
section: Kom igång
order: 2
updated: 2026-11-19
description: Skapa ett HYPHA-konto, installera den första agenten och få det första larmet, på tio minuter.
lead: Ett konto, en agent, och dina första data kommer in inom en minut. Räkna med tio minuter.
---
## 1. Skapa ett konto

1. Öppna [hypha.s33d.fr](https://hypha.s33d.fr) och välj **Logga in**.
2. Logga in med ditt S33D-konto eller skapa ett: e-postadress, eller ett Google-, Microsoft-, Apple-, Facebook- eller GitHub-konto.
3. Vid första inloggningen skapar HYPHA din **miljö** med planen Découverte, gratis och utan kreditkort.

En ny miljö levereras med:

- en aviseringskanal via e-post till adressen för ditt konto;
- sex övervakare kopplade till den kanalen: värden rapporterar inte, disken nästan full, minnet mättat, systemd-enhet misslyckad, Windows-tjänst stoppad, certifikat nära utgång (namnen är på franska tills vidare; byt namn som du vill).

Du varnas för ett vanligt avbrott utan att ställa in något.

> Måste dina data stanna i dina egna lokaler? Installera samma programvara på din server: se [Egen drift](/sv/docs/self-hosting/).

## 2. Installera agenten

Öppna **Inställningar › Installera agenten**. Sidan ger kommandot för ditt system och kan skapa inmatningsnyckeln åt dig (knappen **Skapa en nyckel och lägg in den**).

På Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

På Windows, i PowerShell som administratör:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Detaljer per system: [Linux](/sv/docs/agent-linux/), [Windows](/sv/docs/agent-windows/), [macOS](/sv/docs/agent-macos/), [Docker](/sv/docs/agent-docker/), [Kubernetes](/sv/docs/kubernetes/).

## 3. Se dina data

Inom en minut visas värden under **Infrastruktur**. Översikten visar dess mätvärden; värdsidan visar dess processer, loggar, kontroller och inventering.

Så länge ingen agent är ansluten visar översikten tre steg som vägleder dig.

## 4. Få ett larm

De sex standardövervakarna bevakar redan värden. För att gå vidare:

- **Övervakare › Ny övervakare › Från en mall** erbjuder fler än 90 mallar: CPU, minne, full disk inom 48 timmar, certifikat, databaser, moln, Kubernetes;
- **Inställningar › Aviseringskanaler** lägger till Slack, Teams, Telegram, Discord, PagerDuty, en webhook och andra kanaler;
- knappen **Skicka ett test** för varje kanal kontrollerar att den når sitt mål.

## 5. Bjud in ditt team

Med **Inställningar › Medlemmar** bjuder du in en person via e-postadress, med en roll: läsare, medlem, administratör eller ägare. Inbjudan blir aktiv vid personens första inloggning. Se [Konton och roller](/sv/docs/accounts-and-roles/).

## Nästa steg

- Anslut värdens programvara: [Integrationer](/sv/docs/integrations/) och [Databaser](/sv/docs/databases/).
- Övervaka nätverksenheter: [SNMP](/sv/docs/snmp/).
- Läs av ett AWS-, Azure-, Google Cloud-, OVHcloud- eller Scaleway-konto: [Moln](/sv/docs/cloud/).
- Förstå ett avbrott och åtgärda det: [Förklara och åtgärda](/sv/docs/explain-and-repair/).
