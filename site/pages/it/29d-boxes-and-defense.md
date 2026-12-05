---
id: boxes-defense
path: /it/docs/boxes-and-defense/
title: "Router dell'operatore e difesa dell'host: Freebox, Livebox, porte aperte, errori di autenticazione, sondaggi web"
nav: Router e difesa
section: Integrazioni
order: 29
updated: 2026-12-04
description: HYPHA legge la Freebox o la Livebox in sola lettura (linea, velocità, dispositivi, tutto ciò che il router apre verso Internet) e sorveglia l'host - porte in ascolto, raffiche di errori di autenticazione, sondaggi web, allarmi di Suricata.
lead: Sapere cosa il tuo router apre verso Internet e su cosa ascoltano i tuoi server, essere avvisato quando cambia, vedere le raffiche di accessi falliti e i sondaggi web. Solo rilevamento, non viene bloccato nulla.
---
## In breve

| Parte | Cosa legge l'agente | Cosa viene inviato a HYPHA |
|---|---|---|
| Router | L'interfaccia locale del router, in HTTPS | Linea, velocità, temperature, numero di dispositivi, elenco di ciò che il router apre |
| Porte in ascolto | I socket dell'host | Porte in ascolto su un indirizzo di rete, con il loro processo |
| Autenticazione | Log già raccolti | Numero di errori, indirizzi oltre la soglia, account di un accesso riuscito subito dopo una raffica |
| Sondaggi web | Log di accesso, letti sul posto | Numero di sondaggi, indirizzi oltre la soglia, tre richieste di esempio |

La difesa è attiva per impostazione predefinita su ogni agente dalla 0.17.0. Un router si dichiara nella configurazione.

## Router dell'operatore

HYPHA legge la **Freebox** (Freebox OS: Delta, Ultra, Pop, Revolution, e la Pro se la sua interfaccia locale è aperta) e la **Livebox** (verificata su una Livebox 7). I router di Bouygues Telecom e di SFR non sono ancora supportati. L'agente gira su una macchina della rete del router: non si installa nel router.

La lettura passa in HTTPS. Il certificato del router non è firmato da nessuna autorità pubblica: al primo contatto l'agente memorizza la chiave dell'autorità che lo firma (o del certificato stesso) e il suo nome, poi rifiuta qualsiasi altro certificato. Un evento «Certificato del router memorizzato» lo segnala.

Ciò che lascia la tua rete: lo stato della linea, la velocità, le temperature, il **numero** di dispositivi connessi e attivi, e l'elenco di ciò che il router apre verso Internet, con porta, indirizzo locale di destinazione e descrizione della regola di ogni apertura. Mai l'indirizzo pubblico del router, né l'elenco dei dispositivi connessi: nomi, indirizzi e indirizzi MAC restano da te. Per riconoscere un dispositivo già visto, l'agente conserva sull'host un hash con sale di ogni indirizzo MAC (file `appareils-<box>.json` nella directory di stato, dimenticato dopo 180 giorni senza rivedere il dispositivo): l'hash di un indirizzo MAC non è anonimo e non lascia mai l'host. Viene inviato solo il numero di dispositivi mai visti (`box.devices.new`).

**Freebox.** Richiedi un token di lettura, poi confermalo sul router (freccia destra del display, o schermo della Freebox):

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

In Freebox OS (Impostazioni › Gestione degli accessi › Applicazioni), lascia disattivato il permesso «Modifica delle impostazioni della Freebox»: la lettura basta.

**Livebox.** L'account `admin` dell'interfaccia, con la password in un file con permessi 600. Dopo una password rifiutata, l'agente aspetta 15 minuti prima di riprovare: la Livebox blocca la sua interfaccia dopo vari errori.

```yaml
integrations:
  boxes:
    - name: freebox
      type: freebox
      url: https://mafreebox.freebox.fr
      app_token_file: /etc/hypha/freebox.token
    - name: livebox
      type: livebox
      url: https://livebox
      password_file: /etc/hypha/livebox.pass
```

Ciò che l'agente conta come aperto verso Internet: ogni inoltro di porta attivo, ogni apertura UPnP, l'UPnP stesso (qualsiasi dispositivo della rete può allora aprire una porta), l'host esposto (DMZ), l'accesso remoto all'interfaccia del router, i servizi del router raggiungibili da Internet (Freebox: accesso remoto, FTP, VPN, BitTorrent), le aperture IPv6 della Livebox e un firewall IPv6 disattivato.

| Metrica o controllo | Significato |
|---|---|
| `box.can_connect` | Router letto (critico: router irraggiungibile, password o token rifiutati, certificato cambiato) |
| `box.wan`, `box.wan.up` | Linea Internet in servizio |
| `box.wan.rate_in`, `box.wan.rate_out` | Velocità in byte al secondo (Freebox) |
| `box.temperature`, `box.fan.speed` | Sensori del router (Freebox) |
| `box.devices.total`, `box.devices.active` | Numero di dispositivi, letto ogni 5 minuti |
| `box.devices.new` | Dispositivi che l'agente non aveva mai visto, contati per un'ora dalla loro prima comparsa; la prima lettura registra l'elenco senza contare nulla, e un dispositivo che il router dimentica e poi reimpara non conta (agente 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Ciò che il router apre, e ciò che è fuori dal riferimento accettato |

## Difesa dell'host

Solo rilevamento: l'agente non blocca nulla e non modifica alcun firewall.

**Porte in ascolto.** Le porte TCP in ascolto e le porte UDP aperte su un indirizzo di rete dell'host, con il loro processo. Il loopback (127.0.0.1, ::1) non conta. Una porta UDP dell'intervallo effimero è un client (risoluzione DNS, NTP): ignorata. Una porta TCP dell'intervallo effimero cambia a ogni avvio (RPC, NFS, servizi Windows): viene seguita tramite il nome del suo processo. «In ascolto sulla rete» non significa «raggiungibile da Internet»: il firewall dell'host o il router possono chiuderla. Anche le porte client DHCP (68) e DHCPv6 (546) vengono ignorate. L'intervallo effimero è quello del sistema: `ip_local_port_range` su Linux, le impostazioni TCP e UDP su Windows, che possono farlo iniziare molto sotto 49152; su un host del genere, una nuova porta di un processo già in ascolto non conta, conta solo un nuovo processo in ascolto. Su Windows, le due porte UDP riservate (da 512 a 1023) che il client NFS apre come System cambiano a ogni avvio: sono seguite come porta variabile di System. Un riferimento fissato dagli agenti da 0.17.0 a 0.17.2 passa a queste regole alla prima lettura dell'agente 0.17.3, senza annunciare nulla.

**Errori di autenticazione.** Letti nei log che l'agente raccoglie già: SSH, SMTP autenticato di Postfix, IMAP e POP di Dovecot e, su Windows, gli accessi del canale Security (4625 falliti, 4624 riusciti). L'agente legge questi due eventi per impostazione predefinita, sull'host: nessuna di queste righe viene inviata. Per trovarle anche in HYPHA, elenca tu stesso il canale (esempio sotto). Gli errori che Exchange registra senza indirizzo di origine (SMTP, IMAP e POP autenticati) contano per la soglia globale. Avviso quando un indirizzo supera la soglia nella finestra, o quando tutti insieme superano la soglia globale (attacco distribuito). Critico quando un accesso riesce da un indirizzo che aveva appena fallito. Su macOS l'agente non conta gli errori di autenticazione: non legge il log unificato.

**Sondaggi web.** L'agente legge sul posto i log di accesso di nginx e Apache (formati common, combined e vhost_combined): nessuna riga viene inviata. Una richiesta conta come sondaggio se punta a un file sensibile (`.env`, `.git`, copie di configurazione) o a un file di sistema (`etc/passwd`), secondo gli elenchi pubblici dell'OWASP Core Rule Set, o se risale l'albero delle cartelle (`../`, codificato o no). All'avvio, la lettura parte dalla fine di ogni log. `max_read_mb` limita quanto legge un passaggio.

**Suricata.** Se Suricata gira sull'host, ogni allarme di gravità alta diventa un evento HYPHA, raggruppato per firma, per host che ha aperto il flusso e per destinazione, al massimo una volta all'ora. L'host indicato è quello che ha aperto il flusso, non il mittente del pacchetto segnalato: un server che risponde alle tue richieste non viene mai indicato come origine.

```yaml
integrations:
  defense:
    listeners: {enabled: true, ignore: ["udp/5353"]}
    auth: {enabled: true, threshold: 20, total_threshold: 200, window: 10m, ignore_sources: ["172.16.0.0/12"]}
    web: {enabled: auto, threshold: 20, window: 10m, max_read_mb: 32}
  suricata: {alert_events: 1}
logs:
  windows_eventlog:
    - System
    - Application
    - {channel: Security, event_ids: [4624, 4625], local_event_ids: [4624]}
```

## Riferimento di esposizione

Alla prima lettura l'agente fissa un riferimento: tutto ciò che è aperto viene accettato, e un evento ne dà l'elenco completo, perché nulla di già aperto passi inosservato. In seguito, ogni elemento aperto fuori dal riferimento mette il controllo (`box.exposure` o `defense.listeners`) in avviso. L'allarme cessa appena l'elemento si chiude, o quando lo accetti sull'host dell'agente:

```bash
sudo hypha-agent exposition                     # ciò che è aperto; «+» = fuori dal riferimento
sudo hypha-agent exposition accepter listeners  # accetta le porte dell'host
sudo hypha-agent exposition accepter box-freebox
```

## Monitor e dashboard pronti

Modelli di monitor: «Router irraggiungibile o lettura rifiutata», «Linea Internet del router interrotta», «Il router apre qualcosa di nuovo verso Internet», «Router troppo caldo», «Nuovo dispositivo sul router», «Nuova porta in ascolto sulla rete», «Raffica di errori di autenticazione», «Raffica di sondaggi web». Dashboard pronte: «Router dell'operatore» e «Difesa dell'host». Vedi anche [Sicurezza](/it/docs/security/).

## Limiti

Letto su router reali: Freebox Delta (Freebox OS 4.13) e Livebox 7. Non ancora verificato su un router reale: un'apertura UPnP (UPnP è disattivato sui nostri router), la Freebox Pop, Ultra e Pro, e il comando `freebox-autoriser`, che richiede una pressione sul router (verificato su un router simulato). La difesa segnala; non garantisce che nessun attacco passi.
