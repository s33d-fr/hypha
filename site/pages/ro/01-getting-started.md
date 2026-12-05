---
id: getting-started
path: /ro/docs/getting-started/
title: Primii pași cu HYPHA
nav: Primii pași
section: Primii pași
order: 2
updated: 2026-11-19
description: Creează un cont HYPHA, instalează primul agent și primește prima alertă, în zece minute.
lead: Un cont, un agent, iar primele date ajung în mai puțin de un minut. Socotește zece minute.
---
## 1. Creează un cont

1. Deschide [hypha.s33d.fr](https://hypha.s33d.fr) și alege **Conectează-te**.
2. Conectează-te cu contul tău S33D sau creează unul: adresă de e-mail sau cont Google, Microsoft, Apple, Facebook ori GitHub.
3. La prima conectare, HYPHA îți creează **spațiul** cu formula Découverte, gratuită și fără card bancar.

Un spațiu nou vine cu:

- un canal de notificare prin e-mail către adresa contului tău;
- șase monitoare legate de acest canal: gazda nu raportează, disc aproape plin, memorie saturată, unitate systemd eșuată, serviciu Windows oprit, certificat aproape de expirare (numele lor sunt deocamdată în franceză; redenumește-le cum vrei).

Ești avertizat despre o pană frecventă fără să configurezi nimic.

> Datele tale trebuie să rămână în sediul tău? Instalează același software pe serverul tău: vezi [Autogăzduire](/ro/docs/self-hosting/).

## 2. Instalează agentul

Deschide **Setări › Instalează agentul**. Pagina îți dă comanda pentru sistemul tău și poate crea cheia de ingestie în locul tău (butonul **Creează o cheie și inserează-o**).

Pe Linux:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Pe Windows, în PowerShell rulat ca administrator:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Detalii pe sisteme: [Linux](/ro/docs/agent-linux/), [Windows](/ro/docs/agent-windows/), [macOS](/ro/docs/agent-macos/), [Docker](/ro/docs/agent-docker/), [Kubernetes](/ro/docs/kubernetes/).

## 3. Vezi-ți datele

În mai puțin de un minut, gazda apare în **Infrastructură**. Prezentarea generală îi arată metricile; pagina gazdei îi arată procesele, jurnalele, verificările și inventarul.

Cât timp niciun agent nu este conectat, prezentarea generală afișează trei pași care te ghidează.

## 4. Primește o alertă

Cele șase monitoare implicite supraveghează deja gazda. Ca să mergi mai departe:

- **Monitoare › Monitor nou › Dintr-un șablon** oferă peste 90 de șabloane: CPU, memorie, disc plin în 48 h, certificate, baze de date, cloud-uri, Kubernetes;
- **Setări › Canale de notificare** adaugă Slack, Teams, Telegram, Discord, PagerDuty, un webhook și alte canale;
- butonul **Trimite un test** al fiecărui canal verifică dacă mesajul ajunge la destinație.

## 5. Invită-ți echipa

**Setări › Membri** invită o persoană prin adresa de e-mail, cu un rol: cititor, membru, administrator sau proprietar. Invitația devine activă la prima ei conectare. Vezi [Conturi și roluri](/ro/docs/accounts-and-roles/).

## Pașii următori

- Conectează software-ul gazdei: [Integrări](/ro/docs/integrations/) și [Baze de date](/ro/docs/databases/).
- Monitorizează dispozitivele de rețea: [SNMP](/ro/docs/snmp/).
- Citește un cont AWS, Azure, Google Cloud, OVHcloud sau Scaleway: [Cloud-uri](/ro/docs/cloud/).
- Înțelege o pană și repar-o: [Explică și repară](/ro/docs/explain-and-repair/).
