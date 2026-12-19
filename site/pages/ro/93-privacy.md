---
id: privacy
kind: page
path: /ro/privacy/
title: Politica de confidențialitate HYPHA
updated: 2026-12-19
description: "Cum prelucrează S33D datele cu caracter personal în serviciul HYPHA: date de cont și de facturare, datele de monitorizare ale clienților, perioade de retenție, persoane împuternicite, găzduire în Franța, drepturile persoanelor vizate."
lead: "HYPHA este găzduită de S33D pe propria infrastructură, în Franța. Această pagină spune ce date prelucrăm, de ce, cât timp, cu cine și cum îți poți exercita drepturile. Versiunea din 17 decembrie 2026. Această traducere în română are caracter informativ; versiunea franceză prevalează."
---
> Această traducere are caracter informativ. Doar versiunea franceză face fe.

## 1. Cine îți prelucrează datele

**S33D**, un SARL francez (societate cu răspundere limitată) cu un capital social de 1000 €, Registrul Comerțului și al Societăților din Douai (RCS Douai) 131 908 329, 6 Résidence Beauséjour, 59310 Faumont, Franța. Contact pentru orice întrebare despre datele tale: [contact@s33d.fr](mailto:contact@s33d.fr).

S33D acționează în două calități:

| Date | Rolul S33D |
|---|---|
| Conturi, membri, facturare, suport, securitate și măsurarea site-ului și a interfeței | **operator** |
| Datele de monitorizare trimise de clienți (metrici, jurnale, urme, inventar, evenimente) | **persoană împuternicită de operator** pentru client, care este operatorul |

În găzduire proprie (formula Libre), S33D nu primește nicio dată: totul rămâne pe serverul clientului.

## 2. Datele pentru care S33D este operator

| Date | Scop | Temei juridic | Retenție |
|---|---|---|---|
| Cont: identificator, adresă de e-mail, nume, data ultimei autentificări | crearea și securizarea accesului, legarea de spațiile de lucru | executarea contractului | cât timp există contul; ștergere la cerere, sau în cel mult 25 de ore după ștergerea contului tău S33D |
| Spații de lucru: apartenență, rol, invitații | gestionarea drepturilor într-un spațiu de lucru | executarea contractului | cât timp există spațiul de lucru; calitatea ta de membru încetează odată cu contul |
| Sesiune: cookie-ul `__Host-hypha_session`, adresa IP și browserul sesiunii | menținerea ta autentificat | executarea contractului | 7 zile |
| Sesiunea aplicațiilor iOS și Android: token de autentificare păstrat în portchei (iOS) sau în stocarea criptată (Android) a dispozitivului, adresa IP și versiunea aplicației | menținerea autentificării în aplicație | executarea contractului | 90 de zile, reînnoite cât timp aplicația este folosită; ștearsă la deconectare |
| Notificări pe dispozitiv: tokenul dispozitivului (aplicație) sau adresa de abonare (browser), cheile de criptare a notificărilor, limba | trimiterea alertelor pe care le-ai ales | executarea contractului | cât timp notificările rămân activate; șterse de îndată ce Apple, Google sau editorul browserului semnalează că dispozitivul a dispărut |
| Jurnal de audit: autor, acțiune, obiect, dată, adresă IP, browser | securitate, dovada modificărilor | interes legitim | 13 luni; la ștergerea contului, înregistrările tale își pierd numele, adresa IP și browserul tău |
| Facturare: denumirea firmei, e-mail de facturare, țară, număr de TVA, abonament, consum, facturi | facturarea formulelor plătite | executarea contractului, obligație legală | 10 ani pentru documentele contabile |
| Schimburi cu suportul | răspunsul la cereri | executarea contractului, interes legitim | 3 ani după ultimul schimb |
| Jurnale tehnice ale serverului: adresă IP, dată, pagină cerută, browser | securitatea și buna funcționare a serviciului | interes legitim, obligație legală | cel mult 1 an |
| Măsurarea interfeței: afișări de pagini, timpi de încărcare, erori JavaScript, fără parametri de adresă | remedierea lentorilor și a erorilor din interfață | interes legitim | 30 de zile |
| Măsurarea aplicației iOS și Android, după acordul tău: ecrane deschise, gesturi, erori și blocări, apeluri către hypha.s33d.fr (adresă fără parametri, stare, durată), numărul contului tău, modelul dispozitivului și versiunea sistemului | corectarea problemelor aplicației | consimțământ, pe care îl poți retrage oricând din Setările aplicației | 30 de zile |

Contul S33D servește la autentificarea la mai multe servicii S33D. Dacă alegi să te autentifici cu Google, Microsoft, Apple, Facebook sau GitHub, S33D primește de la acel furnizor doar identificatorul tău, adresa de e-mail verificată și numele; nu are niciodată acces la parola ta.

S33D nu vinde nicio dată și nu le folosește în scopuri publicitare.

## 3. Datele de monitorizare

Datele pe care clientul le trimite Serviciului pot conține date cu caracter personal: nume de utilizatori sau adrese IP în jurnale, adrese de e-mail, nume de mașini, atribute de urme, adresele paginilor vizualizate de vizitatorii unui site urmărit prin RUM. Pentru aceste date:

- **clientul este operatorul**: el alege ce trimite, informează persoanele vizate și răspunde cererilor lor;
- **S33D este persoana împuternicită**: prelucrează aceste date doar pentru a furniza Serviciul, conform configurației clientului, în temeiul secțiunii 13 din [condițiile de vânzare](/ro/terms/); formula Entreprise include un acord de prelucrare a datelor semnat;
- explicațiile și post-mortem-urile sunt scrise de modelul de IA al S33D, pe propriile servere din Franța. Datele trimise modelului nu ajung la niciun furnizor de IA și nu sunt folosite pentru antrenarea unui model;
- clientul are instrumente pentru a limita ce trimite: mascare la sosire (regula `secrets` activată implicit; carduri, IBAN-uri, e-mailuri, numere de telefon, adrese IP publice, numere de securitate socială la alegere), filtre de excludere, linii abandonate de agent înainte de orice trimitere.

### Perioade de retenție

Perioada de vizualizare depinde de formulă; datele sunt apoi șterse la rularea curățării periodice a bazei de date, indicată în ultima coloană.

| Date | Découverte | Pro și Entreprise | Șterse cel târziu |
|---|---|---|---|
| Jurnale și urme | 3 zile | 15 zile; 30 sau 90 de zile cu opțiunea de retenție extinsă | la 16 zile după primire; cu opțiunea, la 31 sau 91 de zile |
| Metrici la rezoluție completă | 1 zi | 15 zile | 16 zile |
| Metrici la 5 minute | 30 de zile | 92 de zile | 93 de zile |
| Metrici la o oră | nu se afișează | 15 luni | 16 luni |
| Interogări de baze de date (DBM) | 15 zile | 15 zile | 16 zile |
| Evenimente RUM ale site-urilor monitorizate | 30 de zile | 30 de zile | 31 de zile |
| Sesiunile utilizatorilor site-urilor și aplicațiilor monitorizate | 30 de zile după ultima vizită | 30 de zile după ultima vizită | 31 de zile după ultima vizită |
| Procese, conexiuni de rețea, containere | 3 zile | 3 zile | 4 zile |
| Rezultate de verificare | 30 de zile | 30 de zile | 31 de zile |
| Rezultate ale testelor sintetice | 92 de zile | 92 de zile | 93 de zile |
| Evenimente și schimbări de stare ale alertelor | 13 luni | 13 luni | 14 luni |
| Inventar hardware și software | ultimul raport al fiecărei gazde | ultimul raport al fiecărei gazde | la ștergerea gazdei sau a spațiului de lucru |

Setările spațiului de lucru (monitoare, panouri de control, canale, incidente) sunt păstrate cât timp există spațiul de lucru. La cererea proprietarului, spațiul de lucru și datele sale sunt șterse fără a aștepta aceste termene, sub rezerva documentelor de facturare.

Când îți ștergi contul S33D, HYPHA șterge în condiții normale, în cel mult 25 de ore, contul tău și fiecare spațiu de lucru al cărui singur membru erai, împreună cu datele lui. Un spațiu de lucru partajat rămâne celorlalți membri: dacă erai singurul lui proprietar, devine proprietar administratorul cel mai vechi; cheile API pe care le-ai creat sunt șterse, iar adresa ta este înlocuită cu o mențiune neutră în incidente și în jurnalul de audit. Canalele de notificare rămân așa cum le-a configurat spațiul de lucru. Documentele de facturare sunt păstrate 10 ani, fără denumirea firmei, e-mailul de facturare sau codul de TVA.

## 4. Destinatari și persoane împuternicite

Datele sunt accesibile doar personalului S33D care are nevoie de ele pentru Serviciu și membrilor spațiului de lucru, în funcție de rolul lor. S33D apelează la următoarele persoane împuternicite:

| Persoană împuternicită | Rol | Date | Loc |
|---|---|---|---|
| Stripe Payments Europe, Ltd. | plata și facturarea formulelor plătite | identitate de facturare, e-mail, țară, număr de TVA, metodă de plată (introdusă la Stripe), sume | Irlanda; transferuri posibile către Statele Unite, acoperite de clauzele contractuale standard ale Comisiei Europene |
| OVH SAS | găzduirea celor două servere de releu de poștă ale S33D | e-mailuri de notificare și de raport (adresa destinatarului, conținutul alertei) | Franța |
| Apple Inc. (Apple Push Notification service), Google LLC (Firebase Cloud Messaging) și editorul browserului (Google, Mozilla, Apple, Microsoft) | livrarea notificărilor pe iPhone, iPad, telefon Android sau în browser | tokenul dispozitivului și o notificare criptată integral, pe care nu o pot citi; pe iPhone și iPad apare un text generic („Notificare nouă. Deschide HYPHA pentru a o citi.”) dacă dispozitivul nu o poate decripta | Statele Unite; transferuri acoperite de clauzele contractuale standard ale Comisiei Europene |

Nicio altă persoană împuternicită nu primește date de la Serviciu: niciun instrument de măsurare a audienței, nicio rețea publicitară, niciun furnizor de IA. Notificările SMS, anunțate ca fiind în curând, vor duce la o actualizare a acestei liste înainte de deschiderea lor.

Canalele de notificare pe care le configurează clientul (Slack, Microsoft Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie, webhook-uri) și instrumentele sale de gestionare a tichetelor (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) primesc alerte și, dacă clientul alege acest lucru, incidentele declarate și mentenanțele sale, la instrucțiunile clientului; sunt proprii furnizori ai clientului. HYPHA recitește, de asemenea, în aceste instrumente de gestionare a tichetelor, starea și persoana atribuită ale tichetelor pe care le-a deschis. De asemenea, conectorii cloud citesc conturile pe care clientul le desemnează, de la proprii săi agenți.

S33D poate comunica date autorităților care le cer într-un cadru legal.

## 5. Găzduire și transferuri

Serviciul și datele sale sunt găzduite pe propria infrastructură a S33D, în Franța. Singurele transferuri posibile în afara Uniunii Europene sunt cele ale Stripe, descrise mai sus, și cele pe care clientul le declanșează alegând un canal de notificare situat în afara Uniunii.

## 6. Securitate

S33D criptează schimburile (HTTPS), păstrează doar amprenta cheilor API, înregistrează fiecare modificare în jurnalul de audit, separă datele pe spații de lucru și aplică măsurile descrise pe pagina [Securitate](/ro/docs/security/). Nicio măsură nu elimină tot riscul: S33D îl informează pe client despre orice încălcare a securității datelor cu caracter personal care îl privește, fără întârziere nejustificată.

## 7. Cookie-uri și stocare în browser

| Nume | Tip | Scop | Durată |
|---|---|---|---|
| `__Host-hypha_session` (`hypha_session` pe un server în găzduire proprie fără HTTPS) | cookie, necesar | autentificarea la interfață | 7 zile |
| `__Host-hypha_oidc` (`hypha_oidc` fără HTTPS) | cookie, necesar | protejarea autentificării cu contul S33D | 10 minute |
| `hypha.lang`, `hypha.theme`, `hypha.nav`, `hypha.refresh` | stocare locală | limba, tema, meniul și reîmprospătarea alese | până le ștergi |
| `hypha_rum_sid` | stocare de sesiune | măsurarea performanței interfeței | 30 de minute de inactivitate și închiderea filei |
| `hypha_sid` | cookie, măsurarea audienței (după acordul tău) | legarea paginilor interfeței pe care le vezi de cererile primite de server | 30 de minute de inactivitate |

Niciun cookie publicitar sau de rețea socială. Pagina de plată Stripe setează propriile cookie-uri, guvernate de politica Stripe.

Scriptul RUM pe care clientul îl plasează pe propriile site-uri setează un cookie `hypha_sid`: un identificator de sesiune generat aleatoriu, șters după 30 de minute de inactivitate, pe care jurnalele de acces ale serverului clientului îl regăsesc (opțiunea `data-cookie="false"` îl elimină). Înregistrează paginile vizualizate, clicurile (numele elementului, niciodată o valoare introdusă) și apelurile de rețea (adresă fără parametri, stare, durată) și elimină implicit parametrii de adresă. SDK-urile Android și iOS înregistrează aceleași date în aplicațiile clientului. Sesiunile reconstituite din jurnalele de acces nu păstrează niciodată valoarea unui cookie: doar o amprentă calculată cu un secret propriu spațiului de lucru. Clientul își informează vizitatorii despre această măsurare și obține consimțământul lor atunci când legea o cere. Când clientul trimite jurnalele de acces ale serverelor sale, pagina de audiență numără și vizitele site-urilor sale și proveniența lor: o amprentă a adresei și a browserului, calculată cu același secret, servește la aceasta cel mult patru zile, apoi rămân doar numere pe zi. S33D numără astfel și vizitele pe hypha.s33d.fr.

## 8. Drepturile tale

Ai dreptul de acces, de rectificare, de ștergere, de restricționare, la portabilitate și de opoziție, precum și dreptul de a da instrucțiuni privind soarta datelor tale după moartea ta. Scrie la [contact@s33d.fr](mailto:contact@s33d.fr); răspundem într-o lună. Se poate cere o dovadă de identitate dacă există o îndoială asupra identității tale.

Pentru datele de monitorizare, contactează mai întâi clientul care folosește HYPHA: el este operatorul. S33D transmite clientului orice cerere primită.

Poți depune o plângere la CNIL, autoritatea franceză pentru protecția datelor (3 place de Fontenoy, TSA 80715, 75334 Paris Cedex 07, [cnil.fr](https://www.cnil.fr)), sau la autoritatea din țara ta.

### Ștergerea contului

Contul tău HYPHA este contul tău S33D. Pentru a-l șterge, dintr-un browser sau din aplicația HYPHA (Setări, „Șterge-mi contul”):

1. deschide [www.s33d.fr/compte/supprimer](https://www.s33d.fr/compte/supprimer) și autentifică-te;
2. confirmă ștergerea.

În 25 de ore, HYPHA îți șterge contul, sesiunile din browser și din aplicații, dispozitivele înregistrate pentru notificări, cheile API și fiecare spațiu de lucru în care erai singurul membru, împreună cu datele lui. Rămân documentele de facturare, 10 ani, fără denumirea firmei, e-mailul de facturare sau codul de TVA, și rândurile jurnalului de audit, cel mult 13 luni, fără numele, adresa IP sau browserul tău. Pentru a șterge o parte din date fără a șterge contul, scrie la [contact@s33d.fr](mailto:contact@s33d.fr).

## 9. Modificări

Această politică se poate schimba, în special odată cu funcții noi. Data versiunii se află în partea de sus a paginii; modificările importante sunt anunțate prin e-mail proprietarilor spațiilor de lucru.
