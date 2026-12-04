---
id: downtimes
path: /ro/docs/downtimes/
title: Perioade de nefuncționare programate
nav: Nefuncționare
section: Alertare și acțiune
order: 42
updated: 2026-11-19
description: Pune monitoare, gazde sau etichete în perioadă de nefuncționare în HYPHA, o dată sau programat, fără să pierzi istoricul.
lead: În timpul unei perioade de nefuncționare, HYPHA continuă să evalueze și să înregistreze, dar nu notifică pe nimeni.
---
## Ce face o perioadă de nefuncționare

- Monitoarele acoperite sunt evaluate și stările lor sunt înregistrate; nicio notificare nu pleacă.
- Grupurile vizate poartă marcajul „nefuncționare” în vizualizarea Probleme.
- La final, un grup care nu este încă OK notifică în mod normal, o singură dată.
- Un eveniment marchează începutul și sfârșitul.
- Pe o pagină de stare, o componentă aflată în nefuncționare arată acest lucru.

## Domeniu

- **Monitoare**: o listă sau toate.
- **Etichete**: grupul sau gazda trebuie să poarte toate etichetele indicate (`env:preprod`, `role:db`).
- **Grupuri**: grupuri anume (`host:web-02`).

## Durată și recurență

- O singură dată: acum pentru o durată (1 h, 4 h, 1 zi sau personalizată) sau între două date.
- În fiecare zi, în fiecare săptămână (zilele alese) sau în fiecare lună (ziua din lună), la o oră dată, pentru o durată, în fusul orar ales, până la o dată de final opțională.

## Unde se setează

- Pagina **Perioade de nefuncționare**: listă (cele active primele), creare cu o previzualizare a monitoarelor afectate.
- Pagina unei gazde: **Pune în nefuncționare** (1 h, 4 h, 1 zi, personalizat).
- Pagina unui monitor și un rând din vizualizarea Probleme.
- Prin API: `POST /api/v1/downtimes` cu `{"duration_s": 3600, …}` pornește imediat (vezi [API](/ro/docs/api/)).
