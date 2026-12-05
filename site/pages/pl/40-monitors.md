---
id: monitors
path: /pl/docs/monitors/
title: Monitory i szablony
nav: Monitory
section: Alerty i działania
order: 40
updated: 2026-12-04
description: "Typy monitorów HYPHA (metryka, host, kontrola, logi, APM, syntetyczny, anomalia, prognoza, outlier, złożony, zmiana, zdarzenie, proces, błędy, SLO), ich progi, opcje i katalog szablonów."
lead: Monitor co minutę ocenia dane i zmienia stan. Zacznij od szablonu z katalogu, jest ich ponad 90, albo napisz własny z podglądem na żywo.
---
{{video:5-moniteurs}}

## Stany

| Stan | Znaczenie |
|---|---|
| OK | poniżej progów |
| Ostrzeżenie | przekroczony próg `warning` |
| Alert | przekroczony próg `critical` |
| Brak danych | brak danych w oknie (`no_data_s`) |

Monitor pogrupowany (`by {host}`) ma jeden stan na grupę. Każda zmiana stanu jest zapisywana, powiadamia kanały monitora i tworzy zdarzenie.

## Typy

| Typ | Co ocenia |
|---|---|
| `metric` | zapytanie o metrykę w oknie (średnia, maks., min., suma, ostatnia wartość) |
| `host` | host, którego agent nic nie wysłał przez ustalony czas |
| `service_check` | najgorszy niedawny stan kontroli (`systemd.unit`, `windows.service`, `launchd.job`, `tls.cert.expiry`…) |
| `log` | liczbę wierszy wyszukiwania w oknie, pogrupowaną według pola lub atrybutu |
| `apm` | odsetek błędów, opóźnienie p95 lub przepustowość usługi |
| `synthetic` | N kolejnych niepowodzeń testu syntetycznego |
| `anomaly` | udział punktów poza zwykłymi granicami (średnia krocząca, te same przedziały z ostatnich 7 dni lub dekompozycja sezonowa) |
| `forecast` | czas, po którym krzywa przekroczy próg, przez regresję odporną (na przykład zapełnienie dysku w ciągu 48 h) |
| `outlier` | grupę, która odbiega od pozostałych (mediana odchyleń bezwzględnych) |
| `composite` | wyrażenie logiczne na innych monitorach: `12 && (13 \|\| !14)` |
| `change` | zmianę zapytania w porównaniu z tym samym oknem wcześniej |
| `event` | liczbę zdarzeń wyszukiwania (na przykład pułapki SNMP) |
| `process` | liczbę procesów o danej nazwie na każdym hoście |
| `error_tracking` | nowe lub powracające zgłoszenia ze strony Błędy |
| `slo` | pozostały budżet błędów lub tempo wypalania SLO |

Formularz pokazuje podgląd na żywo: grupy, ich stan, wykres, a zależnie od typu granice anomalii lub prognozę.

## Progi i opcje

- `critical` i `warning`, z opcjonalnym progiem powrotu (`critical_recovery`, `warning_recovery`), aby uniknąć migotania wokół wartości.
- **Priorytet** od P1 (krytyczny) do P5 (informacja).
- **Kolejne oceny** przed alertowaniem i przed powrotem do OK.
- **Opóźnienie oceny** dla danych spóźnionych.
- **Zależność od hosta** (domyślnie włączona): gdy host przestaje odpowiadać, pozostałe alerty tego hosta są wstrzymywane i nie powiadamiają. Monitor może też zależeć od innych monitorów.
- **Migotanie** (flapping): po 5 zmianach w 30 minutach jedno powiadomienie „niestabilny”, a potem cisza, aż sytuacja się uspokoi.
- **Ponowne powiadamianie** przez cały czas trwania alertu oraz **eskalacje** do innych kanałów po upływie czasu bez potwierdzenia.
- **Wyciszenie** do daty lub bezterminowo.

## Komunikat

Komunikat powiadomienia przyjmuje zmienne i bloki warunkowe:

```text
{{#is_alert}}{{name}} on {{host}}: {{value}} (threshold {{threshold}}).{{/is_alert}}
{{#is_warning}}{{host}} is close to the threshold: {{value}}.{{/is_warning}}
{{#is_recovery}}{{host}}: back to normal after {{duration}}.{{/is_recovery}}
```

Zmienne: `{{name}}`, `{{group}}`, `{{host}}`, `{{value}}`, `{{last_value}}`, `{{state}}`, `{{priority}}`, `{{threshold}}`, `{{duration}}`, `{{url}}`, `{{tags.<key>}}` oraz `{{eta}}` dla prognozy. Bloki: `is_alert`, `is_warning`, `is_recovery`, `is_nodata`. Wzmianka `@canal-<id>` dodaje kanał dla tego komunikatu.

## Katalog szablonów

**Monitory › Nowy monitor › Z szablonu**: ponad 180 szablonów według rodzin, każdy z własnymi zmiennymi (docelowe tagi, progi, usługa). Nazwy i opisy szablonów oraz tworzone przez nie monitory są na razie po francusku; każdy monitor można przemianować.

| Rodzina | Przykłady |
|---|---|
| System | CPU lub pamięć nasycone, oczekiwanie I/O dysku, dysk prawie pełny, zapełnienie dysku w ciągu 48 h, inody, swap, nietypowe obciążenie, host nie raportuje, wymagany restart |
| Usługi | jednostka systemd w błędzie, usługa Windows zatrzymana, demon launchd zatrzymany, program Supervisor w błędzie |
| Bezpieczeństwo | certyfikat bliski wygaśnięcia, oczekujące aktualizacje bezpieczeństwa, atak brute-force na SSH, SSH nieosiągalny, demon Wazuh zatrzymany, agenci Wazuh rozłączeni, Suricata milczy, pakiety odrzucone przez Suricatę, alerty Suricata o ważności 1 |
| Aplikacje | błędy HTTP 5xx, opóźnienie p95, nowy błąd aplikacji |
| Bazy danych, Kolejki wiadomości, Wyszukiwanie | PostgreSQL, MySQL, Redis, Memcached, MongoDB, RabbitMQ, OpenSearch, PgBouncer, ProxySQL, ClickHouse, CouchDB, Couchbase |
| WWW | PHP-FPM (kolejka nasłuchu, osiągnięty limit procesów), Varnish (backend chory, odrzucone sesje), Squid, Lighttpd, Gunicorn |
| Magazyn | ZooKeeper, kondycja klastra Ceph, pula Ceph prawie pełna, Btrfs w stanie degradacji lub bez nieprzydzielonego miejsca, zawieszone montowanie NFS, serwer NFS zatrzymany, retransmisje NFS |
| Katalog i tożsamość, DNS | OpenLDAP, Keycloak, PowerDNS i jego Recursor (wersja podatna, SERVFAIL) |
| Repozytoria i rejestry, Logi | Nexus (tylko do odczytu, kondycja), Harbor (komponent niedostępny, dysk), Fluentd (bufor pełny, wyjście zablokowane) |
| Sieć | interfejs nieaktywny, urządzenie nieosiągalne |
| Poczta | kolejka Postfix |
| Syntetyczne | test syntetyczny w błędzie |
| Kubernetes, Chmura, Wirtualizacja | klastry, węzły, AWS, Azure, Google Cloud, OVHcloud, Scaleway, vSphere, Proxmox, Hyper-V, KVM |
| Zbieranie ogólne | cel OpenMetrics nieosiągalny, osiągnięty limit serii, wtyczka alarmująca, odbiór syslog w błędzie, milczące urządzenie syslog, odrzucone wiersze syslog, poważne błędy odebrane przez syslog |
| AI i GPU | Ollama, vLLM, LiteLLM, TGI, llama.cpp: nieosiągalne, kolejka, opóźnienie; GPU NVIDIA zbyt gorące, nasycone, pamięć pełna, uszkodzone |

Nowa przestrzeń robocza otrzymuje sześć monitorów z katalogu, powiązanych z kanałem e-mail na adres konta: host nie raportuje, dysk prawie pełny, pamięć nasycona, jednostka systemd w błędzie, usługa Windows zatrzymana, certyfikat bliski wygaśnięcia.
