---
id: explain
path: /hr/docs/explain-and-repair/
title: Objašnjenje ispada i popravak jednim klikom
nav: Objašnjenje i popravak
section: Alarmi i djelovanje
order: 46
updated: 2026-11-19
description: Kako HYPHA objašnjava ispad s dokazima, na vašem jeziku, modelom umjetne inteligencije tvrtke S33D, a zatim predlaže imenovanu radnju koju odobravate jednim klikom i koju izvršava agent.
lead: "HYPHA vam kaže što se događa, koji je vjerojatni uzrok i koji su njegovi dokazi te kakav je popravak. Kad je popravak poznata radnja, predlaže je: čovjek je odobrava, agent je izvršava."
---
{{video:4-alerte-expliquee}}

## Objašnjenje

Gumb **Objasni** nalazi se na alarmu (prikaz Problemi, pregled, monitori), na stranici hosta, u detaljima retka dnevnika, na tragu i na pogrešci aplikacije.

HYPHA zatim u prostoru prikuplja za dotični objekt:

- host: sustav, jezgre, memoriju, oznake, zadnji kontakt;
- monitor: upit, pragove, stanje, vrijednost i njegovih deset posljednjih promjena;
- provjere hosta koje nisu OK;
- njegove dnevnike iz posljednjih 30 minuta, najprije pogreške, ponovljene poruke su grupirane;
- njegove događaje iz posljednja 24 sata;
- njegove metrike iz posljednjih 30 minuta u sažetku (CPU, memorija, opterećenje, diskovi, swap, mreža);
- njegove najzahtjevnije procese;
- za trag, spanove s pogreškom i kritični put.

Model odgovara u četiri dijela: **Što se događa**, **Vjerojatni uzrok** (s dokazima: redak dnevnika, izmjerena vrijednost), **Popravak** (naredbe za sustav hosta), **Kako to spriječiti**. Ne smije ništa izmišljati; ako dokazi nisu dovoljni, to kaže i navodi što provjeriti. Ploča prikazuje i korišteni model, trajanje i pročitani kontekst.

### Gdje se model izvodi

- **Hostirana usluga**: na GPU poslužiteljima tvrtke S33D u Francuskoj. Podaci poslani modelu ne idu nijednoj trećoj strani.
- **Vlastiti hosting**: na vašem poslužitelju modela u stilu Ollame (`HYPHA_LLM_URL`). Bez poslužitelja modela gumb se ne prikazuje.

Ograničenje: 60 objašnjenja na sat po prostoru; mjesečni broj ovisi o paketu (vidi [cjenik](/hr/pricing/)).

## Popravak jednim klikom

HYPHA ponovno čita dio **Popravak**. Ako pronađe radnju koju poznaje (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), predlaže je kao gumb, na primjer „Ponovno pokreni shop-worker.service na web-01”, uz dva uvjeta: agent hosta prihvaća tu radnju, a jedinica ili servis postoji na hostu.

1. Klik otvara potvrdu: radnja, host, razlog.
2. Ako ste administrator, radnja se stvara i odobrava u istom koraku. Inače čeka odobrenje administratora u **Postavke › Radnje**. Ako vaša organizacija zahtijeva odobrenje nekoga drugog osim autora, radnja uvijek čeka drugog administratora.
3. Agent je prima preko svojeg kontrolnog kanala, provjerava je li dopuštena, izvršava je, a zatim vraća izlazni kôd i ispis.
4. Praćenje je uživo: na čekanju, poslano, u tijeku, uspjelo ili neuspjelo. Agent odmah šalje stanje jedinice.

Neodobrena radnja istječe nakon jednog sata; odobrena radnja koju agent nije preuzeo istječe nakon 10 minuta. Sve ide u [revizijski dnevnik](/hr/docs/accounts-and-roles/#audit-log).

## Odobrenje i potpis

- **Osoba, a ne ključ.** Odobravanje ili odbijanje radnje zahtijeva sesiju otvorenu u sučelju: ključ aplikacije, čak i onaj koji je stvorio administrator, odbija se.
- **Četiri oka.** **Postavke › Radnje › Zahtijevaj odobrenje nekoga drugog osim autora**: prema zadanim postavkama isključeno (jedini administrator popravlja jednim klikom); kad je uključeno, autor radnje ne može je odobriti.
- **Potpis.** Svaka odobrena radnja potpisana je ključem za odobrenje vaše organizacije. Agent provjerava potpis ključem koji ima prikvačen, a zatim izvršava samo potpisano: nepotpisana radnja, pogrešan potpis ili radnja namijenjena drugom agentu odbija se uz navođenje razloga.

Ključ prikvačite u konfiguraciji svakog agenta (preporučeno): `signing_key: "<public key in base64>"` u bloku `actions`. Prikazan je, spreman za kopiranje, u **Postavke › Radnje**.

Bez `signing_key` agent prikvačuje prvi ključ koji poslužitelj objavi i čuva ga u svojoj mapi stanja (`actions_signing_key.json`). Agent s prikvačenim ključem odbija svaku radnju koju taj ključ ne potpisuje. Kod vlastitog hostinga potpisivanje zahtijeva `HYPHA_SECRET`: bez njega radnje odlaze nepotpisane, kao prije.

## Što agent prihvaća

Radnje su **prema zadanim postavkama isključene**. Na svakom hostu odlučujete vi:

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

- Nema slobodne naredbe: samo imenovane radnje (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Radnju izvan popisa, zabranjeni servis ili isteklu radnju agent odbija uz navođenje razloga.
- Agentov vlastiti servis nikad se ne dira.
- Skripta se označava imenom; njezina putanja dolazi iz konfiguracije agenta, nikad s poslužitelja. Izvršava se bez argumenata, a njezin ispis ograničen je na 64 KiB.
- Skripta se izvršava samo ako je nitko osim administratora ne može zamijeniti: na Linuxu u vlasništvu korisnika root, a ni datoteka ni bilo koja mapa do `/` nisu zapisive za grupu ili za sve; na Windowsu su datoteka i njezine mape zapisive samo za SYSTEM, Administrators ili TrustedInstaller.
- Na Windowsu `deny_services` prema zadanim postavkama zabranjuje i `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` i `WinRM`, a pravila vrijede za pravo ime servisa, čak i kad se traži prema prikazanom imenu.
- U spremniku radnje na servisima hosta nisu dostupne.

Radnja se može predložiti i ručno, preko obrasca za prijedlog (radnja, jedinica ili skripta, razlog) ili preko [API-ja](/hr/docs/api/). Povijest i radnje na čekanju nalaze se u **Postavke › Radnje**.
