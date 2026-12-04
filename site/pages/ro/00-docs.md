---
id: docs
path: /ro/docs/
title: Documentația HYPHA
nav: Prezentare generală
section: Primii pași
order: 1
updated: 2026-11-20
description: Documentația HYPHA, platforma de monitorizare de la S33D: instalează agentul, conectează integrări, urmărește metrici, jurnale și urme, alertează și repară.
lead: HYPHA monitorizează servere, aplicații, rețele și cloud-uri. Îți spune în limba ta cauza unei pane, apoi propune reparația, pe care o aprobi dintr-un clic.
---
## De unde începi

<div class="cards">
<a class="card" href="/ro/docs/getting-started/"><b>Primii pași</b><span>Creează un cont, instalează primul agent, primește prima alertă.</span></a>
<a class="card" href="/ro/docs/videos/"><b>Videoclipuri</b><span>Șapte demonstrații scurte, înregistrate în interfața reală.</span></a>
<a class="card" href="/ro/docs/agent-linux/"><b>Instalarea agentului</b><span>Linux, Windows, Docker și Kubernetes.</span></a>
<a class="card" href="/ro/docs/integrations/"><b>Integrări</b><span>Baze de date, e-mail, servere web, SNMP, cloud-uri și hipervizoare.</span></a>
<a class="card" href="/ro/docs/monitors/"><b>Monitoare</b><span>Praguri, anomalii, prognoze și peste 90 de șabloane gata făcute.</span></a>
<a class="card" href="/ro/docs/explain-and-repair/"><b>Explică și repară</b><span>Cauza unei pane, dovezile ei, apoi acțiunea aprobată dintr-un clic.</span></a>
<a class="card" href="/ro/docs/api/"><b>API</b><span>Chei, ingestia datelor, OpenTelemetry, automatizare.</span></a>
<a class="card" href="/ro/docs/self-hosting/"><b>Autogăzduire</b><span>Același software pe serverul tău, datele tale rămân la tine.</span></a>
</div>

## Ce face HYPHA

- **Infrastructură**: gazde Linux și Windows, procese, rețea, containere, inventar hardware și software, certificate.
- **Jurnale**: colectare, căutare în tot textul, fațete, tipare, filtre de excludere, mascarea datelor sensibile.
- **Urme**: OpenTelemetry, hartă a serviciilor, urmărirea erorilor, monitorizarea utilizatorilor reali (RUM).
- **Rețea și cloud-uri**: dispozitive SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alerte**: monitoare, vizualizarea Probleme, douăsprezece tipuri de canale, inclusiv notificări push pe telefonul tău, perioade de nefuncționare, escaladări, incidente, SLO-uri, pagini de stare.
- **Explică și repară**: AI-ul S33D descrie cauza probabilă împreună cu dovezile; o acțiune numită o aprobi dintr-un clic, iar agentul o execută.

## Două moduri de a o folosi

| | Serviciu găzduit | Autogăzduit |
|---|---|---|
| Unde se află datele | pe infrastructura proprie a S33D, în Franța | pe serverul tău |
| Formule | Découverte (gratuită), Pro, Entreprise | Libre (gratuită) |
| Cum începi | un cont S33D, apoi agentul | `docker compose up -d`, apoi agentul |

Formulele și prețurile sunt pe pagina [Prețuri](/ro/pricing/). Serverul este publicat sub licența AGPL v3, agentul sub licența Apache 2.0.

## Vocabularul HYPHA

- **Spațiu**: organizația ta în HYPHA. Membrii, cheile, monitoarele și datele aparțin unui spațiu.
- **Agent**: programul `hypha-agent`, instalat pe fiecare mașină. Trimite metrici, jurnale și verificări și interoghează dispozitivele și API-urile pe care i le dai.
- **Gazdă**: o mașină monitorizată. Un dispozitiv SNMP sau o resursă cloud apare, de asemenea, ca gazdă.
- **Monitor**: o regulă care evaluează datele și schimbă starea (OK, avertisment, alertă, fără date).
- **Grup**: o linie a unui monitor, de exemplu `host:web-02` pentru un monitor grupat pe gazdă.
