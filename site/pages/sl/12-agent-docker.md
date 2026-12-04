---
id: agent-docker
path: /sl/docs/agent-docker/
title: Zagon agenta v vsebniku Docker
nav: Docker
section: Namestitev agenta
order: 12
updated: 2026-11-19
description: Zaženite hypha-agent v vsebniku Docker, ki nadzoruje gostitelja in njegove vsebnike; nosilci, pravice in dnevniške datoteke.
lead: Slika agenta nadzoruje gostitelja, na katerem teče, njegove procese, omrežje in vsebnike.
---
## Zagon

```bash
docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \
  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \
  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v hypha-agent:/var/lib/hypha \
  -e HYPHA_API_KEY=hph_your_key -e HYPHA_URL=https://hypha.s33d.fr \
  registre-vm.s33d.fr/hypha/agent-docker:0.4.21
```

Zavihek **Docker** na strani **Nastavitve › Namestite agenta** prikaže ukaz s trenutno objavljeno različico.

| Možnost | Zakaj |
|---|---|
| `--network host`, `--pid host` | vidijo omrežje in procese gostitelja, ne vsebnika |
| `--cap-add SYS_PTRACE`, `apparmor=unconfined` | povežeta vsako povezavo z njenim procesom |
| `/proc`, `/sys`, `/` samo za branje | sistemske metrike in metrike diskov gostitelja |
| `docker.sock` samo za branje | seznam in metrike vsebnikov |
| nosilec `hypha-agent` | identiteta agenta in medpomnilnik pošiljanja, ohranjena ob ponovnih zagonih |

## Sledenje dnevniškim datotekam

Slika ne bere dnevnika systemd gostitelja: za to namestite agenta na gostitelja ([Linux](/sl/docs/agent-linux/)). Za sledenje datotekam jih priklopite, nato priklopite konfiguracijo, ki jih navaja:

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

`HYPHA_API_KEY` in `HYPHA_URL`, podana z `-e`, imata prednost pred datoteko.

## Kaj se spremeni v vsebniku

- Posodobitve pridejo s sliko (`docker pull` nove različice), nikoli od agenta samega.
- Oddaljeni ukrepi na storitvah gostitelja niso na voljo: slika nima `systemctl`.
- Zasebni sintetični testi, SNMP, popis in integracije delujejo kot na gostitelju; njihove nastavitve so priklopljene v `/etc/hypha/conf.d/`.

## Posrednik OpenTelemetry in StatsD

Z `--network host` aplikacije gostitelja dosežejo posrednik OTLP agenta na `127.0.0.1:4318` in StatsD na `127.0.0.1:8125/udp`. V priklopljeni konfiguraciji omogočite `otlp.enabled: true`. Glejte [Sledi](/sl/docs/traces/).
