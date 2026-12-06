---
id: agent-windows
path: /pl/docs/agent-windows/
title: Instalacja agenta w Windows
nav: Windows
section: Instalacja agenta
order: 11
updated: 2026-11-19
description: Zainstaluj hypha-agent w Windows i Windows Server jednym poleceniem PowerShell; usługa, dzienniki zdarzeń, aktualizacja i odinstalowanie.
lead: "Usługa Windows „Hypha Agent”, która odczytuje liczniki wydajności, dzienniki zdarzeń i usługi."
---
## Wymagania

- Windows Server 2016 lub nowszy albo Windows 10 i 11, 64-bitowy (amd64).
- PowerShell uruchomiony **jako administrator**.
- Wychodzący dostęp HTTPS do `hypha.s33d.fr`. Agent nie otwiera żadnego portu.
- Klucz przyjmowania danych (**Ustawienia › Klucze API**).

## Instalacja jednym poleceniem

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Początek wiersza włącza TLS 1.2, którego PowerShell 5.1 domyślnie nie ma w Windows Server 2016 i 2019. Strona **Ustawienia › Instalacja agenta** podaje to polecenie gotowe do wklejenia.

Skrypt pobiera `hypha-agent.exe` do `C:\Program Files\Hypha`, sprawdza jego sumę SHA-256, zapisuje `C:\ProgramData\Hypha\hypha.yaml`, a następnie instaluje i uruchamia usługę **Hypha Agent** (nazwa krótka `HyphaAgent`), z automatycznym startem, na koncie LocalSystem, uruchamianą ponownie po awarii.

Zmienne `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` i `HYPHA_TLS_PIN` (przez `curl.exe`, Windows Server 2019 i nowszy) działają tak jak w [Linuksie](/pl/docs/agent-linux/#instalacja-jednym-poleceniem).

## Sprawdzenie

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Co agent zbiera domyślnie

- CPU, pamięć (w tym pamięć zatwierdzona), plik stronicowania, dyski, I/O, sieć, procesy.
- Dzienniki zdarzeń **System** i **Application** (lista ustawiana i filtrowana przez `logs.windows_eventlog`, zobacz [Windows](/pl/docs/windows/)).
- Liczniki wydajności i zapytania WMI według Twojego wyboru, kontrolery domeny Active Directory i serwery DNS: zobacz [Windows](/pl/docs/windows/).
- Usługi: zatrzymana usługa automatyczna jest zgłaszana w Windows Server. Usługi aktualizacji, które zatrzymują się same, są wykluczone; dodaj własne w `checks.windows_services_exclude`.
- Oczekujące aktualizacje Windows, zegar (`w32tm`), certyfikaty magazynu komputera.
- IIS, SQL Server, Exchange i Hyper-V, gdy są obecne. Zobacz [Integracje](/pl/docs/integrations/) i [Wirtualizacja](/pl/docs/virtualization/).

W edycji dla komputerów stacjonarnych zatrzymane usługi nie są domyślnie zgłaszane: ustaw `checks.windows_auto_services: always`, aby je śledzić.

## Oprogramowanie antywirusowe

Niektóre programy antywirusowe wstrzymują lub odrzucają pierwsze uruchomienie nieznanego im pliku wykonywalnego. Jeśli instalacja lub aktualizacja kończy się błędem „Odmowa dostępu”, zezwól na `C:\Program Files\Hypha\hypha-agent.exe`. Podczas automatycznej aktualizacji agent czeka do 3 minut, aż nowy plik binarny odpowie; w przeciwnym razie zachowuje stary i ponawia próbę godzinę później, najwyżej trzy razy.

## Aktualizacja

Uruchom ponownie polecenie instalacji albo pozwól flocie aktualizować się samej przy `auto_update: true`: zobacz [Flota i aktualizacje](/pl/docs/fleet/).

## Odinstalowanie

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Usługa i plik binarny zostają usunięte. `C:\ProgramData\Hypha` (konfiguracja i stan) pozostaje na miejscu.
