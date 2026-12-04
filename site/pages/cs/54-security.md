---
id: security
path: /cs/docs/security/
title: Bezpečnost
nav: Bezpečnost
section: Správa
order: 54
updated: 2026-12-02
description: "Bezpečnostní opatření HYPHA: agent bez otevřeného portu, podepsané aktualizace, konektory jen pro čtení, opravy z povoleného seznamu, hashované klíče, maskování, audit, hostování ve Francii."
lead: Co HYPHA dělá pro omezení toho, co může agent, klíč nebo účet, a kam vaše data putují.
---
## Agent

- **Žádný otevřený port** na hostiteli ve výchozím stavu: agent odesílá data přes HTTPS a sám se na serveru ptá na pokyny. StatsD a přenos OTLP naslouchají jen na smyčce loopback; jakákoli jiná adresa vyvolá upozornění.
- **Síťové přijímače, ve výchozím stavu vypnuté**: dva přijímače po zapnutí otevřou port na každé adrese hostitele. Pasti SNMP (`snmp.traps`) naslouchají na portu UDP 162. Příjem syslogu (`syslog`) naslouchá na portu 514 přes UDP a TCP. Chcete-li je zúžit, nastavte konkrétní adresu naslouchání (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), v `syslog.allowed_sources` uveďte povolené odesilatele syslogu a tyto porty filtrujte na firewallu.
- **Routery a obrana**: agent čte router jen pro čtení a nic na něm nemění; z připojených zařízení opouští síť jen jejich počet a každé otevření routeru se odesílá s portem a místní adresou, na kterou míří. Přístupové záznamy webu se čtou na místě a nikdy se neodesílají. Přihlášení ve Windows (4624, 4625), která agent pro obranu čte ve výchozím stavu, zůstávají na hostiteli, pokud neuvedete kanál Security. Aby agent poznal již viděná zařízení, uchovává na hostiteli solený hash jejich adres MAC; tento hash není anonymní a nikdy neopouští hostitele. Obrana detekuje, ale nic neblokuje. Viz [Routery a obrana](/cs/docs/boxes-and-defense/).
- **Certifikát serveru se ověřuje**; vypnutí ověření (`tls_skip_verify`) vyvolá upozornění.
- **Oprávnění**: v Linuxu agent běží jako root, aby četl všechny záznamy a `/proc`. Jednotka systemd jej zabezpečuje: `/usr`, `/boot` a `/etc` jsou pro něj jen pro čtení, `/home` jen pro čtení, soukromý `/tmp`, žádné zvyšování oprávnění, zápisy jen pod `/var/lib/hypha`, stropy CPU a paměti. Ve Windows běží jako služba LocalSystem.
- **Konfigurace**: `hypha.yaml` v režimu 600. Tajné údaje (SNMP, databáze, cloudy) zůstávají v konfiguraci agenta a nikdy nejdou na server; `check-config` je zobrazí maskované.

## Podepsané aktualizace

Každý zveřejněný binární soubor je uveden v `SHA256SUMS`, podepsaném algoritmem **ed25519**. Agent ověří podpis veřejným klíčem, který je v něm zabudován, poté součet binárního souboru, a před instalací jej spustí, aby zkontroloval jeho verzi a konfiguraci. Chybějící nebo chybný podpis aktualizaci zastaví. Viz [Flotila a aktualizace](/cs/docs/fleet/).

Instalace skriptem ověřuje součet SHA-256 staženého binárního souboru.

## Konektory jen pro čtení

Každý konektor žádá o nejmenší oprávnění ke čtení, které poskytovatel nabízí:

| Konektor | Požadované oprávnění |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | role Reader na předplatném |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | klíč „consumer“ omezený na `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | role ReadOnly |
| Proxmox VE | token s rolí PVEAuditor |
| Kubernetes | `get`, `list`, `watch` na uzlech, podech, událostech, úlohách; žádné secrets, záznamy ani `exec` |
| Databáze | `pg_monitor`, `PROCESS` a `REPLICATION CLIENT`, `clusterMonitor`, štítek RabbitMQ `monitoring`; relace jen pro čtení |
| SNMP | účet v3 jen pro čtení, doporučeno `authPriv` |

## Opravy z povoleného seznamu

Vzdálené akce jsou ve výchozím stavu vypnuté. Po zapnutí propouštějí jen pojmenované akce, na službách povolených konfigurací hostitele, se seznamem zakázaných (SSH, samotný agent, systemd). Žádný volný příkaz; skript je určen svým názvem, jeho cesta pochází z hostitele. Akci musí schválit správce a vyprší, pokud ji nikdo nepřevezme. Viz [Vysvětlení a oprava](/cs/docs/explain-and-repair/).

## Účty, klíče a záznamy

- Čtyři role (čtenář, člen, správce, vlastník).
- Klíče o 40 náhodných znacích; HYPHA uchovává jen jejich otisk SHA-256 a zobrazí je pouze jednou. Klíč pro příjem dat neotevírá API rozhraní.
- Tajné údaje kanálů oznámení se už nikdy nezobrazí.
- Zápis provedený rozhraním (cookie relace) se přijme, jen pokud pochází z adresy HYPHA (`Sec-Fetch-Site`, `Origin` nebo `Referer`): žádný jiný web, ani sousední subdoména, nejedná vaším jménem. Přes HTTPS má cookie relace předponu `__Host-`: žádný jiný web ji nemůže nastavit.
- [Protokol auditu](/cs/docs/accounts-and-roles/#audit-log) uchovává každý zápis, jeho autora a adresu IP 13 měsíců.

## Data

- Hostovaná služba: na vlastní infrastruktuře S33D ve Francii. Šifrování při přenosu (HTTPS).
- Vysvětlení a postmortemy píše model S33D na vlastních serverech: nic nejde poskytovateli AI.
- [Maskování](/cs/docs/logs/#masking-sensitive-data) odstraní tajné údaje dříve, než se zapíší, ve výchozím stavu pravidlem `secrets`: záznamy, příkazové řádky procesů, trasy, databázové dotazy, RUM, události, výstupy akcí a kontext odesílaný modelu. Vlastní výrazy běží na stroji s lineárním časem (RE2).
- Syntetické testy a webhooky spouštěné ze S33D míří jen na veřejné adresy: interní síť S33D je jim uzavřena.
- Veřejné stavové stránky a sdílené řídicí panely zveřejňují jen to, co jste zvolili.
- Vlastní hostování: nic neopouští váš server.

Zpracování osobních údajů je popsáno v [zásadách ochrany osobních údajů](/cs/privacy/).

## Nahlášení zranitelnosti

Napište na [contact@s33d.fr](mailto:contact@s33d.fr) a uveďte kroky k jejímu reprodukování. Dejte nám prosím čas na opravu před jakýmkoli zveřejněním.
