---
id: docs
path: /hr/docs/
title: HYPHA dokumentacija
nav: Pregled
section: Početak rada
order: 1
updated: 2026-11-20
description: "Dokumentacija za HYPHA, platformu za nadzor tvrtke S33D: instalacija agenta, povezivanje integracija, praćenje metrika, dnevnika i tragova, alarmi i popravci."
lead: HYPHA nadzire poslužitelje, aplikacije, mreže i oblake. Na vašem jeziku govori uzrok ispada, a zatim predlaže popravak koji potvrđujete jednim klikom.
---
## Odakle krenuti

<div class="cards">
<a class="card" href="/hr/docs/getting-started/"><b>Početak rada</b><span>Otvorite račun, instalirajte prvog agenta, primite prvi alarm.</span></a>
<a class="card" href="/hr/docs/videos/"><b>Videozapisi</b><span>Sedam kratkih demonstracija snimljenih u stvarnom sučelju.</span></a>
<a class="card" href="/hr/docs/agent-linux/"><b>Instalacija agenta</b><span>Linux, Windows, Docker i Kubernetes.</span></a>
<a class="card" href="/hr/docs/integrations/"><b>Integracije</b><span>Baze podataka, pošta, web poslužitelji, SNMP, oblaci i hipervizori.</span></a>
<a class="card" href="/hr/docs/monitors/"><b>Monitori</b><span>Pragovi, anomalije, prognoze i više od 90 gotovih predložaka.</span></a>
<a class="card" href="/hr/docs/explain-and-repair/"><b>Objašnjenje i popravak</b><span>Uzrok ispada, dokazi za njega, zatim radnja potvrđena jednim klikom.</span></a>
<a class="card" href="/hr/docs/api/"><b>API</b><span>Ključevi, unos podataka, OpenTelemetry, automatizacija.</span></a>
<a class="card" href="/hr/docs/self-hosting/"><b>Vlastiti hosting</b><span>Isti softver na vašem poslužitelju, vaši podaci ostaju kod vas.</span></a>
</div>

## Što HYPHA radi

- **Infrastruktura**: Linux i Windows hostovi, procesi, mreža, spremnici, popis hardvera i softvera, certifikati.
- **Dnevnici**: prikupljanje, pretraživanje cijelog teksta, fasete, obrasci, filtri isključivanja, maskiranje osjetljivih podataka.
- **Tragovi**: OpenTelemetry, karta servisa, praćenje pogrešaka, praćenje stvarnih korisnika (RUM).
- **Mreža i oblaci**: SNMP uređaji, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alarmi**: monitori, prikaz Problemi, dvanaest vrsta kanala, uključujući push obavijesti na vaš telefon, vremena nedostupnosti, eskalacije, incidenti, SLO, statusne stranice.
- **Objašnjenje i popravak**: umjetna inteligencija tvrtke S33D opisuje vjerojatni uzrok zajedno s dokazima; imenovanu radnju potvrđujete jednim klikom, a agent je izvršava.

## Dva načina korištenja

| | Hostirana usluga | Vlastiti hosting |
|---|---|---|
| Gdje su podaci | na vlastitoj infrastrukturi tvrtke S33D, u Francuskoj | na vašem poslužitelju |
| Paketi | Découverte (besplatan), Pro, Entreprise | Libre (besplatan) |
| Početak | S33D račun, zatim agent | `docker compose up -d`, zatim agent |

Paketi i cijene nalaze se na stranici [Cjenik](/hr/pricing/). Poslužitelj je objavljen pod licencom AGPL v3, agent pod licencom Apache 2.0.

## HYPHA rječnik

- **Prostor**: vaša organizacija u HYPHA. Članovi, ključevi, monitori i podaci pripadaju prostoru.
- **Agent**: program `hypha-agent`, instaliran na svakom računalu. Šalje metrike, dnevnike i provjere te ispituje uređaje i API-je koje mu zadate.
- **Host**: nadzirano računalo. SNMP uređaj ili resurs u oblaku također se prikazuje kao host.
- **Monitor**: pravilo koje vrednuje podatke i mijenja stanje (OK, upozorenje, alarm, nema podataka).
- **Grupa**: jedan redak monitora, na primjer `host:web-02` za monitor grupiran po hostu.
