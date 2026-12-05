---
id: getting-started
path: /sk/docs/getting-started/
title: Začíname s HYPHA
nav: Začíname
section: Začíname
order: 2
updated: 2026-11-19
description: Vytvorte si účet HYPHA, nainštalujte prvého agenta a získajte prvú výstrahu za desať minút.
lead: Jeden účet, jeden agent a prvé údaje dorazia do minúty. Počítajte s desiatimi minútami.
---
## 1. Vytvorenie účtu

1. Otvorte [hypha.s33d.fr](https://hypha.s33d.fr) a zvoľte **Prihlásiť sa**.
2. Prihláste sa účtom S33D, alebo si ho vytvorte: e-mailovou adresou či účtom Google, Microsoft, Apple, Facebook alebo GitHub.
3. Pri prvom prihlásení HYPHA vytvorí váš **priestor** s plánom Découverte, zadarmo a bez platobnej karty.

Nový priestor obsahuje:

- kanál oznámení e-mailom na adresu vášho účtu;
- šesť monitorov prepojených s týmto kanálom: hostiteľ neodosiela údaje, disk je takmer plný, pamäť je nasýtená, jednotka systemd zlyhala, služba Windows sa zastavila, certifikát čoskoro vyprší (ich názvy sú zatiaľ vo francúzštine; môžete ich ľubovoľne premenovať).

O bežnom výpadku sa dozviete, aj keď nič nenastavíte.

> Musia vaše údaje zostať vo vašich priestoroch? Nainštalujte ten istý softvér na svoj server: pozrite [Vlastné hostovanie](/sk/docs/self-hosting/).

## 2. Inštalácia agenta

Otvorte **Nastavenia › Nainštalovať agenta**. Stránka uvádza príkaz pre váš systém a vie za vás vytvoriť kľúč na príjem údajov (tlačidlo **Vytvoriť kľúč a vložiť ho**).

V Linuxe:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Vo Windowse, v PowerShelli spustenom ako správca:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Podrobnosti pre jednotlivé systémy: [Linux](/sk/docs/agent-linux/), [Windows](/sk/docs/agent-windows/), [macOS](/sk/docs/agent-macos/), [Docker](/sk/docs/agent-docker/), [Kubernetes](/sk/docs/kubernetes/).

## 3. Zobrazenie údajov

Do minúty sa hostiteľ objaví v časti **Infraštruktúra**. Prehľad ukazuje jeho metriky; stránka hostiteľa ukazuje jeho procesy, záznamy, kontroly a inventár.

Kým nie je pripojený žiadny agent, zobrazí prehľad tri kroky, ktoré vás prevedú.

## 4. Získanie výstrahy

Šesť predvolených monitorov už hostiteľa sleduje. Ak chcete ísť ďalej:

- **Monitory › Nový monitor › Zo šablóny** ponúka viac ako 90 šablón: CPU, pamäť, disk plný do 48 h, certifikáty, databázy, cloudy, Kubernetes;
- **Nastavenia › Kanály oznámení** pridáva Slack, Teams, Telegram, Discord, PagerDuty, webhook a ďalšie kanály;
- tlačidlo **Odoslať test** pri každom kanáli overí, že správa dorazí do cieľa.

## 5. Pozvanie tímu

**Nastavenia › Členovia** pozve osobu e-mailovou adresou a pridelí jej rolu: čitateľ, člen, správca alebo vlastník. Pozvánka sa aktivuje pri prvom prihlásení pozvaného. Pozrite [Účty a roly](/sk/docs/accounts-and-roles/).

## Ďalšie kroky

- Pripojte softvér hostiteľa: [Integrácie](/sk/docs/integrations/) a [Databázy](/sk/docs/databases/).
- Sledujte sieťové zariadenia: [SNMP](/sk/docs/snmp/).
- Čítajte účet AWS, Azure, Google Cloud, OVHcloud alebo Scaleway: [Cloudy](/sk/docs/cloud/).
- Pochopte výpadok a opravte ho: [Vysvetlenie a oprava](/sk/docs/explain-and-repair/).
