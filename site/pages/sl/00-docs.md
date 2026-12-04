---
id: docs
path: /sl/docs/
title: Dokumentacija HYPHA
nav: Pregled
section: Začetek
order: 1
updated: 2026-11-20
description: "Dokumentacija za HYPHA, platformo za nadzor podjetja S33D: namestitev agenta, povezovanje integracij, spremljanje metrik, dnevnikov in sledi, alarmi in popravila."
lead: HYPHA nadzoruje strežnike, aplikacije, omrežja in oblake. V vašem jeziku vam pove vzrok izpada, nato predlaga popravilo, ki ga potrdite z enim klikom.
---
## Kje začeti

<div class="cards">
<a class="card" href="/sl/docs/getting-started/"><b>Začetek</b><span>Ustvarite račun, namestite prvega agenta, prejmite prvi alarm.</span></a>
<a class="card" href="/sl/docs/videos/"><b>Videoposnetki</b><span>Sedem kratkih predstavitev, posnetih v pravem vmesniku.</span></a>
<a class="card" href="/sl/docs/agent-linux/"><b>Namestitev agenta</b><span>Linux, Windows, Docker in Kubernetes.</span></a>
<a class="card" href="/sl/docs/integrations/"><b>Integracije</b><span>Zbirke podatkov, pošta, spletni strežniki, SNMP, oblaki in hipervizorji.</span></a>
<a class="card" href="/sl/docs/monitors/"><b>Monitorji</b><span>Pragovi, anomalije, napovedi in več kot 90 pripravljenih predlog.</span></a>
<a class="card" href="/sl/docs/explain-and-repair/"><b>Razlaga in popravilo</b><span>Vzrok izpada, dokazi zanj, nato ukrep, potrjen z enim klikom.</span></a>
<a class="card" href="/sl/docs/api/"><b>API</b><span>Ključi, sprejem podatkov, OpenTelemetry, avtomatizacija.</span></a>
<a class="card" href="/sl/docs/self-hosting/"><b>Lastno gostovanje</b><span>Ista programska oprema na vašem strežniku, vaši podatki ostanejo pri vas.</span></a>
</div>

## Kaj počne HYPHA

- **Infrastruktura**: gostitelji Linux in Windows, procesi, omrežje, vsebniki, popis strojne in programske opreme, potrdila.
- **Dnevniki**: zbiranje, polnobesedno iskanje, fasete, vzorci, izključitveni filtri, prikrivanje občutljivih podatkov.
- **Sledi**: OpenTelemetry, zemljevid storitev, sledenje napakam, spremljanje resničnih uporabnikov (RUM).
- **Omrežje in oblaki**: naprave SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarmi**: monitorji, pogled Problemi, dvanajst vrst kanalov, vključno z obvestili push na telefon, časi nedelovanja, stopnjevanja, incidenti, SLO, strani stanja.
- **Razlaga in popravilo**: umetna inteligenca podjetja S33D opiše verjetni vzrok skupaj z dokazi; poimenovan ukrep potrdite z enim klikom, agent pa ga izvede.

## Dva načina uporabe

| | Gostovana storitev | Lastno gostovanje |
|---|---|---|
| Kje so podatki | v lastni infrastrukturi podjetja S33D, v Franciji | na vašem strežniku |
| Paketi | Découverte (brezplačen), Pro, Entreprise | Libre (brezplačen) |
| Začetek | račun S33D, nato agent | `docker compose up -d`, nato agent |

Paketi in cene so na strani [Cenik](/sl/pricing/). Strežnik je objavljen z licenco AGPL v3, agent z licenco Apache 2.0.

## Besednjak HYPHA

- **Prostor**: vaša organizacija v HYPHA. Člani, ključi, monitorji in podatki pripadajo prostoru.
- **Agent**: program `hypha-agent`, nameščen na vsakem stroju. Pošilja metrike, dnevnike in preverjanja ter poizveduje naprave in API-je, ki mu jih določite.
- **Gostitelj**: nadzorovan stroj. Naprava SNMP ali oblačni vir se prav tako prikaže kot gostitelj.
- **Monitor**: pravilo, ki ovrednoti podatke in spremeni stanje (OK, opozorilo, alarm, ni podatkov).
- **Skupina**: ena vrstica monitorja, na primer `host:web-02` pri monitorju, združenem po gostitelju.
