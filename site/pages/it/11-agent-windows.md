---
id: agent-windows
path: /it/docs/agent-windows/
title: Installare l’agente su Windows
nav: Windows
section: Installare l’agente
order: 11
updated: 2026-11-19
description: Installa hypha-agent su Windows e Windows Server con un solo comando PowerShell; servizio, registri eventi, aggiornamento e disinstallazione.
lead: Un servizio Windows, «Hypha Agent», che legge contatori delle prestazioni, registri eventi e servizi.
---
## Requisiti

- Windows Server 2016 o successivo, oppure Windows 10 e 11, a 64 bit (amd64).
- PowerShell eseguito **come amministratore**.
- Accesso HTTPS in uscita verso `hypha.s33d.fr`. L’agente non apre alcuna porta.
- Una chiave di acquisizione (**Impostazioni › Chiavi API**).

## Installare con un solo comando

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='hph_your_key'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

L’inizio della riga abilita TLS 1.2, che PowerShell 5.1 non ha per impostazione predefinita su Windows Server 2016 e 2019. La pagina **Impostazioni › Installa l’agente** fornisce questo comando pronto da incollare.

Lo script scarica `hypha-agent.exe` in `C:\Program Files\Hypha`, verifica la somma SHA-256, scrive `C:\ProgramData\Hypha\hypha.yaml`, poi installa e avvia il servizio **Hypha Agent** (nome breve `HyphaAgent`), avvio automatico, account LocalSystem, riavviato in caso di errore.

Le variabili `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` e `HYPHA_TLS_PIN` (tramite `curl.exe`, Windows Server 2019 e successivi) funzionano come su [Linux](/it/docs/agent-linux/#installare-con-un-solo-comando).

## Verificare

```powershell
& "C:\Program Files\Hypha\hypha-agent.exe" status
& "C:\Program Files\Hypha\hypha-agent.exe" check-config
Get-Service HyphaAgent
```

## Cosa raccoglie l’agente per impostazione predefinita

- CPU, memoria (compresa la memoria commit), file di paging, dischi, I/O, rete, processi.
- I registri eventi **System** e **Application** (elenco definito e filtrato da `logs.windows_eventlog`, vedi [Windows](/it/docs/windows/)).
- Contatori delle prestazioni e query WMI a tua scelta, controller di dominio Active Directory e server DNS: vedi [Windows](/it/docs/windows/).
- Servizi: su Windows Server viene segnalato un servizio automatico arrestato. I servizi di aggiornamento noti per fermarsi da soli sono esclusi; aggiungi i tuoi in `checks.windows_services_exclude`.
- Aggiornamenti Windows in sospeso, orologio (`w32tm`), certificati dell’archivio del computer.
- IIS, SQL Server, Exchange e Hyper-V quando presenti. Vedi [Integrazioni](/it/docs/integrations/) e [Virtualizzazione](/it/docs/virtualization/).

Su un’edizione desktop i servizi arrestati non vengono segnalati per impostazione predefinita: imposta `checks.windows_auto_services: always` per seguirli.

## Software antivirus

Alcuni antivirus bloccano o rifiutano il primo avvio di un eseguibile che non conoscono. Se un’installazione o un aggiornamento fallisce con «Accesso negato», autorizza `C:\Program Files\Hypha\hypha-agent.exe`. Durante un aggiornamento automatico l’agente attende fino a 3 minuti che il nuovo binario risponda; altrimenti conserva il vecchio e riprova un’ora dopo, al massimo tre volte.

## Aggiornare

Riesegui il comando di installazione, oppure lascia che la flotta si aggiorni da sola con `auto_update: true`: vedi [Flotta e aggiornamenti](/it/docs/fleet/).

## Disinstallare

```powershell
$env:HYPHA_UNINSTALL='1'; iwr -useb https://hypha.s33d.fr/install/install.ps1 | iex
```

Il servizio e il binario vengono rimossi. `C:\ProgramData\Hypha` (configurazione e stato) resta al suo posto.
