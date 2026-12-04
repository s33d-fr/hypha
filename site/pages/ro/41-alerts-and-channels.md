---
id: alerts
path: /ro/docs/alerts-and-channels/
title: Alerte, vizualizarea Probleme și canale de notificare
nav: Alerte și canale
section: Alertare și acțiune
order: 41
updated: 2026-11-21
description: "Vizualizarea Probleme din HYPHA, confirmarea, prioritățile, escaladările și cele treisprezece canale de notificare: e-mail, notificări push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, GLPI."
lead: O singură listă cu ce nu merge, sortată după prioritate, și notificări care ajung acolo unde lucrează echipa.
---
## Vizualizarea Probleme

În partea de sus a barei laterale, **Probleme** listează fiecare grup de monitor din spațiul de lucru care nu este OK, sortat după prioritate, apoi după vechime. Numărul problemelor neconfirmate rămâne vizibil în bara laterală.

Pe fiecare linie: prioritate, stare, monitor, grup, gazdă, valoare, durata curentă, confirmare, ultima notificare. Acțiuni:

- **Confirmă**, cu un comentariu: renotificările și escaladările se opresc; o revenire la OK șterge confirmarea. Selecția multiplă confirmă în masă.
- **Explică**: IA-ul S33D descrie cauza probabilă (vezi [Explică și repară](/ro/docs/explain-and-repair/)).
- **Pune în nefuncționare** (vezi [Perioade de nefuncționare](/ro/docs/downtimes/)).
- **Deschide un incident**, precompletat cu monitorul, grupul și istoricul lor (vezi [Incidente](/ro/docs/incidents/)).

Filtre: prioritate, stare, confirmat sau nu, reținut de o perioadă de nefuncționare sau de o dependență, text liber.

## Priorități

| Prioritate | Culoare | Utilizare sugerată |
|---|---|---|
| P1 | roșu | serviciu căzut pentru clienți |
| P2 | portocaliu | pană care se agravează sau care afectează o funcționalitate |
| P3 | galben | degradare de tratat în cursul zilei |
| P4 | albastru | de planificat |
| P5 | gri | informație |

## Canale de notificare

**Setări › Canale de notificare** (rolul de administrator). Fiecare canal are un buton **Trimite un test**.

| Canal | Setări |
|---|---|
| E-mail | una sau mai multe adrese; mesaj HTML simplu cu starea, valoarea, pragul, legătura către monitor și către explicație și ultimele linii de jurnal ale gazdei |
| Notificări push | toți membrii spațiului de lucru sau membri aleși; notificare pe telefoanele și calculatoarele pe care le-au activat, cu legătura către problemă și explicația ei și un buton **Confirmă** (vezi [Aplicația mobilă](/ro/docs/mobile-app/)) |
| Webhook | adresă și anteturi; corp JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adresa unui webhook de intrare |
| Telegram | tokenul botului și identificatorul conversației |
| ntfy | server, topic, token opțional |
| PagerDuty | cheie de rutare (Events API v2): declanșare, apoi rezolvare |
| Opsgenie | cheie API și regiune (EU sau US): creare, apoi închidere |
| GLPI | adresa API REST, token de aplicație și tokenul API al unui utilizator: tichet deschis la alertă, rezolvat la revenire (vezi mai jos) |

Fiecare trimitere are 10 secunde ca să reușească și două reîncercări. Secretele unui canal (tokenuri, chei, anteturi) nu mai sunt afișate niciodată.

Notificările prin SMS, prevăzute pentru formulele Pro și Entreprise (0,10 € fără TVA fiecare), nu sunt încă deschise.

### Canalul GLPI

O alertă deschide un tichet în [GLPI](https://glpi-project.org) prin API-ul său REST (`apirest.php`); revenirea îl rezolvă.

- **Alertă** (ALERT, WARN, fără date): se deschide un tichet, cu titlul format din monitor și grup, urmate de o referință stabilă (`[HYPHA-1a2b3c4d5e]`); urgența lui urmează prioritatea monitorului (P1 very high până la P5 very low). Cât timp tichetul nu este rezolvat, memento-urile, escaladările și agravările îi adaugă o **urmărire** în loc să deschidă alt tichet.
- **Revenire**: o urmărire „recuperat”, apoi o **soluție**: tichetul devine „Solved” (închiderea rămâne la GLPI și la regula sa de aprobare).
- **Trimite un test**: un tichet deschis, apoi rezolvat imediat.

Setări: adresa (`https://your-glpi/apirest.php` sau adresa GLPI, completată automat), **tokenul de aplicație** (Setup › General › API: activezi API-ul REST, apoi un client API cu tokenul său) și **tokenul API al unui utilizator** (Preferences › Remote access keys), de preferință un cont de serviciu cu profilul Technician (autorizat să creeze tichete și să adauge urmăriri și soluții). Opțional: tip (incident sau request), entitate, categorie ITIL, sursa cererii (ID-uri numerice GLPI). API-ul este accesat doar cu tokenuri: fără autentificare cu utilizator și parolă. O sesiune este deschisă, apoi închisă la fiecare trimitere. Un GLPI aflat într-o rețea privată este accesat doar când spațiul de lucru permite țintele private (găzduire proprie).

Testat cu GLPI 12.0.2 (imaginea oficială, MariaDB 11.4): tichet deschis cu urgența „very high” pentru un monitor P1, urmărire adăugată de memento, urmărire și soluție la revenire (stare „Solved”), test de canal, token respins (eroarea `ERROR_GLPI_LOGIN_USER_TOKEN` afișată ca atare).

## Escaladări

În opțiunile unui monitor: dacă un grup rămâne non-OK și neconfirmat după o întârziere (de exemplu 15 minute), HYPHA notifică alte canale, cu mesajul lor propriu. Mai mulți pași pot urma unul după altul.

## Rapoarte programate

**Setări › Rapoarte** trimite prin e-mail, după programul ales:

- un **rezumat**: disponibilitatea gazdelor, alerte pe prioritate, cele mai zgomotoase monitoare, durata problemelor, SLO-uri, incidente, gazde apărute sau dispărute, actualizări de securitate în așteptare, certificate de reînnoit în 30 de zile;
- **starea SLO-urilor**;
- un **panou de control** redat ca valori și grafice mici.

Fiecare raport are o previzualizare și un buton de trimitere imediată.
