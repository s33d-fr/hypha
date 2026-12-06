---
id: agent-macos
path: /pl/docs/agent-macos/
title: Instalacja agenta w macOS
nav: macOS
section: Instalacja agenta
order: 11
updated: 2026-12-04
description: Zainstaluj hypha-agent w macOS jednym poleceniem, jako demona launchd; co zbiera, jak go sprawdzić, zaktualizować i odinstalować.
lead: Ten sam agent, jako demon launchd, dla komputerów Mac z czipem Apple i z procesorem Intel.
---
## Wymagania

- Mac z czipem Apple (arm64) lub Intel (amd64). Nawet pod Rosettą skrypt wybiera plik binarny arm64.
- Konto administratora (`sudo`).
- Wychodzący ruch HTTPS do `hypha.s33d.fr`. Agent nie otwiera żadnego portu sieciowego.
- Klucz przyjmowania danych: **Ustawienia › Klucze API** lub przycisk **Utwórz klucz i wstaw** na stronie **Instalacja agenta**.

## Instalacja jednym poleceniem

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skrypt pobiera plik binarny, sprawdza jego sumę SHA-256, zapisuje `/etc/hypha/hypha.yaml` (tryb 600), instaluje demona `fr.s33d.hypha-agent` w `/Library/LaunchDaemons`, a następnie go uruchamia. `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` i `HYPHA_TLS_PIN` działają tak jak w [Linuksie](/pl/docs/agent-linux/).

| Ścieżka | Zawartość |
|---|---|
| `/usr/local/bin/hypha-agent` | plik binarny |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | konfiguracja |
| `/var/lib/hypha` | stan i bufor wysyłki |
| `/var/log/hypha-agent.log` | dziennik agenta, który agent sam rotuje po osiągnięciu 10 MB |

Pobrany przez `curl` plik binarny nie ma atrybutu kwarantanny: Gatekeeper go nie blokuje.

## Sprawdzenie

```bash
sudo hypha-agent status                           # collector state and last send
sudo hypha-agent check-config                     # merged configuration, secrets masked
sudo launchctl print system/fr.s33d.hypha-agent   # "state = running"
tail -n 50 /var/log/hypha-agent.log
```

## Co agent zbiera w macOS

- Metryki systemu co 15 sekund: CPU, pamięć, swap, woluminy, operacje we/wy, sieć, obciążenie, procesy, otwarte deskryptory. Zajętość dysku jest odczytywana z `/System/Volumes/Data`: woluminy, które macOS montuje na własny użytek (zapieczętowany system, VM, Preboot…), są pomijane.
- Zrzut procesów i połączeń sieciowych co minutę.
- Inwentarz przy starcie, a potem co 6 godzin: model, numer seryjny, oprogramowanie sprzętowe, czip, pamięć, dyski NVMe i SATA (`system_profiler`), wersja macOS, formuły i casks Homebrew, aplikacje z `/Applications`.
- Oczekujące aktualizacje: lista, którą macOS przechowuje po własnym sprawdzeniu. Agent nigdy nie odpytuje Apple.
- Demony launchd: demon innej firmy z `/Library/LaunchDaemons`, który ma stale działać (`KeepAlive`), a w dwóch kolejnych odczytach zostaje zastany zatrzymany, przestawia kontrolę `launchd.job` na krytyczną. `checks.launchd_jobs` dodaje demony, których stan jest raportowany przy każdym odczycie. Demony Apple nie są nadzorowane.
- Porty nasłuchujące w sieci (kontrola `defense.listeners`) i wykryte oprogramowanie, tak jak w Linuksie.

Czego agent nie widzi w macOS: ujednoliconego dziennika (brak zbierania dzienników systemowych, brak liczenia nieudanych uwierzytelnień), oczekiwania na dysk (`iowait`) ani informacji, czy po aktualizacji potrzebne jest ponowne uruchomienie, bo macOS jej nie publikuje. Działania zdalne (ponowne uruchomienie usługi) nie istnieją dla launchd.

## Aktualizacja

- Skrypt: uruchom ponownie polecenie instalacji; tylko nowa wersja restartuje demona.
- Automatyczna: przy `auto_update: true` agent podąża za wersją docelową ustawioną w **Ustawienia › Agenci**, sprawdza podpis pliku binarnego, podmienia go i kończy działanie; launchd uruchamia nowy. Zobacz [Flota i aktualizacje](/pl/docs/fleet/).

## Odinstalowanie

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Demon i plik binarny zostają usunięte; konfiguracja, stan i dziennik pozostają. Aby usunąć wszystko: `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
