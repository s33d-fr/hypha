---
id: boxes-defense
path: /ro/docs/boxes-and-defense/
title: "Routere și apărarea gazdei: Freebox, Livebox, porturi deschise, eșecuri de autentificare, sondare web"
nav: Routere și apărare
section: Integrări
order: 29
updated: 2026-12-04
description: "HYPHA citește Freebox sau Livebox doar în citire (linie, debit, dispozitive, tot ce deschide routerul către internet) și supraveghează gazda: porturi în ascultare, valuri de eșecuri de autentificare, sondare web, alerte Suricata."
lead: Află ce deschide routerul tău către internet și ce ascultă serverele tale, fii avertizat când se schimbă, vezi valurile de conectări eșuate și sondarea web. Doar detecție, nimic nu este blocat.
---
## Pe scurt

| Parte | Ce citește agentul | Ce este trimis către HYPHA |
|---|---|---|
| Router | Interfața locală a routerului, prin HTTPS | Linia, debitul, temperaturile, numărul de dispozitive, lista a ceea ce deschide routerul |
| Porturi în ascultare | Socket-urile gazdei | Porturile în ascultare pe o adresă de rețea, cu procesul lor |
| Autentificare | Jurnalele deja colectate | Numărul de eșecuri, adresele peste prag, contul unei conectări reușite imediat după un val |
| Sondare web | Jurnale de acces, citite pe loc | Numărul de sonde, adresele peste prag, trei cereri eșantion |

Apărarea este activă implicit pe fiecare agent începând cu 0.17.0. Un router se declară în configurație.

## Routere

HYPHA citește **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution și Pro dacă interfața lui locală este deschisă) și **Livebox** (verificat pe un Livebox 7). Routerele Bouygues Telecom și SFR nu sunt încă acceptate. Agentul rulează pe o mașină din rețeaua routerului: nu se instalează în router.

Citirile merg prin HTTPS. Certificatul routerului nu este semnat de nicio autoritate publică: la primul contact, agentul fixează cheia autorității care îl semnează (sau a certificatului însuși) și numele ei, apoi refuză orice alt certificat. Un eveniment care semnalează fixarea certificatului routerului o spune.

Ce părăsește rețeaua ta: starea liniei, debitul, temperaturile, **numărul** de dispozitive conectate și active și lista a ceea ce deschide routerul către internet, cu, pentru fiecare deschidere, portul, adresa locală vizată și descrierea regulii. Niciodată adresa publică a routerului, nici lista dispozitivelor conectate: numele, adresele și adresele MAC ale lor rămân la tine. Pentru a recunoaște un dispozitiv deja văzut, agentul păstrează pe gazdă un hash cu sare al fiecărei adrese MAC (fișierul `appareils-<box>.json` din directorul de stare, uitat după 180 de zile în care dispozitivul nu a mai fost văzut): hash-ul unei adrese MAC nu este anonim și nu părăsește niciodată gazda. Se trimite doar numărul dispozitivelor nevăzute niciodată până atunci (`box.devices.new`).

**Freebox.** Cere un token de citire, apoi aprobă-l pe router (săgeata dreapta a afișajului sau ecranul Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

În Freebox OS (Settings › Access management › Applications), lasă dezactivat dreptul „Modify Freebox settings”: citirea este suficientă.

**Livebox.** Contul `admin` al interfeței, cu parola într-un fișier cu modul 600. După o parolă refuzată, agentul așteaptă 15 minute înainte de a încerca din nou: Livebox își blochează interfața după mai multe eșecuri.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Ce numără agentul drept deschis către internet: fiecare redirecționare de port activă, fiecare mapare UPnP, UPnP însuși (orice dispozitiv din rețea poate atunci deschide un port), gazda expusă (DMZ), accesul la distanță la interfața routerului, serviciile routerului accesibile din internet (Freebox: acces la distanță, FTP, VPN, BitTorrent), pinhole-urile IPv6 ale Livebox și un firewall IPv6 dezactivat.

| Metrică sau verificare | Semnificație |
|---|---|
| `box.can_connect` | Citirea routerului (critic: router inaccesibil, parolă sau token refuzat, certificat schimbat) |
| `box.wan`, `box.wan.up` | Linia de internet funcționează |
| `box.wan.rate_in`, `box.wan.rate_out` | Debit în octeți pe secundă (Freebox) |
| `box.temperature`, `box.fan.speed` | Senzorii routerului (Freebox) |
| `box.devices.total`, `box.devices.active` | Numărul de dispozitive, citit la fiecare 5 minute |
| `box.devices.new` | Dispozitive pe care agentul nu le văzuse niciodată, numărate timp de o oră după prima lor apariție; prima citire înregistrează lista fără să numere nimic, iar un dispozitiv pe care routerul îl uită și apoi îl învață din nou nu contează (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Ce deschide routerul și ce este în afara referinței acceptate |

## Apărarea gazdei

Doar detecție: agentul nu blochează nimic și nu modifică niciun firewall.

**Porturi în ascultare.** Porturile TCP în ascultare și porturile UDP deschise pe o adresă de rețea a gazdei, cu procesul lor. Bucla locală (127.0.0.1, ::1) nu contează. Un port UDP din intervalul efemer este un client (rezolvare DNS, NTP): ignorat. Un port TCP din intervalul efemer se schimbă la fiecare pornire (RPC, NFS, servicii Windows): este urmărit după numele procesului. „În ascultare în rețea” nu înseamnă „accesibil din internet”: firewall-ul gazdei sau routerul îl pot închide. Porturile client DHCP (68) și DHCPv6 (546) sunt și ele ignorate. Intervalul efemer este cel al sistemului: `ip_local_port_range` pe Linux, setările TCP și UDP pe Windows, care îl pot face să înceapă mult sub 49152; pe o astfel de gazdă, un port nou al unui proces deja în ascultare nu contează, contează doar un proces nou în ascultare. Pe Windows, cele două porturi UDP rezervate (de la 512 la 1023) pe care clientul NFS le deschide ca System se schimbă la fiecare pornire: sunt urmărite ca port variabil al System. O referință stabilită de agenții 0.17.0 până la 0.17.2 trece la aceste reguli la prima citire a agentului 0.17.3, fără să anunțe nimic.

**Eșecuri de autentificare.** Citite din jurnalele pe care agentul le colectează deja: SSH, SMTP autentificat Postfix, IMAP și POP Dovecot și, pe Windows, conectările din canalul Security (4625 eșuată, 4624 reușită). Agentul citește implicit aceste două evenimente, pe gazdă: niciuna dintre aceste linii nu este trimisă. Ca să le găsești și în HYPHA, enumeră tu însuți canalul (exemplu mai jos). Eșecurile pe care Exchange le înregistrează fără adresă sursă (SMTP autentificat, IMAP și POP) se numără în pragul global. Avertisment când o adresă depășește pragul în fereastră sau când toate la un loc depășesc pragul global (atac distribuit). Critic când o conectare reușește de la o adresă care tocmai eșuase. Pe macOS, agentul nu numără eșecurile de autentificare: nu citește jurnalul unificat.

**Sondare web.** Agentul citește pe loc jurnalele de acces nginx și Apache (formatele common, combined și vhost_combined): nicio linie nu este trimisă. O cerere contează ca sondă dacă vizează un fișier sensibil (`.env`, `.git`, copii de rezervă ale configurației) sau un fișier de sistem (`etc/passwd`), din listele publice ale OWASP Core Rule Set, sau dacă urcă în arborele de directoare (`../`, codat sau nu). La pornire, citirea începe la sfârșitul fiecărui jurnal. `max_read_mb` limitează cât citește o trecere.

**Suricata.** Dacă Suricata rulează pe gazdă, fiecare alertă de severitate ridicată devine un eveniment HYPHA, grupat după semnătură, după gazda care a deschis fluxul și după țintă, cel mult o dată pe oră. Gazda păstrată este cea care a deschis fluxul, nu expeditorul pachetului alertat: un server care răspunde cererilor tale nu este niciodată numit ca origine.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Referința de expunere

La prima citire, agentul stabilește o referință: tot ce este deschis este acceptat, iar un eveniment dă lista completă, ca nimic din ce este deja deschis să nu rămână nevăzut. După aceea, orice element deschis din afara referinței pune verificarea (`box.exposure` sau `defense.listeners`) în avertisment. Alerta dispare de îndată ce elementul se închide sau când îl accepți pe gazda agentului:

```bash
sudo hypha-agent exposition                     # what is open; "+" = outside the reference
sudo hypha-agent exposition accepter listeners  # accept the host's ports
sudo hypha-agent exposition accepter box-freebox
```

## Monitoare și panouri de control gata făcute

Șabloane de monitoare: „Router inaccesibil sau citire refuzată”, „Linia de internet a routerului este căzută”, „Routerul deschide ceva nou către internet”, „Router prea fierbinte”, „Dispozitiv nou pe router”, „Port nou în ascultare în rețea”, „Val de eșecuri de autentificare”, „Val de sondare web”. Panouri de control gata făcute: „Router de internet” și „Apărarea gazdei”. Vezi și [Securitate](/ro/docs/security/).

## Limite

Citit pe routere reale: Freebox Delta (Freebox OS 4.13) și Livebox 7. Netestat încă pe un router real: o mapare UPnP (UPnP este dezactivat pe routerele noastre), Freebox Pop, Ultra și Pro și comanda `freebox-autoriser`, care cere o apăsare pe router (testată pe un router simulat). Apărarea raportează; nu garantează că niciun atac nu trece.
