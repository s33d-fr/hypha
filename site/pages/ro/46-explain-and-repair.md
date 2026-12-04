---
id: explain
path: /ro/docs/explain-and-repair/
title: Explicarea unei defecțiuni și reparare dintr-un clic
nav: Explică și repară
section: Alertare și acțiune
order: 46
updated: 2026-11-19
description: "Cum explică HYPHA o defecțiune împreună cu dovezile ei, în limba ta, cu modelul de IA al S33D, apoi propune o acțiune numită pe care o aprobi dintr-un clic și pe care agentul o execută."
lead: HYPHA îți spune ce se întâmplă, cauza probabilă și dovezile ei, remedierea. Când remedierea este o acțiune cunoscută, ți-o propune; un om o aprobă, agentul o execută.
---
{{video:4-alerte-expliquee}}

## Explică

Butonul **Explică** se află pe o alertă (vizualizarea Probleme, prezentarea generală, monitoare), pe pagina unei gazde, în detaliile unei linii de jurnal, pe o urmă și pe o eroare de aplicație.

HYPHA adună atunci, în interiorul spațiului de lucru și pentru obiectul vizat:

- gazda: sistem, nuclee, memorie, etichete, ultimul contact;
- monitorul: interogare, praguri, stare, valoare și ultimele sale zece schimbări;
- verificările gazdei care nu sunt OK;
- jurnalele ei din ultimele 30 de minute, erorile primele, mesajele repetate grupate;
- evenimentele ei din ultimele 24 de ore;
- metricile ei din ultimele 30 de minute, rezumate (CPU, memorie, încărcare, discuri, swap, rețea);
- cele mai solicitante procese ale ei;
- pentru o urmă, span-urile cu eroare și calea critică.

Modelul răspunde în patru părți: **Ce se întâmplă**, **Cauză probabilă** (cu dovezile ei: o linie de jurnal, o valoare măsurată), **Remediere** (comenzi pentru sistemul gazdei), **Prevenire**. Nu are voie să inventeze nimic; dacă dovezile nu sunt suficiente, spune asta și precizează ce să verifici. Panoul arată și modelul folosit, durata și contextul citit.

### Unde rulează modelul

- **Serviciu găzduit**: pe serverele GPU ale S33D, în Franța. Datele trimise modelului nu ajung la niciun terț.
- **Găzduire proprie**: pe propriul tău server de modele de tip Ollama (`HYPHA_LLM_URL`). Fără server de modele, butonul nu apare.

Limită: 60 de explicații pe oră și pe spațiu de lucru; numărul lunar depinde de formulă (vezi [prețurile](/ro/pricing/)).

## Reparare dintr-un clic

HYPHA citește din nou partea **Remediere**. Dacă găsește o acțiune pe care o cunoaște (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), o propune ca buton, de exemplu „Repornește shop-worker.service pe web-01”, cu două condiții: agentul gazdei acceptă acea acțiune, iar unitatea sau serviciul există pe gazdă.

1. Un clic deschide o confirmare: acțiune, gazdă, motiv.
2. Dacă ești administrator, acțiunea este creată și aprobată în același pas. Altfel, așteaptă aprobarea unui administrator la **Setări › Acțiuni**. Dacă organizația ta cere aprobarea de către altcineva decât autorul, acțiunea așteaptă întotdeauna un al doilea administrator.
3. Agentul o primește prin canalul său de control, verifică dacă este permisă, o execută, apoi returnează codul de ieșire și rezultatul.
4. Urmărirea este în direct: în așteptare, trimisă, în execuție, reușită sau eșuată. Agentul trimite imediat starea unității.

O acțiune neaprobată expiră după o oră; o acțiune aprobată pe care agentul nu a preluat-o expiră după 10 minute. Totul ajunge în [jurnalul de audit](/ro/docs/accounts-and-roles/#audit-log).

## Aprobare și semnătură

- **O persoană, nu o cheie.** Aprobarea sau respingerea unei acțiuni cere o sesiune deschisă în interfață: o cheie de aplicație, chiar creată de un administrator, este refuzată.
- **Patru ochi.** **Setări › Acțiuni › Cere aprobarea altcuiva decât autorul**: dezactivat implicit (un administrator singur repară dintr-un clic); când este activat, autorul unei acțiuni nu o poate aproba.
- **Semnătură.** Fiecare acțiune aprobată este semnată cu cheia de aprobare a organizației tale. Agentul verifică semnătura cu cheia pe care a fixat-o, apoi execută doar ce este semnat: o acțiune nesemnată, o semnătură greșită sau o acțiune destinată altui agent este refuzată, cu motivul.

Fixează cheia în configurația fiecărui agent (recomandat): `signing_key: "<public key in base64>"` în blocul `actions`. Este afișată, gata de copiat, la **Setări › Acțiuni**.

Fără `signing_key`, agentul fixează prima cheie anunțată de server și o păstrează în folderul său de stare (`actions_signing_key.json`). Un agent cu o cheie fixată refuză orice acțiune pe care acea cheie nu o semnează. În găzduire proprie, semnarea cere `HYPHA_SECRET`: fără el, acțiunile pleacă nesemnate, ca înainte.

## Ce acceptă agentul

Acțiunile sunt **dezactivate implicit**. Pe fiecare gazdă, tu decizi:

```yaml
actions:
  enabled: true
  allow: [restart_service, start_service]        # allowed actions
  services: ["nginx*", "shop-*"]                 # targeted units or services
  deny_services: ["sshd*", "ssh*", "hypha-agent*", "systemd-*"]
  scripts:
    clear-cache: /etc/hypha/scripts/clear-cache.sh
  timeout: 120s
```

- Nicio comandă liberă: doar acțiuni numite (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- O acțiune din afara listei, un serviciu interzis sau o acțiune expirată sunt refuzate de agent, cu motivul.
- Serviciul propriu al agentului nu este atins niciodată.
- Un script este desemnat prin numele lui; calea lui vine din configurația agentului, niciodată de la server. Rulează fără argumente, iar rezultatul lui este limitat la 64 KiB.
- Un script rulează doar dacă nimeni în afară de administrator nu îl poate înlocui: pe Linux, deținut de root, iar nici fișierul, nici vreun folder până la `/` nu poate fi scris de grup sau de toată lumea; pe Windows, fișierul și folderele lui pot fi scrise doar de SYSTEM, Administrators sau TrustedInstaller.
- Pe Windows, `deny_services` interzice implicit și `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` și `WinRM`, iar regulile se aplică numelui real al serviciului, chiar și când este cerut după numele afișat.
- Într-un container, acțiunile asupra serviciilor gazdei nu sunt disponibile.

O acțiune poate fi propusă și manual, prin formularul de propunere (acțiune, unitate sau script, motiv) sau prin [API](/ro/docs/api/). Istoricul și acțiunile în așteptare se găsesc la **Setări › Acțiuni**.
