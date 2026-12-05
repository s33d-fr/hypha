---
id: getting-started
path: /pl/docs/getting-started/
title: Pierwsze kroki z HYPHA
nav: Pierwsze kroki
section: Pierwsze kroki
order: 2
updated: 2026-11-19
description: Załóż konto HYPHA, zainstaluj pierwszego agenta i odbierz pierwszy alert w dziesięć minut.
lead: Jedno konto, jeden agent, a pierwsze dane pojawią się w ciągu minuty. Zarezerwuj dziesięć minut.
---
## 1. Załóż konto

1. Otwórz [hypha.s33d.fr](https://hypha.s33d.fr) i wybierz **Zaloguj się**.
2. Zaloguj się kontem S33D lub załóż je: adres e-mail albo konto Google, Microsoft, Apple, Facebook lub GitHub.
3. Przy pierwszym logowaniu HYPHA tworzy Twoją **przestrzeń roboczą** w formule Découverte, bezpłatnej i bez karty kredytowej.

Nowa przestrzeń robocza zawiera:

- kanał powiadomień e-mail na adres Twojego konta;
- sześć monitorów powiązanych z tym kanałem: host nie raportuje, dysk prawie pełny, pamięć nasycona, jednostka systemd w błędzie, usługa Windows zatrzymana, certyfikat bliski wygaśnięcia (ich nazwy są na razie po francusku; zmień je dowolnie).

Ostrzeżenie o typowej awarii otrzymasz bez żadnej konfiguracji.

> Dane muszą pozostać w Twojej siedzibie? Zainstaluj to samo oprogramowanie na swoim serwerze: zobacz [Własny hosting](/pl/docs/self-hosting/).

## 2. Zainstaluj agenta

Otwórz **Ustawienia › Instalacja agenta**. Strona podaje polecenie dla Twojego systemu i może utworzyć za Ciebie klucz przyjmowania danych (przycisk **Utwórz klucz i wstaw**).

W Linuksie:

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

W Windows, w PowerShellu uruchomionym jako administrator:

```powershell
$env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Szczegóły dla każdego systemu: [Linux](/pl/docs/agent-linux/), [Windows](/pl/docs/agent-windows/), [macOS](/pl/docs/agent-macos/), [Docker](/pl/docs/agent-docker/), [Kubernetes](/pl/docs/kubernetes/).

## 3. Zobacz swoje dane

W ciągu minuty host pojawi się w **Infrastrukturze**. Przegląd pokazuje jego metryki; strona hosta pokazuje procesy, logi, kontrole i inwentarz.

Dopóki żaden agent nie jest podłączony, przegląd wyświetla trzy kroki, które Cię poprowadzą.

## 4. Odbierz alert

Sześć domyślnych monitorów już pilnuje hosta. Aby pójść dalej:

- **Monitory › Nowy monitor › Z szablonu** oferuje ponad 90 szablonów: CPU, pamięć, zapełnienie dysku w ciągu 48 h, certyfikaty, bazy danych, chmury, Kubernetes;
- **Ustawienia › Kanały powiadomień** dodaje Slack, Teams, Telegram, Discord, PagerDuty, webhook i inne kanały;
- przycisk **Wyślij test** każdego kanału sprawdza, czy wiadomość dociera do celu.

## 5. Zaproś zespół

**Ustawienia › Członkowie** zaprasza osobę na adres e-mail wraz z rolą: tylko odczyt, członek, administrator lub właściciel. Zaproszenie staje się aktywne przy pierwszym logowaniu tej osoby. Zobacz [Konta i role](/pl/docs/accounts-and-roles/).

## Dalsze kroki

- Podłącz oprogramowanie hosta: [Integracje](/pl/docs/integrations/) i [Bazy danych](/pl/docs/databases/).
- Monitoruj urządzenia sieciowe: [SNMP](/pl/docs/snmp/).
- Odczytaj konto AWS, Azure, Google Cloud, OVHcloud lub Scaleway: [Chmury](/pl/docs/cloud/).
- Zrozum awarię i napraw ją: [Wyjaśnij i napraw](/pl/docs/explain-and-repair/).
