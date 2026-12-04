---
id: explain
path: /cs/docs/explain-and-repair/
title: Vysvětlení výpadku a oprava jedním kliknutím
nav: Vysvětlení a oprava
section: Výstrahy a akce
order: 46
updated: 2026-11-19
description: "Jak HYPHA vysvětlí výpadek včetně důkazů, ve vašem jazyce, pomocí AI modelu od S33D, a poté navrhne pojmenovanou akci, kterou jedním kliknutím schválíte a agent ji provede."
lead: "HYPHA vám řekne, co se děje, jaká je pravděpodobná příčina a její důkazy a jak to opravit. Pokud je oprava známá akce, navrhne ji: člověk ji schválí, agent ji provede."
---
{{video:4-alerte-expliquee}}

## Vysvětlení

Tlačítko **Vysvětlit** je u výstrahy (pohled Problémy, přehled, monitory), na stránce hostitele, v detailu řádku záznamu, u trasy a u chyby aplikace.

HYPHA pak v rámci prostoru shromáždí pro dotčený objekt tyto údaje:

- hostitel: systém, jádra, paměť, štítky, poslední kontakt;
- monitor: dotaz, prahové hodnoty, stav, hodnota a jeho deset posledních změn;
- kontroly hostitele, které nejsou v pořádku (ne OK);
- jeho záznamy za posledních 30 minut, nejprve chyby, opakované zprávy seskupené;
- jeho události za posledních 24 hodin;
- jeho metriky za posledních 30 minut ve zhuštěné podobě (CPU, paměť, zátěž, disky, swap, síť);
- jeho nejnáročnější procesy;
- u trasy chybové spany a kritická cesta.

Model odpovídá ve čtyřech částech: **Co se děje**, **Pravděpodobná příčina** (s důkazy: řádek záznamu, naměřená hodnota), **Oprava** (příkazy pro systém hostitele), **Jak tomu předejít**. Nesmí si nic vymýšlet; pokud důkazy nestačí, řekne to a uvede, co ověřit. Panel zobrazuje také použitý model, dobu trvání a přečtený kontext.

### Kde model běží

- **Hostovaná služba**: na GPU serverech S33D ve Francii. Data odeslaná modelu nejdou žádné třetí straně.
- **Vlastní hostování**: na vašem vlastním serveru s modelem typu Ollama (`HYPHA_LLM_URL`). Bez serveru s modelem se tlačítko nezobrazí.

Omezení: 60 vysvětlení za hodinu na prostor; měsíční počet závisí na tarifu (viz [ceník](/cs/pricing/)).

## Oprava jedním kliknutím

HYPHA znovu přečte část **Oprava**. Pokud v ní najde akci, kterou zná (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), nabídne ji jako tlačítko, například restart služby shop-worker.service na hostiteli web-01, a to za dvou podmínek: agent hostitele tuto akci přijímá a jednotka nebo služba na hostiteli existuje.

1. Kliknutí otevře potvrzení: akce, hostitel, důvod.
2. Pokud jste správce, akce se vytvoří a schválí v jednom kroku. Jinak čeká na schválení správcem v **Nastavení › Akce**. Pokud vaše organizace vyžaduje schválení někým jiným než autorem, akce vždy čeká na druhého správce.
3. Agent ji převezme svým řídicím kanálem, ověří, že je povolená, provede ji a vrátí návratový kód a výstup.
4. Sledování probíhá živě: čeká, odesláno, probíhá, úspěšně dokončeno nebo selhalo. Agent ihned odešle stav jednotky.

Neschválená akce vyprší po jedné hodině; schválená akce, kterou agent nepřevzal, vyprší po 10 minutách. Vše jde do [protokolu auditu](/cs/docs/accounts-and-roles/#audit-log).

## Schválení a podpis

- **Člověk, ne klíč.** Schválení nebo zamítnutí akce vyžaduje relaci otevřenou v rozhraní: klíč aplikace, i vytvořený správcem, je odmítnut.
- **Čtyři oči.** **Nastavení › Akce › Vyžadovat schválení někým jiným než autorem**: ve výchozím stavu vypnuto (jediný správce opravuje jedním kliknutím); po zapnutí autor akce nemůže akci schválit.
- **Podpis.** Každá schválená akce je podepsána schvalovacím klíčem vaší organizace. Agent ověří podpis klíčem, který má připnutý, a poté provede jen to, co je podepsáno: nepodepsaná akce, chybný podpis nebo akce určená jinému agentovi je odmítnuta s uvedením důvodu.

Klíč připněte v konfiguraci každého agenta (doporučeno): `signing_key: "<public key in base64>"` v bloku `actions`. Zobrazuje se připravený ke zkopírování v **Nastavení › Akce**.

Bez `signing_key` agent připne první klíč, který server oznámí, a uloží ho do své složky stavu (`actions_signing_key.json`). Agent s připnutým klíčem odmítne každou akci, kterou tento klíč nepodepsal. Při vlastním hostování podepisování vyžaduje `HYPHA_SECRET`: bez něj akce odcházejí nepodepsané, jako dříve.

## Co agent přijímá

Akce jsou ve výchozím stavu **vypnuté**. Na každém hostiteli rozhodujete vy:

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

- Žádný volný příkaz: jen pojmenované akce (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Akci mimo seznam, zakázanou službu nebo vypršelou akci agent odmítne s uvedením důvodu.
- Vlastní služby agenta se nikdy nedotkne.
- Skript je určen svým názvem; jeho cesta pochází z konfigurace agenta, nikdy ze serveru. Spouští se bez argumentů a jeho výstup je omezen na 64 KiB.
- Skript se spustí, jen pokud ho nikdo kromě správce nemůže nahradit: v Linuxu je vlastněn uživatelem root a ani soubor, ani žádná složka až po `/` nesmí být zapisovatelná skupinou nebo všemi; ve Windows jsou soubor i jeho složky zapisovatelné jen pro SYSTEM, Administrators nebo TrustedInstaller.
- Ve Windows `deny_services` ve výchozím stavu zakazuje také `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` a `WinRM` a pravidla se uplatňují na skutečný název služby, i když je požadována podle zobrazovaného názvu.
- V kontejneru nejsou akce nad službami hostitele k dispozici.

Akci lze také navrhnout ručně, prostřednictvím formuláře návrhu (akce, jednotka nebo skript, důvod) nebo pomocí [API](/cs/docs/api/). Historie a čekající akce jsou v **Nastavení › Akce**.
