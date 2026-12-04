---
id: security
path: /sv/docs/security/
title: Säkerhet
nav: Säkerhet
section: Administrera
order: 54
updated: 2026-12-02
description: "HYPHA:s säkerhetsåtgärder: agent utan öppen port, signerade uppdateringar, skrivskyddade kopplingar, reparationer på en tillåtelselista, hashade nycklar, maskering, granskning, hosting i Frankrike."
lead: Vad HYPHA gör för att begränsa vad en agent, en nyckel eller ett konto kan göra, och vart dina data tar vägen.
---
## Agenten

- **Ingen öppen port** som standard på värden: agenten skickar sina data via HTTPS och frågar själv servern efter instruktioner. StatsD och OTLP-reläet lyssnar bara på loopback; varje annan adress ger en varning.
- **Nätverksmottagare, avstängda som standard**: två mottagare öppnar en port på varje värdadress så snart du aktiverar dem. SNMP-traps (`snmp.traps`) lyssnar på UDP-port 162. Mottagning av syslog (`syslog`) lyssnar på port 514 över UDP och TCP. För att begränsa dem anger du en specifik lyssningsadress (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), listar de tillåtna syslog-avsändarna i `syslog.allowed_sources` och filtrerar de här portarna i brandväggen.
- **Routrar och försvar**: agenten läser routern skrivskyddat och ändrar ingenting i den; av de anslutna enheterna lämnar bara deras antal nätverket, och varje öppning av routern skickas med sin port och den lokala adress den riktar sig mot. Webbåtkomstloggar läses på plats och skickas aldrig. Windows-inloggningar (4624, 4625), som agenten läser som standard för försvaret, stannar på värden om du inte listar kanalen Security. För att känna igen redan sedda enheter behåller agenten på värden en saltad hash av deras MAC-adresser; den hashen är inte anonym och lämnar aldrig värden. Försvaret upptäcker men blockerar ingenting. Se [Routrar och försvar](/sv/docs/boxes-and-defense/).
- **Servercertifikatet kontrolleras**; att stänga av kontrollen (`tls_skip_verify`) ger en varning.
- **Behörigheter**: på Linux körs agenten som root för att läsa alla loggar och `/proc`. systemd-enheten härdar den: `/usr`, `/boot` och `/etc` skrivskyddade för den, `/home` skrivskyddad, privat `/tmp`, ingen behörighetseskalering, skrivning bara under `/var/lib/hypha`, tak för CPU och minne. På Windows körs den som en LocalSystem-tjänst.
- **Konfiguration**: `hypha.yaml` i läge 600. Hemligheter (SNMP, databaser, moln) stannar i agentens konfiguration och går aldrig till servern; `check-config` visar dem maskerade.

## Signerade uppdateringar

Varje publicerad binär finns i `SHA256SUMS`, signerad med **ed25519**. Agenten kontrollerar signaturen med den publika nyckel som är inbyggd i den, sedan binärens summa, och kör den därefter för att kontrollera dess version och konfigurationen, innan den installeras. En saknad eller felaktig signatur stoppar uppdateringen. Se [Serverpark och uppdateringar](/sv/docs/fleet/).

Installation via skript kontrollerar SHA-256-summan för den nedladdade binären.

## Skrivskyddade kopplingar

Varje koppling ber om den minsta läsbehörighet som leverantören erbjuder:

| Koppling | Begärd behörighet |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rollen Reader på prenumerationen |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | ”consumer”-nyckel begränsad till `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rollen ReadOnly |
| Proxmox VE | token med rollen PVEAuditor |
| Kubernetes | `get`, `list`, `watch` på noder, poddar, händelser, arbetslaster; inga hemligheter, loggar eller `exec` |
| Databaser | `pg_monitor`, `PROCESS` och `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ-taggen `monitoring`; skrivskyddade sessioner |
| SNMP | skrivskyddat v3-konto, `authPriv` rekommenderas |

## Reparationer på en tillåtelselista

Fjärråtgärder är avstängda som standard. När de är på släpper de bara igenom namngivna åtgärder, på de tjänster som värdens konfiguration tillåter, med en nekandelista (SSH, agenten själv, systemd). Inget fritt kommando; ett skript anges med sitt namn, sökvägen kommer från värden. En åtgärd måste godkännas av en administratör och upphör att gälla om ingen hämtar den. Se [Förklara och reparera](/sv/docs/explain-and-repair/).

## Konton, nycklar och register

- Fyra roller (läsare, medlem, administratör, ägare).
- Nycklar med 40 slumpmässiga tecken; HYPHA sparar bara deras SHA-256-fingeravtryck och visar dem bara en gång. En inmatningsnyckel öppnar inte gränssnittets API.
- Hemligheter för aviseringskanaler visas aldrig igen.
- En skrivning via gränssnittet (sessionscookie) godtas bara om den kommer från HYPHA:s adress (`Sec-Fetch-Site`, `Origin` eller `Referer`): ingen annan webbplats, inte ens en angränsande underdomän, agerar å dina vägnar. Över HTTPS har sessionscookien prefixet `__Host-`: ingen annan webbplats kan sätta den.
- [Granskningsloggen](/sv/docs/accounts-and-roles/#audit-log) sparar varje skrivning, dess upphovsperson och IP-adress i 13 månader.

## Data

- Hostad tjänst: på S33D:s egen infrastruktur, i Frankrike. Kryptering under överföring (HTTPS).
- Förklaringar och efteranalyser skrivs av S33D:s modell, på dess egna servrar: ingenting går till en AI-leverantör.
- [Maskering](/sv/docs/logs/#masking-sensitive-data) tar bort hemligheter innan de skrivs, som standard med regeln `secrets`: loggar, processernas kommandorader, spårningar, databasfrågor, RUM, händelser, utdata från åtgärder och kontexten som skickas till modellen. Egna uttryck körs i en motor med linjär tid (RE2).
- Syntetiska tester och webhooks som körs från S33D riktar sig bara mot publika adresser: S33D:s interna nätverk är stängt för dem.
- Publika statussidor och delade instrumentpaneler visar bara det du har valt.
- Egen drift: ingenting lämnar din server.

Behandlingen av personuppgifter beskrivs i [integritetspolicyn](/sv/privacy/).

## Rapportera en sårbarhet

Skriv till [contact@s33d.fr](mailto:contact@s33d.fr) med stegen för att återskapa den. Ge oss tid att åtgärda den innan något offentliggörs.
