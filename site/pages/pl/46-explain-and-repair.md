---
id: explain
path: /pl/docs/explain-and-repair/
title: Wyjaśnienie awarii i naprawa jednym kliknięciem
nav: Wyjaśnij i napraw
section: Alerty i działania
order: 46
updated: 2026-11-19
description: Jak HYPHA wyjaśnia awarię wraz z dowodami, w Twoim języku, modelem AI S33D, a następnie proponuje nazwane działanie, które zatwierdzasz jednym kliknięciem, a agent je wykonuje.
lead: HYPHA mówi Ci, co się dzieje, jaka jest prawdopodobna przyczyna i jej dowody oraz jak to naprawić. Gdy naprawa jest znanym działaniem, proponuje je: człowiek zatwierdza, agent wykonuje.
---
{{video:4-alerte-expliquee}}

## Wyjaśnij

Przycisk **Wyjaśnij** znajduje się przy alercie (widok Problemów, przegląd, monitory), na stronie hosta, w szczegółach wiersza logu, przy śladzie i przy błędzie aplikacji.

HYPHA zbiera wtedy, w obrębie przestrzeni roboczej i dla danego obiektu:

- host: system, rdzenie, pamięć, tagi, ostatni kontakt;
- monitor: zapytanie, progi, stan, wartość i jego dziesięć ostatnich zmian;
- kontrole hosta w stanie innym niż OK;
- jego logi z ostatnich 30 minut, błędy na początku, powtarzające się komunikaty zgrupowane;
- jego zdarzenia z ostatnich 24 godzin;
- jego metryki z ostatnich 30 minut, w podsumowaniu (CPU, pamięć, obciążenie, dyski, swap, sieć);
- jego najbardziej wymagające procesy;
- dla śladu: spany błędów i ścieżkę krytyczną.

Model odpowiada w czterech częściach: **Co się dzieje**, **Prawdopodobna przyczyna** (wraz z dowodami: wiersz logu, zmierzona wartość), **Naprawa** (polecenia dla systemu hosta), **Zapobieganie**. Nie wolno mu niczego zmyślać; jeśli dowody nie wystarczają, mówi to i wskazuje, co sprawdzić. Panel pokazuje także użyty model, czas trwania i odczytany kontekst.

### Gdzie działa model

- **Usługa hostowana**: na serwerach GPU S33D, we Francji. Dane wysyłane do modelu nie trafiają do żadnej strony trzeciej.
- **Własny hosting**: na Twoim własnym serwerze modeli w stylu Ollama (`HYPHA_LLM_URL`). Bez serwera modeli przycisk się nie pojawia.

Limit: 60 wyjaśnień na godzinę na przestrzeń roboczą; liczba miesięczna zależy od formuły (zobacz [cennik](/pl/pricing/)).

## Naprawa jednym kliknięciem

HYPHA ponownie czyta część **Naprawa**. Jeśli znajdzie znane sobie działanie (`systemctl restart|start|stop <unit>`, `Restart-Service <service>`, `service <name> restart`), proponuje je jako przycisk, na przykład „Zrestartuj shop-worker.service na web-01”, pod dwoma warunkami: agent hosta akceptuje to działanie, a jednostka lub usługa istnieje na hoście.

1. Kliknięcie otwiera potwierdzenie: działanie, host, powód.
2. Jeśli jesteś administratorem, działanie jest tworzone i zatwierdzane w jednym kroku. W przeciwnym razie czeka na zatwierdzenie przez administratora w **Ustawienia › Działania**.
3. Agent otrzymuje je przez swój kanał sterowania, sprawdza, czy jest dozwolone, wykonuje je, a następnie zwraca kod wyjścia i wynik.
4. Śledzenie odbywa się na żywo: oczekuje, wysłane, w toku, powiodło się lub nie powiodło. Agent od razu wysyła stan jednostki.

Niezatwierdzone działanie wygasa po godzinie; zatwierdzone działanie, którego agent nie odebrał, wygasa po 10 minutach. Wszystko trafia do [dziennika audytu](/pl/docs/accounts-and-roles/#dziennik-audytu).

## Co akceptuje agent

Działania są **domyślnie wyłączone**. Na każdym hoście sam decydujesz:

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

- Żadnego dowolnego polecenia: wyłącznie działania nazwane (`restart_service`, `start_service`, `stop_service`, `run_script`, `update_agent`).
- Działanie spoza listy, zabroniona usługa lub działanie, które wygasło, są odrzucane przez agenta, wraz z powodem.
- Usługa samego agenta nigdy nie jest ruszana.
- Skrypt jest wskazywany swoją nazwą; jego ścieżka pochodzi z konfiguracji agenta, nigdy z serwera. Uruchamia się bez argumentów, a jego wyjście jest ograniczone do 64 KiB.
- W kontenerze działania na usługach hosta są niedostępne.

Działanie można też zaproponować ręcznie, przez formularz propozycji (działanie, jednostka lub skrypt, powód) albo przez [API](/pl/docs/api/). Historia i działania oczekujące znajdują się w **Ustawienia › Działania**.
