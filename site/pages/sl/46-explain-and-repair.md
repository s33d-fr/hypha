---
id: explain
path: /sl/docs/explain-and-repair/
title: Razlaga izpada in popravilo z enim klikom
nav: Razlaga in popravilo
section: Alarmi in ukrepanje
order: 46
updated: 2026-11-19
description: Kako HYPHA razloži izpad z dokazi, v vašem jeziku, z modelom umetne inteligence družbe S33D, nato predlaga poimenovano dejanje, ki ga odobrite z enim klikom in ga izvede agent.
lead: "HYPHA vam pove, kaj se dogaja, kateri je verjetni vzrok in kateri so njegovi dokazi ter kakšen je popravek. Kadar je popravek znano dejanje, ga predlaga: človek ga odobri, agent ga izvede."
---
{{video:4-alerte-expliquee}}

## Razlaga

Gumb **Razloži** je na alarmu (pogled Težave, pregled, monitorji), na strani gostitelja, v podrobnostih vrstice dnevnika, na sledi in na napaki aplikacije.

HYPHA nato v prostoru zbere za zadevni predmet:

- gostitelja: sistem, jedra, pomnilnik, oznake, zadnji stik;
- monitor: poizvedbo, pragove, stanje, vrednost in njegovih zadnjih deset sprememb;
- preverjanja gostitelja, ki niso OK;
- njegove dnevnike zadnjih 30 minut, najprej napake, ponavljajoča se sporočila so združena;
- njegove dogodke zadnjih 24 ur;
- njegove metrike zadnjih 30 minut v povzetku (CPU, pomnilnik, obremenitev, diski, izmenjevalni pomnilnik, omrežje);
- njegove najbolj zahtevne procese;
- pri sledi spane z napako in kritično pot.

Model odgovori v štirih delih: **Kaj se dogaja**, **Verjetni vzrok** (z dokazi: vrstica dnevnika, izmerjena vrednost), **Popravek** (ukazi za sistem gostitelja), **Kako to preprečiti**. Ničesar ne sme izmisliti; če dokazi ne zadoščajo, to pove in navede, kaj preveriti. Plošča prikaže tudi uporabljeni model, trajanje in prebrani kontekst.

### Kje teče model

- **Gostovana storitev**: na strežnikih GPU družbe S33D v Franciji. Podatki, poslani modelu, ne gredo nobeni tretji osebi.
- **Lastno gostovanje**: na vašem strežniku modelov v slogu Ollama (`HYPHA_LLM_URL`). Brez strežnika modelov se gumb ne prikaže.

Omejitev: 60 razlag na uro na prostor; mesečno število je odvisno od paketa (glejte [cenik](/sl/pricing/)).

## Popravilo z enim klikom

HYPHA ponovno prebere del **Popravek**. Če najde dejanje, ki ga pozna (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), ga predlaga kot gumb, na primer „Znova zaženi shop-worker.service na web-01“, pod dvema pogojema: agent gostitelja to dejanje sprejema in enota ali storitev na gostitelju obstaja.

1. Klik odpre potrditev: dejanje, gostitelj, razlog.
2. Če ste skrbnik, se dejanje ustvari in odobri v istem koraku. Sicer čaka na odobritev skrbnika v **Nastavitve › Dejanja**. Če vaša organizacija zahteva odobritev nekoga drugega kot avtorja, dejanje vedno čaka na drugega skrbnika.
3. Agent ga prejme prek svojega nadzornega kanala, preveri, ali je dovoljeno, ga izvede in nato vrne izhodno kodo in izpis.
4. Spremljanje poteka sproti: v čakanju, poslano, v teku, uspelo ali neuspelo. Agent takoj pošlje stanje enote.

Neodobreno dejanje poteče po eni uri; odobreno dejanje, ki ga agent ni prevzel, poteče po 10 minutah. Vse gre v [dnevnik revizije](/sl/docs/accounts-and-roles/#audit-log).

## Odobritev in podpis

- **Oseba, ne ključ.** Odobritev ali zavrnitev dejanja zahteva sejo, odprto v vmesniku: ključ aplikacije, tudi če ga je ustvaril skrbnik, je zavrnjen.
- **Štiri oči.** **Nastavitve › Dejanja › Zahtevaj odobritev nekoga drugega kot avtorja**: privzeto izklopljeno (samostojni skrbnik popravi z enim klikom); ko je vklopljeno, avtor dejanja tega ne more odobriti.
- **Podpis.** Vsako odobreno dejanje je podpisano s ključem za odobritev vaše organizacije. Agent preveri podpis s ključem, ki ga ima pripetega, nato izvede samo podpisano: nepodpisano dejanje, napačen podpis ali dejanje, namenjeno drugemu agentu, je zavrnjeno z navedbo razloga.

Ključ pripnite v nastavitvi vsakega agenta (priporočeno): `signing_key: "<public key in base64>"` v bloku `actions`. Prikazan je, pripravljen za kopiranje, v **Nastavitve › Dejanja**.

Brez `signing_key` agent pripne prvi ključ, ki ga strežnik objavi, in ga hrani v svoji mapi stanja (`actions_signing_key.json`). Agent s pripetim ključem zavrne vsako dejanje, ki ga ta ključ ne podpiše. Pri lastnem gostovanju podpisovanje zahteva `HYPHA_SECRET`: brez njega dejanja odhajajo nepodpisana, kot prej.

## Kaj agent sprejme

Dejanja so **privzeto izklopljena**. Na vsakem gostitelju odločite vi:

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

- Nobenega poljubnega ukaza: samo poimenovana dejanja (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Dejanje zunaj seznama, prepovedano storitev ali poteklo dejanje agent zavrne z navedbo razloga.
- Agentove lastne storitve se nikoli ne dotakne.
- Skript je določen z imenom; njegova pot izvira iz nastavitve agenta, nikoli iz strežnika. Izvede se brez argumentov, njegov izpis je omejen na 64 KiB.
- Skript se izvede le, če ga nihče razen skrbnika ne more zamenjati: v Linuxu je v lasti uporabnika root, v skupini ali za vse pa ni zapisljiva niti datoteka niti katera koli mapa do `/`; v Windowsu sta datoteka in njene mape zapisljivi samo za SYSTEM, Administrators ali TrustedInstaller.
- V Windowsu `deny_services` privzeto prepoveduje tudi `TermService`, `WinDefend`, `MpsSvc`, `EventLog`, `Sense` in `WinRM`, pravila pa veljajo za pravo ime storitve, tudi kadar je zahtevana po prikazanem imenu.
- V vsebniku dejanja na storitvah gostitelja niso na voljo.

Dejanje je mogoče predlagati tudi ročno, prek obrazca za predlog (dejanje, enota ali skript, razlog) ali prek [API](/sl/docs/api/). Zgodovina in dejanja v čakanju so v **Nastavitve › Dejanja**.
