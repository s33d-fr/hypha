---
id: agent-linux
path: /pl/docs/agent-linux/
title: Instalacja agenta w Linuksie
nav: Linux
section: Instalacja agenta
order: 10
updated: 2026-11-19
description: Zainstaluj hypha-agent w Linuksie jednym poleceniem lub z pakietów .deb i .rpm; sprawdź go, zaktualizuj i odinstaluj.
lead: Pojedynczy plik binarny bez zależności, dla amd64 i arm64. Działa jako usługa systemd i zużywa mniej niż jeden procent rdzenia.
---
## Wymagania

- Dystrybucja z systemd, na amd64 lub arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, 64-bitowy Raspberry Pi OS…).
- Wychodzący dostęp HTTPS do `hypha.s33d.fr`, bezpośrednio lub przez proxy. Agent nie otwiera żadnego portu na hoście.
- Klucz przyjmowania danych: **Ustawienia › Klucze API** lub przycisk **Utwórz klucz i wstaw** na stronie **Instalacja agenta**.

## Instalacja jednym poleceniem

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Skrypt pobiera plik binarny dla Twojej architektury, sprawdza jego sumę SHA-256, zapisuje `/etc/hypha/hypha.yaml` (tryb 600), instaluje jednostkę `hypha-agent.service` i ją uruchamia. Nie zadaje żadnych pytań i można go uruchomić ponownie: ta sama wersja nie restartuje usługi.

Akceptowane zmienne:

| Zmienna | Przeznaczenie |
|---|---|
| `HYPHA_API_KEY` | klucz przyjmowania danych, wymagany przy pierwszej instalacji |
| `HYPHA_URL` | serwer docelowy, domyślnie `https://hypha.s33d.fr`; przy własnym hostingu Twój własny adres |
| `HYPHA_TAGS` | tagi dodawane do wszystkiego, co wysyła agent: `env:prod,role:web` lub `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | nazwa hosta w HYPHA (domyślnie nazwa systemowa) |
| `HYPHA_LANG` | Język loga lokalnego i wiersza poleceń agenta (`en`, `de`, `ja`…), ustawiany przy tworzeniu pliku; polecenie wyświetlane w **Ustawienia › Zainstaluj agenta** używa języka interfejsu; domyślnie `fr` |
| `HYPHA_FORCE_CONF` | `1` nadpisuje `api_key` i `url` w istniejącej konfiguracji |
| `HYPHA_TLS_PIN` | serwer na własnym hostingu z certyfikatem samopodpisanym lub z wewnętrznego urzędu: odcisk `sha256//…` jego klucza publicznego, widoczny w **Ustawienia › Instalacja agenta**; pobieranie go sprawdza, a konfiguracja go zachowuje (`tls_pin`) |

`HYPHA_TAGS` i `HYPHA_HOSTNAME` działają tylko przy tworzeniu pliku: istniejąca konfiguracja nigdy nie jest nadpisywana, z wyjątkiem `api_key` i `url` przy `HYPHA_FORCE_CONF=1`.

## Instalacja z pakietu

Pakiety `.deb` i `.rpm` są publikowane obok pliku binarnego, pod adresem [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Pakiet instaluje przykładową konfigurację. Ustaw `api_key` w `/etc/hypha/hypha.yaml`, a następnie:

```bash
sudo systemctl start hypha-agent
```

Agent zainstalowany z pakietu jest aktualizowany przez menedżer pakietów; skrypt instalacyjny odmawia wtedy jego zastąpienia.

## Sprawdzenie

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

Host pojawi się w **Infrastrukturze** w ciągu minuty. **Ustawienia › Agenci** pokazuje jego wersję, stan każdego kolektora i ostatni błąd.

## Co agent zbiera domyślnie

- Metryki systemowe co 15 sekund: CPU, pamięć, swap, dyski, I/O, sieć, obciążenie, procesy.
- Dziennik systemd (`journalctl`), wznawiany od ostatniej udanej wysyłki.
- Zrzut procesów i połączeń sieciowych co minutę.
- Kontenery Docker, jeśli istnieje `/var/run/docker.sock`.
- Inwentarz sprzętu i oprogramowania przy starcie, a potem co 6 godzin.
- Jednostki systemd w błędzie i spóźnione timery, oczekujące aktualizacje, zegar, certyfikaty, czujniki i dyski SMART, gdy narzędzia są obecne.
- Wykryte oprogramowanie: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix i pozostałe [integracje](/pl/docs/integrations/).

Wszystko ustawia się w `/etc/hypha/hypha.yaml` i `/etc/hypha/conf.d/*.yaml`: zobacz [opis konfiguracji](/pl/docs/configuration/).

## Uprawnienia i zużycie zasobów

- Agent działa jako `root`, aby czytać wszystkie logi i `/proc` każdego procesu.
- Jednostka systemd go utwardza: `/usr`, `/boot` i `/etc` tylko do odczytu, `/home` tylko do odczytu, prywatny `/tmp`, brak podnoszenia uprawnień; zapisuje wyłącznie w `/var/lib/hypha`.
- Niski priorytet (`Nice=10`, klasa I/O idle) i limity na wypadek niekontrolowanego działania: 25% jednego rdzenia, 256 MB pamięci.
- Jeśli serwer jest nieosiągalny, wysyłki czekają w buforze na dysku (domyślnie 256 MB), a potem są wysyłane ponownie.

## Aktualizacja

- Skrypt: uruchom ponownie polecenie instalacji; tylko nowa wersja restartuje usługę.
- Automatyczna: przy `auto_update: true` agent podąża za wersją docelową ustawioną w **Ustawienia › Agenci** i sprawdza podpis każdego pliku binarnego. Zobacz [Flota i aktualizacje](/pl/docs/fleet/).
- Pakiet: `apt upgrade` lub `dnf upgrade` po pobraniu nowego pakietu.

## Odinstalowanie

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Konfiguracja (`/etc/hypha`) i stan (`/var/lib/hypha`) zostają zachowane. Aby usunąć wszystko: `sudo rm -rf /etc/hypha /var/lib/hypha`. Agenta zainstalowanego z pakietu usuwa się poleceniem `apt remove hypha-agent` lub `dnf remove hypha-agent`.
