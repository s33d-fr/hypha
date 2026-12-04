---
id: security
path: /ro/docs/security/
title: Securitate
nav: Securitate
section: Administrare
order: 54
updated: 2026-12-02
description: "Măsurile de securitate HYPHA: agent fără port deschis, actualizări semnate, conectori doar în citire, reparații pe listă de permisiuni, chei stocate ca amprentă, mascare, audit, găzduire în Franța."
lead: Ce face HYPHA ca să limiteze ce poate face un agent, o cheie sau un cont și încotro merg datele tale.
---
## Agentul

- **Niciun port deschis** implicit pe gazdă: agentul își trimite datele prin HTTPS și interoghează singur serverul pentru instrucțiuni. StatsD și releul OTLP ascultă doar pe loopback; orice altă adresă declanșează un avertisment.
- **Receptoare de rețea, dezactivate implicit**: două receptoare deschid un port pe fiecare adresă a gazdei odată ce le activezi. Capcanele SNMP (`snmp.traps`) ascultă pe portul UDP 162. Recepția syslog (`syslog`) ascultă pe portul 514, prin UDP și TCP. Ca să le restrângi, setează o adresă de ascultare precisă (`snmp.traps.listen`, `syslog.udp`, `syslog.tcp`), listează expeditorii syslog permiși în `syslog.allowed_sources` și filtrează aceste porturi la firewall.
- **Routere și apărare**: agentul citește routerul doar în citire și nu schimbă nimic pe el; dintre dispozitivele conectate, doar numărul lor părăsește rețeaua, iar fiecare deschidere a routerului este trimisă cu portul ei și cu adresa locală vizată. Jurnalele de acces web sunt citite pe loc și nu sunt trimise niciodată. Conectările Windows (4624, 4625), pe care agentul le citește implicit pentru apărare, rămân pe gazdă, dacă nu adaugi canalul Security în listă. Pentru a recunoaște dispozitivele deja văzute, agentul păstrează pe gazdă un hash cu sare al adreselor lor MAC; acest hash nu este anonim și nu părăsește niciodată gazda. Apărarea detectează, dar nu blochează nimic. Vezi [Routere și apărare](/ro/docs/boxes-and-defense/).
- **Certificatul serverului este verificat**; dezactivarea verificării (`tls_skip_verify`) declanșează un avertisment.
- **Privilegii**: pe Linux, agentul rulează ca root ca să citească toate jurnalele și `/proc`. Unitatea systemd îl întărește: `/usr`, `/boot` și `/etc` doar în citire pentru el, `/home` doar în citire, `/tmp` privat, fără escaladare de privilegii, scrieri doar sub `/var/lib/hypha`, plafoane de CPU și memorie. Pe Windows, rulează ca serviciu LocalSystem.
- **Configurație**: `hypha.yaml` în modul 600. Secretele (SNMP, baze de date, cloud-uri) rămân în configurația agentului și nu ajung niciodată la server; `check-config` le arată mascate.

## Actualizări semnate

Fiecare binar publicat este listat în `SHA256SUMS`, semnat cu **ed25519**. Agentul verifică semnătura cu cheia publică încorporată în el, apoi suma binarului, apoi îl rulează ca să-i verifice versiunea și configurația, înainte să-l instaleze. O semnătură lipsă sau greșită oprește actualizarea. Vezi [Flotă și actualizări](/ro/docs/fleet/).

Instalarea prin script verifică suma SHA-256 a binarului descărcat.

## Conectori doar în citire

Fiecare conector cere cea mai mică permisiune de citire pe care o oferă furnizorul:

| Conector | Permisiune cerută |
|---|---|
| AWS | `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`, `ec2:DescribeVolumes`, `cloudwatch:DescribeAlarms`, `sts:GetCallerIdentity` |
| Azure | Rolul Reader pe abonament |
| Google Cloud | `roles/compute.viewer` |
| OVHcloud | cheie „consumer” limitată la `GET` |
| Scaleway | `InstancesReadOnly`, `ElasticMetalReadOnly` |
| vSphere | Rolul ReadOnly |
| Proxmox VE | token cu rolul PVEAuditor |
| Kubernetes | `get`, `list`, `watch` pe noduri, pod-uri, evenimente, sarcini de lucru; fără secrete, jurnale sau `exec` |
| Baze de date | `pg_monitor`, `PROCESS` și `REPLICATION CLIENT`, `clusterMonitor`, eticheta RabbitMQ `monitoring`; sesiuni doar în citire |
| SNMP | cont v3 doar în citire, `authPriv` recomandat |

## Reparații pe listă de permisiuni

Acțiunile la distanță sunt dezactivate implicit. Când sunt activate, lasă să treacă doar acțiuni numite, pe serviciile permise de configurația gazdei, cu o listă de interdicții (SSH, agentul însuși, systemd). Nicio comandă liberă; un script este desemnat prin numele lui, iar calea vine de la gazdă. O acțiune trebuie aprobată de un administrator și expiră dacă nimeni n-o preia. Vezi [Explică și repară](/ro/docs/explain-and-repair/).

## Conturi, chei și evidențe

- Patru roluri (cititor, membru, administrator, proprietar).
- Chei de 40 de caractere aleatorii; HYPHA păstrează doar amprenta lor SHA-256 și le arată o singură dată. O cheie de ingestie nu deschide API-ul interfeței.
- Secretele canalelor de notificare nu mai sunt afișate niciodată.
- O scriere făcută prin interfață (cookie de sesiune) este acceptată doar dacă vine de la adresa HYPHA (`Sec-Fetch-Site`, `Origin` sau `Referer`): niciun alt site, nici măcar un subdomeniu vecin, nu acționează în numele tău. Prin HTTPS, cookie-ul de sesiune are prefixul `__Host-`: niciun alt site nu îl poate seta.
- [Jurnalul de audit](/ro/docs/accounts-and-roles/#audit-log) păstrează 13 luni fiecare scriere, autorul ei și adresa IP.

## Date

- Serviciu găzduit: pe infrastructura proprie a S33D, în Franța. Criptare în tranzit (HTTPS).
- Explicațiile și post-mortem-urile sunt scrise de modelul S33D, pe serverele lui: nimic nu merge la un furnizor de IA.
- [Mascarea](/ro/docs/logs/#masking-sensitive-data) elimină secretele înainte de scriere, implicit cu regula `secrets`: jurnale, linii de comandă ale proceselor, urme, interogări de baze de date, RUM, evenimente, rezultatele acțiunilor și contextul trimis modelului. Expresiile personalizate rulează pe un motor în timp liniar (RE2).
- Testele sintetice și webhook-urile rulate de la S33D vizează doar adrese publice: rețeaua internă a S33D le este închisă.
- Paginile de stare publice și panourile de control partajate expun doar ce ai ales.
- Găzduire proprie: nimic nu părăsește serverul tău.

Prelucrarea datelor cu caracter personal este descrisă în [politica de confidențialitate](/ro/privacy/).

## Raportează o vulnerabilitate

Scrie la [contact@s33d.fr](mailto:contact@s33d.fr) cu pașii pentru a o reproduce. Te rugăm să ne lași timp s-o reparăm înainte de orice divulgare.
