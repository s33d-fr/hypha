---
id: boxes-defense
path: /docs/box-et-defense/
title: "Box opérateur et défense de l'hôte : Freebox, Livebox, ports ouverts, échecs d'authentification, sondages web"
nav: Box et défense
section: Intégrations
order: 29
updated: 2026-12-04
description: HYPHA lit la Freebox ou la Livebox en lecture seule (ligne, débit, appareils, tout ce que la box ouvre vers Internet) et surveille l'hôte - ports en écoute, rafales d'échecs d'authentification, sondages web, alertes Suricata.
lead: Savoir ce que votre box ouvre vers Internet et ce que vos serveurs écoutent, être prévenu quand cela change, voir les rafales d'échecs de connexion et les sondages web. Détection seule, rien n'est bloqué.
---
## En un coup d'œil

| Partie | Ce que l'agent lit | Ce qui part vers HYPHA |
|---|---|---|
| Box | L'interface locale de la box, en HTTPS | Ligne, débits, températures, nombre d'appareils, liste de ce que la box ouvre |
| Ports en écoute | Les sockets de l'hôte | Les ports en écoute sur une adresse réseau, avec le processus |
| Authentification | Les journaux déjà collectés | Nombres d'échecs, adresses au-delà du seuil, compte d'une connexion réussie juste après une rafale |
| Sondages web | Les journaux d'accès, sur place | Nombres de sondages, adresses au-delà du seuil, trois requêtes en exemple |

La défense est active par défaut sur chaque agent 0.17.0 et suivant. Une box se déclare dans la configuration.

## Box opérateur

HYPHA lit la **Freebox** (Freebox OS : Delta, Ultra, Pop, Revolution, et la Pro si son interface locale est ouverte) et la **Livebox** (relevé sur une Livebox 7). Les box de Bouygues Telecom et de SFR ne sont pas encore prises en charge. L'agent tourne sur une machine du réseau de la box : il ne s'installe pas dans la box.

La lecture passe en HTTPS. Le certificat de la box n'est signé par aucune autorité publique : l'agent retient au premier contact la clé de l'autorité qui le signe (ou du certificat lui-même) et son nom, puis refuse tout autre certificat. Un événement « Certificat de la box retenu » le dit.

Ce qui quitte votre réseau : l'état de la ligne, les débits, les températures, le **nombre** d'appareils connectés et actifs, et la liste de ce que la box ouvre vers Internet, avec pour chaque ouverture le port, l'adresse locale visée et la description de la règle. Jamais l'adresse publique de la box, ni la liste des appareils connectés : leurs noms, adresses et adresses MAC restent chez vous. Pour reconnaître un appareil déjà vu, l'agent garde sur l'hôte l'empreinte salée de chaque adresse MAC (fichier `appareils-<box>.json` du dossier d'état, oubliée après 180 jours sans revoir l'appareil) : l'empreinte d'une adresse MAC n'est pas anonyme, et elle ne quitte jamais l'hôte. Seul part le nombre d'appareils jamais vus (`box.devices.new`).

**Freebox.** Demandez un jeton de lecture, puis validez sur la box (flèche droite de l'afficheur, ou écran de la Freebox) :

```bash
sudo hypha-agent freebox-autoriser --url https://mafreebox.freebox.fr --sortie /etc/hypha/freebox.token
```

Dans Freebox OS (Paramètres › Gestion des accès › Applications), laissez coupé le droit « Modification des réglages de la Freebox » : la lecture suffit.

**Livebox.** Le compte `admin` de l'interface, son mot de passe dans un fichier en 600. Après un mot de passe refusé, l'agent attend 15 minutes avant de réessayer : la Livebox bloque son interface après plusieurs échecs.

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

Ce que l'agent compte comme ouvert vers Internet : chaque redirection de port active, chaque ouverture UPnP, l'UPnP lui-même (tout appareil du réseau peut alors ouvrir un port), la zone exposée (DMZ), l'accès à distance à l'interface de la box, les services de la box joignables depuis Internet (Freebox : accès à distance, FTP, VPN, BitTorrent), les ouvertures IPv6 de la Livebox, et un pare-feu IPv6 coupé.

| Mesure ou contrôle | Sens |
|---|---|
| `box.can_connect` | Box lue (critique : box injoignable, mot de passe ou jeton refusé, certificat changé) |
| `box.wan`, `box.wan.up` | Ligne Internet en service |
| `box.wan.rate_in`, `box.wan.rate_out` | Débits en octets par seconde (Freebox) |
| `box.temperature`, `box.fan.speed` | Capteurs de la box (Freebox) |
| `box.devices.total`, `box.devices.active` | Nombre d'appareils, relu toutes les 5 minutes |
| `box.devices.new` | Appareils que l'agent n'avait jamais vus, comptés pendant une heure après leur première vue ; le premier relevé pose la liste sans rien compter, et un appareil que la box oublie puis réapprend ne compte pas (agent 0.17.3) |
| `box.exposure`, `box.exposure.items`, `box.exposure.new` | Ce que la box ouvre, et ce qui est hors de la référence acceptée |

## Défense de l'hôte

Détection seule : l'agent ne bloque rien et ne change aucun pare-feu.

**Ports en écoute.** Les ports TCP en écoute et les ports UDP ouverts sur une adresse réseau de l'hôte, avec leur processus. La boucle locale (127.0.0.1, ::1) ne compte pas. Un port UDP de la plage éphémère est un client (résolution DNS, NTP) : ignoré. Un port TCP de la plage éphémère change à chaque démarrage (RPC, NFS, services Windows) : il est suivi par le nom de son processus. « En écoute sur le réseau » ne veut pas dire « joignable depuis Internet » : le pare-feu de l'hôte ou la box peuvent le fermer. Les ports clients DHCP (68) et DHCPv6 (546) sont ignorés aussi. La plage éphémère est celle du système : `ip_local_port_range` sous Linux, les réglages TCP et UDP sous Windows, qui peuvent la faire commencer bien en dessous de 49152 ; sur un tel hôte, un nouveau port d'un processus déjà en écoute ne compte pas, seul un nouveau processus en écoute compte. Sous Windows, les deux ports UDP réservés (512 à 1023) que le client NFS ouvre au nom de System changent à chaque démarrage : ils sont suivis comme port variable de System. Une référence posée par les agents 0.17.0 à 0.17.2 passe à ces règles au premier relevé de l'agent 0.17.3, sans rien annoncer.

**Échecs d'authentification.** Lus dans les journaux que l'agent collecte déjà : SSH, SMTP authentifié de Postfix, IMAP et POP de Dovecot, et sous Windows les ouvertures de session du canal Security (4625 en échec, 4624 réussie). L'agent lit ces deux événements d'office, sur l'hôte : aucune de ces lignes ne part. Pour les retrouver aussi dans HYPHA, listez le canal vous-même (exemple ci-dessous). Les échecs qu'Exchange enregistre sans adresse d'origine (SMTP, IMAP et POP authentifiés) comptent dans le seuil global. Avertissement quand une adresse dépasse le seuil dans la fenêtre, ou quand toutes ensemble dépassent le seuil global (attaque répartie). Critique quand une connexion réussit depuis une adresse qui venait d'échouer. Sous macOS, l'agent ne compte pas les échecs d'authentification : il ne lit pas le journal unifié.

**Sondages web.** L'agent lit sur place les journaux d'accès de nginx et d'Apache (formats common, combined et vhost_combined) : aucune ligne n'est envoyée. Une requête compte comme sondage si elle vise un fichier sensible (`.env`, `.git`, sauvegardes de configuration) ou un fichier du système (`etc/passwd`), d'après les listes publiques de l'OWASP Core Rule Set, ou si elle remonte l'arborescence (`../`, encodé ou non). Au démarrage, la lecture part de la fin de chaque journal. `max_read_mb` borne la lecture d'un passage.

**Suricata.** Si Suricata tourne sur l'hôte, chaque alerte de gravité haute devient un événement HYPHA, regroupé par signature, par hôte qui a ouvert le flux et par cible, une fois par heure au plus. L'hôte retenu est celui qui a ouvert le flux, pas l'auteur du paquet alerté : un serveur qui répond à vos requêtes n'est jamais désigné comme l'origine.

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

## Référence d'exposition

Au premier relevé, l'agent pose une référence : tout ce qui est ouvert est accepté, et un événement en donne la liste complète, pour que rien de déjà ouvert ne passe sans être vu. Ensuite, tout élément ouvert hors de cette référence met le contrôle (`box.exposure` ou `defense.listeners`) en avertissement. L'alerte tombe dès que l'élément se ferme, ou quand vous l'acceptez sur l'hôte de l'agent :

```bash
sudo hypha-agent exposition                     # ce qui est ouvert ; « + » = hors référence
sudo hypha-agent exposition accepter listeners  # accepte les ports de l'hôte
sudo hypha-agent exposition accepter box-freebox
```

## Moniteurs et tableaux prêts

Modèles de moniteurs : « Box injoignable ou lecture refusée », « Ligne Internet de la box coupée », « La box ouvre quelque chose de nouveau vers Internet », « Box trop chaude », « Nouvel appareil sur la box », « Nouveau port en écoute sur le réseau », « Rafale d'échecs d'authentification », « Sondage web en rafale ». Tableaux prêts : « Box opérateur » et « Défense de l'hôte ». Voir aussi [Sécurité](/docs/securite/).

## Limites

Lu sur de vraies box : Freebox Delta (Freebox OS 4.13) et Livebox 7. Pas encore éprouvé sur une vraie box : une ouverture UPnP relevée (UPnP coupé sur nos box), la Freebox Pop, l'Ultra et la Pro, et la commande `freebox-autoriser`, qui demande l'appui sur la box (éprouvée contre une box simulée). La défense signale ; elle ne garantit pas qu'aucune attaque ne passe.
