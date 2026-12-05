---
id: getting-started
path: /cs/docs/getting-started/
title: Začínáme s HYPHA
nav: Začínáme
section: Začínáme
order: 2
updated: 2026-11-19
description: Vytvořte si účet HYPHA, nainstalujte prvního agenta a získejte první výstrahu za deset minut.
lead: Jeden účet, jeden agent a první data dorazí do minuty. Počítejte s deseti minutami.
---
## 1. Vytvoření účtu

1. Otevřete [hypha.s33d.fr](https://hypha.s33d.fr) a zvolte **Přihlásit se**.
2. Přihlaste se účtem S33D, nebo si jej vytvořte: e-mailovou adresou či účtem Google, Microsoft, Apple, Facebook nebo GitHub.
3. Při prvním přihlášení HYPHA vytvoří váš **prostor** s tarifem Découverte, zdarma a bez platební karty.

Nový prostor obsahuje:

- kanál oznámení e-mailem na adresu vašeho účtu;
- šest monitorů propojených s tímto kanálem: hostitel neodesílá data, disk je téměř plný, paměť je nasycená, jednotka systemd selhala, služba Windows se zastavila, certifikát brzy vyprší (jejich názvy jsou zatím ve francouzštině; můžete je libovolně přejmenovat).

O běžném výpadku se dozvíte, aniž byste cokoli nastavovali.

> Musí vaše data zůstat ve vašich prostorách? Nainstalujte stejný software na svůj server: viz [Vlastní hostování](/cs/docs/self-hosting/).

## 2. Instalace agenta

Otevřete **Nastavení › Nainstalovat agenta**. Stránka uvádí příkaz pro váš systém a umí za vás vytvořit klíč pro příjem dat (tlačítko **Vytvořit klíč a vložit jej**).

V Linuxu:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Ve Windows, v PowerShellu spuštěném jako správce:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Podrobnosti pro jednotlivé systémy: [Linux](/cs/docs/agent-linux/), [Windows](/cs/docs/agent-windows/), [macOS](/cs/docs/agent-macos/), [Docker](/cs/docs/agent-docker/), [Kubernetes](/cs/docs/kubernetes/).

## 3. Zobrazení dat

Do minuty se hostitel objeví v části **Infrastruktura**. Přehled ukazuje jeho metriky; stránka hostitele ukazuje jeho procesy, záznamy, kontroly a inventář.

Dokud není připojen žádný agent, zobrazí přehled tři kroky, které vás provedou.

## 4. Získání výstrahy

Šest výchozích monitorů už hostitele sleduje. Chcete-li jít dál:

- **Monitory › Nový monitor › Ze šablony** nabízí více než 90 šablon: CPU, paměť, disk plný do 48 h, certifikáty, databáze, cloudy, Kubernetes;
- **Nastavení › Kanály oznámení** přidává Slack, Teams, Telegram, Discord, PagerDuty, webhook a další kanály;
- tlačítko **Odeslat test** u každého kanálu ověří, že zpráva dorazí do cíle.

## 5. Pozvání týmu

**Nastavení › Členové** pozve osobu e-mailovou adresou a přidělí jí roli: čtenář, člen, správce nebo vlastník. Pozvánka se aktivuje při prvním přihlášení pozvaného. Viz [Účty a role](/cs/docs/accounts-and-roles/).

## Další kroky

- Připojte software hostitele: [Integrace](/cs/docs/integrations/) a [Databáze](/cs/docs/databases/).
- Sledujte síťová zařízení: [SNMP](/cs/docs/snmp/).
- Čtěte účet AWS, Azure, Google Cloud, OVHcloud nebo Scaleway: [Cloudy](/cs/docs/cloud/).
- Pochopte výpadek a opravte jej: [Vysvětlení a oprava](/cs/docs/explain-and-repair/).
