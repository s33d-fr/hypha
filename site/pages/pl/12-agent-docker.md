---
id: agent-docker
path: /pl/docs/agent-docker/
title: Uruchomienie agenta w kontenerze Docker
nav: Docker
section: Instalacja agenta
order: 12
updated: 2026-11-19
description: Uruchom hypha-agent w kontenerze Docker, który obserwuje hosta i jego kontenery; woluminy, uprawnienia i pliki logów.
lead: Obraz agenta obserwuje hosta, na którym działa, jego procesy, sieć i kontenery.
---
## Uruchomienie

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Karta **Docker** na stronie **Ustawienia › Instalacja agenta** podaje polecenie z aktualnie opublikowaną wersją.

| Opcja | Po co |
|---|---|
| `--network host`, `--pid host` | widzieć sieć i procesy hosta, a nie kontenera |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | powiązać każde połączenie z jego procesem |
| `/proc`, `/sys`, `/` tylko do odczytu | metryki systemu i dysków hosta |
| `docker.sock` tylko do odczytu | lista i metryki kontenerów |
| wolumin `hypha-agent` | tożsamość agenta i bufor wysyłki, zachowane po restartach |

## Śledzenie plików logów

Obraz nie czyta dziennika systemd hosta: w tym celu zainstaluj agenta na hoście ([Linux](/pl/docs/agent-linux/)). Aby śledzić pliki, zamontuj je, a następnie zamontuj konfigurację, która je deklaruje:

```bash
-v /var/log/nginx:/host/log/nginx:ro \
-v /etc/hypha/hypha.yaml:/etc/hypha/hypha.yaml:ro
```

```yaml
logs:
  enabled: true
  journald: false
  files:
    - {path: /host/log/nginx/*.log, service: nginx, source: nginx}
```

`HYPHA_API_KEY` i `HYPHA_URL` przekazane przez `-e` mają pierwszeństwo przed plikiem.

## Co zmienia się w kontenerze

- Aktualizacje przychodzą z obrazem (`docker pull` nowej wersji), nigdy od samego agenta.
- Zdalne działania na usługach hosta są niedostępne: obraz nie zawiera `systemctl`.
- Prywatne testy syntetyczne, SNMP, inwentarz i integracje działają jak na hoście; ich ustawienia montuje się w `/etc/hypha/conf.d/`.

## Przekaźnik OpenTelemetry i StatsD

Przy `--network host` aplikacje hosta docierają do przekaźnika OTLP agenta pod `127.0.0.1:4318` i do StatsD pod `127.0.0.1:8125/udp`. Włącz `otlp.enabled: true` w zamontowanej konfiguracji. Zobacz [Ślady](/pl/docs/traces/).
