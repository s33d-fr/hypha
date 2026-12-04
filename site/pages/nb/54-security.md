---
id: security
path: /nb/docs/security/
title: Sikkerhet
nav: Sikkerhet
section: Administrer
order: 54
updated: 2026-12-02
description: "Sikkerhetstiltakene i HYPHA: agent uten åpen port, signerte oppdateringer, skrivebeskyttede koblinger, utbedringer på tillatelsesliste, hashede nøkler, maskering, revisjon, drift i Frankrike."
lead: Hva HYPHA gjør for å begrense hva en agent, en nøkkel eller en konto kan gjøre, og hvor dataene dine går.
---
## Agenten

- **Ingen åpen port** som standard på verten: agenten sender dataene sine over HTTPS og spør selv serveren om instruksjoner. StatsD og OTLP-relayet lytter bare på loopback; enhver annen adresse utløser en advarsel.
- **Nettverksmottakere, av som standard**: to mottakere åpner en port på alle vertens adresser når du slår dem på. SNMP-traps (`snmp.traps`) lytter på UDP-port 162. Syslog-mottak (`syslog`) lytter på port 514 over UDP og TCP. For å snevre dem inn setter du en bestemt lytteadresse (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), lister opp de tillatte syslog-avsenderne i `syslog.allowed_sources` og filtrerer disse portene i brannmuren.
- **Rutere og forsvar**: agenten leser ruteren skrivebeskyttet og endrer ingenting på den; av de tilkoblede enhetene forlater bare antallet nettverket, og hver åpning i ruteren sendes med porten og den lokale adressen den peker på. Tilgangslogger fra nettet leses på stedet og sendes aldri. Windows-pålogginger (4624, 4625), som agenten leser som standard for forsvaret, blir på verten med mindre du lister opp Security-kanalen. For å kjenne igjen enheter den allerede har sett, beholder agenten på verten en saltet hash av MAC-adressene deres; denne hashen er ikke anonym og forlater aldri verten. Forsvaret oppdager, men blokkerer ingenting. Se [Rutere og forsvar](/nb/docs/boxes-and-defense/).
- **Serversertifikatet kontrolleres**; å slå av kontrollen (`tls_skip_verify`) utløser en advarsel.
- **Rettigheter**: på Linux kjører agenten som root for å lese alle logger og `/proc`. systemd-enheten herder den: `/usr`, `/boot` og `/etc` skrivebeskyttet for den, `/home` skrivebeskyttet, privat `/tmp`, ingen rettighetseskalering, skriving bare under `/var/lib/hypha`, tak for CPU og minne. På Windows kjører den som en LocalSystem-tjeneste.
- **Konfigurasjon**: `hypha.yaml` i modus 600. Hemmeligheter (SNMP, databaser, skytjenester) blir i agentens konfigurasjon og går aldri til serveren; `check-config` viser dem maskert.

## Signerte oppdateringer

Hvert publisert program er oppført i `SHA256SUMS`, signert med **ed25519**. Agenten kontrollerer signaturen med den offentlige nøkkelen som er bygd inn i den, deretter programmets sum, og kjører det så for å kontrollere versjonen og konfigurasjonen, før den installerer det. En manglende eller feil signatur stopper oppdateringen. Se [Serverpark og oppdateringer](/nb/docs/fleet/).

Installasjon med skript kontrollerer SHA-256-summen til det nedlastede programmet.

## Skrivebeskyttede koblinger

Hver kobling ber om den minste lesetillatelsen leverandøren tilbyr:

| Kobling | Tillatelse som kreves |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | rollen Reader på abonnementet |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | «consumer»-nøkkel begrenset til `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | rollen ReadOnly |
| Proxmox VE | token med rollen PVEAuditor |
| Kubernetes | `get`, `list`, `watch` på noder, pods, hendelser, arbeidsbelastninger; ingen secrets, logger eller `exec` |
| Databaser | `pg_monitor`, `PROCESS` og `REPLICATION CLIENT`, `clusterMonitor`, RabbitMQ-taggen `monitoring`; skrivebeskyttede økter |
| SNMP | skrivebeskyttet v3-konto, `authPriv` anbefales |

## Utbedringer på tillatelsesliste

Handlinger på avstand er av som standard. Når de er på, slipper de bare gjennom navngitte handlinger, på tjenestene som vertens konfigurasjon tillater, med en sperreliste (SSH, selve agenten, systemd). Ingen fri kommando; et skript angis med navnet sitt, og stien kommer fra verten. En handling må godkjennes av en administrator og utløper hvis ingen henter den. Se [Forklar og utbedre](/nb/docs/explain-and-repair/).

## Kontoer, nøkler og oppføringer

- Fire roller (leser, medlem, administrator, eier).
- Nøkler på 40 tilfeldige tegn; HYPHA beholder bare SHA-256-avtrykket deres og viser dem bare én gang. En innsamlingsnøkkel åpner ikke grensesnittets API.
- Hemmelighetene i varslingskanalene vises aldri igjen.
- En skriving gjort av grensesnittet (øktinformasjonskapsel) godtas bare hvis den kommer fra adressen til HYPHA (`Sec-Fetch-Site`, `Origin` eller `Referer`): ingen annen nettside, ikke engang et nabounderdomene, handler på dine vegne. Over HTTPS har øktinformasjonskapselen prefikset `__Host-`: ingen annen nettside kan sette den.
- [Revisjonsloggen](/nb/docs/accounts-and-roles/#audit-log) beholder hver skriving, forfatteren og IP-adressen i 13 måneder.

## Data

- Driftet tjeneste: på S33Ds egen infrastruktur, i Frankrike. Kryptering under overføring (HTTPS).
- Forklaringer og etteranalyser skrives av modellen til S33D, på S33Ds egne servere: ingenting går til en KI-leverandør.
- [Maskering](/nb/docs/logs/#masking-sensitive-data) fjerner hemmeligheter før de skrives, som standard for regelen `secrets`: logger, kommandolinjer til prosesser, sporinger, databasespørringer, RUM, hendelser, utdata fra handlinger og konteksten som sendes til modellen. Egendefinerte uttrykk kjører på en motor med lineær tid (RE2).
- Syntetiske tester og webhooks som kjøres fra S33D, retter seg bare mot offentlige adresser: det interne nettverket til S33D er stengt for dem.
- Offentlige statussider og delte dashbord viser bare det du har valgt.
- Egendrift: ingenting forlater serveren din.

Behandlingen av personopplysninger er beskrevet i [personvernerklæringen](/nb/privacy/).

## Meld fra om en sårbarhet

Skriv til [contact@s33d.fr](mailto:contact@s33d.fr) med trinnene for å gjenskape den. Gi oss tid til å rette den før noen offentliggjøring.
