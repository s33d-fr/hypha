---
id: docs
path: /pl/docs/
title: Dokumentacja HYPHA
nav: Przegląd
section: Pierwsze kroki
order: 1
updated: 2026-11-20
description: "Dokumentacja HYPHA, platformy do monitorowania od S33D: zainstaluj agenta, podłącz integracje, śledź metryki, logi i ślady, otrzymuj alerty i naprawiaj awarie."
lead: HYPHA monitoruje serwery, aplikacje, sieci i chmury. Wyjaśnia po polsku przyczynę awarii, a następnie proponuje naprawę, którą zatwierdzasz jednym kliknięciem.
---
## Od czego zacząć

<div class="cards">
<a class="card" href="/pl/docs/getting-started/"><b>Pierwsze kroki</b><span>Załóż konto, zainstaluj pierwszego agenta, odbierz pierwszy alert.</span></a>
<a class="card" href="/pl/docs/videos/"><b>Filmy</b><span>Siedem krótkich pokazów nagranych w prawdziwym interfejsie.</span></a>
<a class="card" href="/pl/docs/agent-linux/"><b>Instalacja agenta</b><span>Linux, Windows, Docker i Kubernetes.</span></a>
<a class="card" href="/pl/docs/integrations/"><b>Integracje</b><span>Bazy danych, poczta, serwery WWW, SNMP, chmury i hiperwizory.</span></a>
<a class="card" href="/pl/docs/monitors/"><b>Monitory</b><span>Progi, anomalie, prognozy i ponad 90 gotowych szablonów.</span></a>
<a class="card" href="/pl/docs/explain-and-repair/"><b>Wyjaśnij i napraw</b><span>Przyczyna awarii, jej dowody, a potem działanie zatwierdzane jednym kliknięciem.</span></a>
<a class="card" href="/pl/docs/api/"><b>API</b><span>Klucze, przyjmowanie danych, OpenTelemetry, automatyzacja.</span></a>
<a class="card" href="/pl/docs/self-hosting/"><b>Własny hosting</b><span>To samo oprogramowanie na Twoim serwerze, dane zostają u Ciebie.</span></a>
</div>

## Co robi HYPHA

- **Infrastruktura**: hosty z Linuksem i Windows, procesy, sieć, kontenery, inwentarz sprzętu i oprogramowania, certyfikaty.
- **Logi**: zbieranie, wyszukiwanie pełnotekstowe, fasety, wzorce, filtry wykluczeń, maskowanie danych wrażliwych.
- **Ślady**: OpenTelemetry, mapa usług, śledzenie błędów, monitorowanie rzeczywistych użytkowników (RUM).
- **Sieć i chmury**: urządzenia SNMP, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM.
- **Alerty**: monitory, widok Problemów, dwanaście typów kanałów, w tym powiadomienia push na telefon, okna serwisowe, eskalacje, incydenty, SLO, strony statusu.
- **Wyjaśnij i napraw**: sztuczna inteligencja S33D opisuje prawdopodobną przyczynę wraz z dowodami; nazwane działanie zatwierdzasz jednym kliknięciem, a agent je wykonuje.

## Dwa sposoby korzystania

| | Usługa hostowana | Własny hosting |
|---|---|---|
| Gdzie są dane | na własnej infrastrukturze S33D, we Francji | na Twoim serwerze |
| Formuły | Découverte (bezpłatna), Pro, Entreprise | Libre (bezpłatna) |
| Start | konto S33D, a następnie agent | `docker compose up -d`, a następnie agent |

Formuły i ceny znajdziesz na stronie [Cennik](/pl/pricing/). Serwer jest wydawany na licencji AGPL v3, agent na licencji Apache 2.0.

## Słownik HYPHA

- **Przestrzeń robocza** (workspace): Twoja organizacja w HYPHA. Członkowie, klucze, monitory i dane należą do przestrzeni roboczej.
- **Agent**: program `hypha-agent`, instalowany na każdej maszynie. Wysyła metryki, logi i kontrole oraz odpytuje urządzenia i API, które mu wskażesz.
- **Host**: monitorowana maszyna. Urządzenie SNMP lub zasób w chmurze również pojawia się jako host.
- **Monitor**: reguła, która ocenia dane i zmienia stan (OK, ostrzeżenie, alert, brak danych).
- **Grupa**: jeden wiersz monitora, na przykład `host:web-02` dla monitora pogrupowanego według hosta.
