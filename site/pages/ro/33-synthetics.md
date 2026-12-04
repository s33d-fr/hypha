---
id: synthetics
path: /ro/docs/synthetics/
title: Teste sintetice
nav: Teste sintetice
section: Observare
order: 33
updated: 2026-11-19
description: "Testele sintetice HYPHA: HTTP, TCP, TLS, DNS, ICMP, parcursuri în mai mulți pași, SMTP, IMAP, circuit complet de e-mail și DNS de e-mail, de la S33D sau de la agenții tăi."
lead: HYPHA îți pune la încercare site-urile, API-urile și e-mailul la intervale regulate, de la S33D sau din interiorul rețelei tale.
---
## Tipuri de teste

| Tip | Ce verifică |
|---|---|
| `http` | starea așteptată, textul așteptat, durata, redirecționările, expirarea certificatului |
| `multistep` | un parcurs din mai multe cereri, cu aserțiuni și variabile extrase de la un pas la următorul |
| `tcp` | un port este deschis |
| `ssl` | certificatul prezentat (lanț, nume, expirare), inclusiv în spatele STARTTLS (SMTP, IMAP, POP3) |
| `dns` | răspunsul pentru o înregistrare (tip, server interogat, valoare așteptată) |
| `icmp` | răspunsul la ping |
| `smtp`, `imap` | banner, capabilități, STARTTLS sau TLS în funcție de port, certificat |
| `mail_roundtrip` | trimitere autentificată, apoi preluarea mesajului prin IMAP; sau printr-un ecou extern al cărui raport SPF și DKIM este citit |
| `mail_dns` | MX, SPF (unic, calificator final, cel mult 10 interogări), DMARC, DKIM pentru selectorii dați, liste de blocare |

Interval: de la 30 de secunde la 24 de ore; cel puțin 5 minute pentru `mail_roundtrip` și `mail_dns`.

## Aserțiuni

Testele `http`, `ssl` și fiecare pas al unui `multistep` acceptă aserțiuni:

| Aserțiune | Exemplu |
|---|---|
| `status` | egal cu 200 |
| `header` | `content-type` conține `json` |
| `body_contains` | corpul conține `Order confirmed` |
| `json_path` | `$.stock` mai mare decât 0 |
| `latency_ms` | mai mică de 800 |

Operatori: `eq`, `ne`, `lt`, `gt`, `contains`, `matches`.

### Parcursuri în mai mulți pași

Fiecare pas poate extrage o valoare (`json_path`, antet sau expresie regulată) și o poate reutiliza mai târziu ca `{{name}}` în adresă, în anteturi sau în corp. Exemplu: obții un token, apoi apelezi API-ul cu el. Rezultatul detaliază durata, starea și aserțiunile fiecărui pas.

## Locații

- **S33D**: testul rulează de pe serverele S33D, doar către adrese publice.
- **Agenții tăi** (locație privată): testul rulează din rețeaua unei gazde, inclusiv către adrese interne. Activează `synthetics.enabled: true` pe agent; el primește testele prin canalul de control și returnează rezultatele. `max_concurrent` limitează testele simultane (4 implicit). Adresele de metadate cloud (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`) sunt refuzate, inclusiv prin redirecționări, pentru ca un test să nu poată citi datele de autentificare ale gazdei; `synthetics.allow_link_local: true` în configurația agentului le permite.

Un test poate rula din mai multe locații; pagina testului arată rezultatele pe locație, iar monitorul poate alerta doar de la un anumit număr de locații în eșec. Testele `mail_roundtrip` și `mail_dns` rulează doar de la S33D.

## E-mail

Pentru un e-mail monitorizat cap la cap:

1. `smtp` pe fiecare MX (portul 25) și pe trimitere (587);
2. `imap` pe 993;
3. `ssl` cu STARTTLS pentru expirarea certificatului;
4. `mail_roundtrip`: o căsuță dedicată își trimite singură un mesaj și îl preia; fiecare rulare șterge doar propriul mesaj;
5. `mail_dns` pe fiecare dintre domeniile tale: SPF, DMARC, DKIM și liste de blocare.

Parola unei căsuțe de test este returnată mascată de API și nu este afișată niciodată.

## Alertare

Șablonul **Test sintetic în eșec** alertează după N eșecuri consecutive (2 implicit). Certificatele colectate de teste apar și în pagina **Certificate**.

## Ce numără formulele

Testele rulate de la S33D sunt numărate pe formulă; testele rulate de la agenții tăi nu sunt niciodată limitate. Vezi [prețuri](/ro/pricing/).
