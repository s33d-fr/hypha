---
id: alerts
path: /ro/docs/alerts-and-channels/
title: Alerte, vizualizarea Probleme și canale de notificare
nav: Alerte și canale
section: Alertare și acțiune
order: 41
updated: 2026-12-19
description: "Vizualizarea Probleme din HYPHA, confirmarea, prioritățile, escaladările, canalele de notificare (e-mail, notificări push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) și instrumentele de gestionare a tichetelor: GLPI, ServiceNow, Jira, iTop, Znuny, Redmine."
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
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | instrumente de gestionare a tichetelor, conectate în Setări › Gestionarea tichetelor (vezi mai jos) |

Fiecare trimitere are 10 secunde ca să reușească și două reîncercări. Secretele unui canal (tokenuri, chei, anteturi) nu mai sunt afișate niciodată.

Notificările prin SMS, prevăzute pentru formulele Pro și Entreprise (0,10 € fără TVA fiecare), nu sunt încă deschise.

### Instrumente de gestionare a tichetelor

Setări › **Gestionarea tichetelor** conectează GLPI, ServiceNow, Jira (Cloud sau Data Center, inclusiv Jira Service Management), iTop, Znuny (sau OTRS Community) și Redmine. HYPHA deschide acolo trei feluri de tichete:

- **Probleme**: instrumentul se adaugă ca un canal la monitoarele care trebuie să deschidă tichete. Un tichet pentru fiecare monitor și grup cât timp nu este rezolvat. Implicit, doar o alertă deschide un tichet; setarea „Avertisment și alertă” adaugă avertismentele și lipsa datelor.
- **Incidente declarate**: caseta **Incidente** a unui instrument deschide acolo un tichet pentru fiecare incident declarat (vezi [Incidente](/ro/docs/incidents/)), oricare ar fi gravitatea sa. Fiecare schimbare de stare scrie o notă; incidentul rezolvat rezolvă tichetul. Tichetele unui incident sunt afișate pe pagina sa.
- **Mentenanțe**: cu caseta mentenanțelor, fiecare mentenanță planificată devine o **schimbare** (vezi [Nefuncționare](/ro/docs/downtimes/)), cu fereastra sa. O modificare scrie o notă; sfârșitul ferestrei sau ștergerea mentenanței o închide (ServiceNow și iTop: doar o notă, închiderea unei schimbări rămâne la procesul lor de gestionare a schimbărilor). O mentenanță deja încheiată la creare nu deschide nimic; o mentenanță recurentă deschide o singură schimbare.

Titlul poartă o referință stabilă (`[HYPHA-1a2b3c4d5e]`), scrisă și în câmpul de corelare din ServiceNow și ca etichetă Jira. Notificările ulterioare (memento, escaladare, instabilitate, repetare) scriu o notă pe tichetul deschis. La revenire, HYPHA rezolvă tichetul, apoi îl recitește: o rezolvare pe care instrumentul nu a aplicat-o este afișată ca eroare.

**Verificare periodică**: la fiecare două minute, HYPHA recitește fiecare tichet deschis. Numărul, starea și persoana atribuită sunt afișate pe problemă, pe incident și în Setări › Gestionarea tichetelor. Un tichet închis manual în instrument nu închide niciodată alerta; o revenire care nu a putut fi transmisă este recuperată la această recitire.

Nimic nu se pierde când instrumentul nu poate fi accesat: cererea așteaptă în coada HYPHA și este reîncercată după 1, 2, 5, 15, 30, apoi 60 de minute (sau după întârzierea cerută de instrument) timp de 24 de ore. Înainte de fiecare creare, HYPHA caută referința în instrument: o trimitere întreruptă după creare preia tichetul existent în loc să deschidă un al doilea. **Trimite un test** deschide un tichet, scrie în el o notă și îl rezolvă imediat.

| Instrument | Acces | Ce face HYPHA |
|---|---|---|
| GLPI | adresa API REST (`apirest.php`), token de aplicație, tokenul API al unui utilizator (Preferences › Remote access keys), de preferință un cont de serviciu cu profilul Technician | tichet (incident sau cerere), urmăriri, soluție (starea „Solved”); mentenanța ca schimbare, rezolvată la sfârșit. Urgența după prioritatea monitorului. Opțional: entitate, categorie ITIL, sursa cererii |
| ServiceNow | adresa instanței, cont și parolă sau client OAuth; rolul itil | incident, note de lucru, stare și cod de rezolvare configurabile (cod gol: un cod activ al instanței); mentenanța ca cerere de schimbare (`change_request`, tip configurabil), notă la sfârșit |
| Jira | adresa site-ului, token API (Cloud) sau token de acces personal (Data Center), cheia proiectului | tichet de tipul ales (tipuri opționale pentru incidente și mentenanțe), comentarii, tranziție către o stare finalizată |
| iTop | adresă, cont cu profilul „REST Services User”, organizație, echipă și agent | cerere de utilizator (sau incident, clasă configurabilă), jurnal privat; la revenire, atribuire echipei și agentului (iTop nu rezolvă o cerere nouă), apoi rezolvare; mentenanța ca schimbare normală, notă la sfârșit, închiderea lăsată procesului de gestionare a schimbărilor |
| Znuny | adresă terminată în `/otrs`, agent și parolă, utilizator client existent, serviciu web importat din șablonul GenericTicketConnectorREST | tichet în coada aleasă cu un articol intern, apoi articole interne, stare de închidere configurabilă („closed successful”); mentenanța ca tichet de tipul ales. Recitirile trec printr-o sesiune Znuny: parola nu apare niciodată într-o adresă |
| Redmine | adresă, cheie API (serviciul web REST activat), proiect | tichet din trackerul ales, note, stare închisă; mentenanța ca tichet datat cu fereastra |

GLPI, iTop, Znuny și Redmine acceptă o adresă http pentru un instrument din rețeaua ta; ServiceNow și Jira cer https. Un instrument aflat într-o rețea privată este accesat doar când spațiul de lucru permite țintele private (găzduire proprie).

Testat în decembrie 2026 cu Jira Cloud, o instanță de dezvoltator ServiceNow (cont doar cu rolul itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 și Redmine 6.1.7: pentru fiecare, testul canalului, incident declarat deschis, apoi rezolvat, mentenanță deschisă ca schimbare, apoi închisă, atribuire făcută în instrument și apoi recitită. Jira: o alertă reală a deschis un tichet în 30 de secunde, iar un tichet închis manual a fost recitit fără ca alerta să se închidă. ServiceNow: „Solution provided” nu mai există pe această instanță; lăsat gol, codul de rezolvare este ales dintre codurile pe care instanța le acceptă.

## Escaladări

În opțiunile unui monitor: dacă un grup rămâne non-OK și neconfirmat după o întârziere (de exemplu 15 minute), HYPHA notifică alte canale, cu mesajul lor propriu. Mai mulți pași pot urma unul după altul.

## Rapoarte programate

**Setări › Rapoarte** trimite prin e-mail, după programul ales:

- un **rezumat**: disponibilitatea gazdelor, alerte pe prioritate, cele mai zgomotoase monitoare, durata problemelor, SLO-uri, incidente, gazde apărute sau dispărute, actualizări de securitate în așteptare, certificate de reînnoit în 30 de zile;
- **starea SLO-urilor**;
- un **panou de control** redat ca valori și grafice mici.

Fiecare raport are o previzualizare și un buton de trimitere imediată.
