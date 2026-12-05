---
id: getting-started
path: /sl/docs/getting-started/
title: Začetek dela s HYPHA
nav: Začetek
section: Začetek
order: 2
updated: 2026-11-19
description: Ustvarite račun HYPHA, namestite prvega agenta in prejmite prvi alarm v desetih minutah.
lead: En račun, en agent in prvi podatki prispejo v minuti. Računajte z desetimi minutami.
---
## 1. Ustvarite račun

1. Odprite [hypha.s33d.fr](https://hypha.s33d.fr) in izberite **Prijava**.
2. Prijavite se z računom S33D ali ga ustvarite: z e-poštnim naslovom ali računom Google, Microsoft, Apple, Facebook ali GitHub.
3. Ob prvi prijavi HYPHA ustvari vaš **prostor** v paketu Découverte, brezplačno in brez kreditne kartice.

Nov prostor vsebuje:

- kanal za obveščanje po e-pošti na naslov vašega računa;
- šest monitorjev, povezanih s tem kanalom: gostitelj ne poroča, disk skoraj poln, pomnilnik nasičen, enota systemd v okvari, storitev Windows ustavljena, potrdilo kmalu poteče (njihova imena so zaenkrat v francoščini; preimenujete jih lahko po želji).

O pogostem izpadu ste obveščeni, ne da bi karkoli nastavljali.

> Morajo vaši podatki ostati v vaših prostorih? Namestite isto programsko opremo na svoj strežnik: glejte [Lastno gostovanje](/sl/docs/self-hosting/).

## 2. Namestite agenta

Odprite **Nastavitve › Namestite agenta**. Stran prikaže ukaz za vaš sistem in lahko namesto vas ustvari ključ za zajem (gumb **Ustvari ključ in ga vstavi**).

V Linuxu:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

V Windows, v PowerShellu, zagnanem kot skrbnik:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Podrobnosti po sistemih: [Linux](/sl/docs/agent-linux/), [Windows](/sl/docs/agent-windows/), [macOS](/sl/docs/agent-macos/), [Docker](/sl/docs/agent-docker/), [Kubernetes](/sl/docs/kubernetes/).

## 3. Oglejte si svoje podatke

V minuti se gostitelj pojavi v razdelku **Infrastruktura**. Pregled prikaže njegove metrike; stran gostitelja prikaže njegove procese, dnevnike, preverjanja in popis.

Dokler ni povezan noben agent, pregled prikaže tri korake, ki vas vodijo.

## 4. Prejmite alarm

Šest privzetih monitorjev gostitelja že nadzoruje. Za več:

- **Monitorji › Nov monitor › Iz predloge** ponuja več kot 90 predlog: CPU, pomnilnik, disk poln v 48 urah, potrdila, zbirke podatkov, oblaki, Kubernetes;
- **Nastavitve › Kanali za obveščanje** doda Slack, Teams, Telegram, Discord, PagerDuty, spletni klic in druge kanale;
- gumb **Pošlji preizkus** pri vsakem kanalu preveri, ali sporočilo doseže cilj.

## 5. Povabite svojo ekipo

**Nastavitve › Člani** povabi osebo z e-poštnim naslovom in vlogo: bralec, član, skrbnik ali lastnik. Vabilo postane veljavno ob njeni prvi prijavi. Glejte [Računi in vloge](/sl/docs/accounts-and-roles/).

## Naslednji koraki

- Povežite programsko opremo gostitelja: [Integracije](/sl/docs/integrations/) in [Zbirke podatkov](/sl/docs/databases/).
- Nadzorujte omrežne naprave: [SNMP](/sl/docs/snmp/).
- Preberite račun AWS, Azure, Google Cloud, OVHcloud ali Scaleway: [Oblaki](/sl/docs/cloud/).
- Razumite izpad in ga popravite: [Razlaga in popravilo](/sl/docs/explain-and-repair/).
