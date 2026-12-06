---
id: agent-linux
path: /it/docs/agent-linux/
title: Installare l’agente su Linux
nav: Linux
section: Installare l’agente
order: 10
updated: 2026-11-19
description: Installa hypha-agent su Linux con un solo comando o dai pacchetti .deb e .rpm; verificalo, aggiornalo e disinstallalo.
lead: Un unico binario senza dipendenze, per amd64 e arm64. Gira come servizio systemd e usa meno dell’uno per cento di un core.
---
## Requisiti

- Una distribuzione con systemd, su amd64 o arm64 (Debian, Ubuntu, Red Hat, Rocky, Alma, Fedora, Raspberry Pi OS a 64 bit…).
- Accesso HTTPS in uscita verso `hypha.s33d.fr`, direttamente o tramite proxy. L’agente non apre alcuna porta sull’host.
- Una chiave di acquisizione: **Impostazioni › Chiavi API**, oppure il pulsante **Crea una chiave e inseriscila** nella pagina **Installa l’agente**.

## Installare con un solo comando

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_your_key bash
```

Lo script scarica il binario per la tua architettura, verifica la somma SHA-256, scrive `/etc/hypha/hypha.yaml` (modo 600), installa l’unit `hypha-agent.service` e la avvia. Non pone alcuna domanda e può essere rieseguito: con la stessa versione il servizio non viene riavviato.

Variabili accettate:

| Variabile | Scopo |
|---|---|
| `HYPHA_API_KEY` | chiave di acquisizione, obbligatoria alla prima installazione |
| `HYPHA_URL` | server di destinazione, `https://hypha.s33d.fr` per impostazione predefinita; il tuo indirizzo in self-hosting |
| `HYPHA_TAGS` | tag aggiunti a tutto ciò che l’agente invia: `env:prod,role:web` oppure `{"env":"prod"}` |
| `HYPHA_HOSTNAME` | nome dell’host in HYPHA (per impostazione predefinita il nome di sistema) |
| `HYPHA_LANG` | lingua del log locale e della riga di comando dell'agente (`en`, `de`, `ja`…), impostata alla creazione del file; il comando mostrato in **Impostazioni › Installa l'agente** riporta quella dell'interfaccia; `fr` per impostazione predefinita |
| `HYPHA_FORCE_CONF` | `1` riscrive `api_key` e `url` in una configurazione esistente |
| `HYPHA_TLS_PIN` | server self-hosted con certificato autofirmato o di un’autorità interna: impronta `sha256//…` della sua chiave pubblica, mostrata in **Impostazioni › Installa l’agente**; i download la verificano e la configurazione la conserva (`tls_pin`) |

`HYPHA_TAGS` e `HYPHA_HOSTNAME` si applicano solo alla creazione del file: una configurazione esistente non viene mai riscritta, tranne `api_key` e `url` con `HYPHA_FORCE_CONF=1`.

## Installare da un pacchetto

I pacchetti `.deb` e `.rpm` sono pubblicati accanto al binario, in [hypha.s33d.fr/install/](https://hypha.s33d.fr/install/SHA256SUMS):

```bash
# Debian, Ubuntu (replace 0.4.21 with the version in version.txt)
curl -fsSLO https://hypha.s33d.fr/install/hypha-agent_0.4.21_amd64.deb
sudo apt install ./hypha-agent_0.4.21_amd64.deb

# Red Hat, Rocky, Alma, Fedora
sudo dnf install https://hypha.s33d.fr/install/hypha-agent-0.4.21-1.x86_64.rpm
```

Il pacchetto installa la configurazione di esempio. Imposta `api_key` in `/etc/hypha/hypha.yaml`, poi:

```bash
sudo systemctl start hypha-agent
```

Un agente installato da pacchetto viene aggiornato dal gestore di pacchetti; lo script di installazione rifiuta quindi di sostituirlo.

## Verificare

```bash
sudo hypha-agent status          # collector state and last send
sudo hypha-agent check-config    # merged configuration, secrets masked, errors with their file
systemctl status hypha-agent
journalctl -u hypha-agent -n 50
```

L’host compare in **Infrastruttura** entro un minuto. **Impostazioni › Agenti** mostra la sua versione, lo stato di ogni collector e l’ultimo errore.

## Cosa raccoglie l’agente per impostazione predefinita

- Metriche di sistema ogni 15 secondi: CPU, memoria, swap, dischi, I/O, rete, carico, processi.
- Il journal di systemd (`journalctl`), ripreso dopo l’ultimo invio riuscito.
- Un’istantanea dei processi e delle connessioni di rete ogni minuto.
- I container Docker se `/var/run/docker.sock` esiste.
- Inventario hardware e software all’avvio, poi ogni 6 ore.
- Unit systemd in errore e timer in ritardo, aggiornamenti in sospeso, orologio, certificati, sensori e dischi SMART quando gli strumenti sono presenti.
- Software rilevato: PostgreSQL, MySQL, Redis, nginx, HAProxy, Postfix e le altre [integrazioni](/it/docs/integrations/).

Tutto si imposta in `/etc/hypha/hypha.yaml` e `/etc/hypha/conf.d/*.yaml`: vedi il [riferimento della configurazione](/it/docs/configuration/).

## Privilegi e impatto

- L’agente gira come `root` per leggere tutti i log e il `/proc` di ogni processo.
- L’unit systemd lo protegge: `/usr`, `/boot` e `/etc` in sola lettura per lui, `/home` in sola lettura, `/tmp` privato, nessuna escalation di privilegi; scrive solo sotto `/var/lib/hypha`.
- Bassa priorità (`Nice=10`, classe I/O idle) e limiti in caso di comportamento anomalo: 25% di un core, 256 MB di memoria.
- Se il server è irraggiungibile, gli invii restano in attesa in un buffer su disco (256 MB per impostazione predefinita), poi ripartono.

## Aggiornare

- Script: riesegui il comando di installazione; solo una nuova versione riavvia il servizio.
- Automatico: con `auto_update: true`, l’agente segue la versione di destinazione impostata in **Impostazioni › Agenti** e verifica la firma di ogni binario. Vedi [Flotta e aggiornamenti](/it/docs/fleet/).
- Pacchetto: `apt upgrade` o `dnf upgrade` dopo aver scaricato il nuovo pacchetto.

## Disinstallare

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

La configurazione (`/etc/hypha`) e lo stato (`/var/lib/hypha`) vengono conservati. Per cancellare tutto: `sudo rm -rf /etc/hypha /var/lib/hypha`. Un agente installato da pacchetto si rimuove con `apt remove hypha-agent` o `dnf remove hypha-agent`.
