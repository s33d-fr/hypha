---
id: fleet
path: /docs/flotte/
title: Flotte d'agents et mises à jour signées
nav: Flotte et mises à jour
section: Installer l'agent
order: 15
updated: 2026-11-19
description: Suivre la version et l'état de chaque agent, mettre toute une flotte à jour depuis l'interface, avec des binaires signés et vérifiés.
lead: Une version cible choisie dans l'interface, et chaque agent se met à jour seul, après avoir vérifié la signature du binaire.
---
## La page Agents

**Réglages › Agents** liste chaque agent : hôte, version (colorée si elle retarde), système, dernier contact, état de chaque collecteur et intégration, capacités (actions, tests synthétiques privés, mise à jour automatique, équipements SNMP) et dernière erreur.

## Le canal de contrôle

L'agent interroge le serveur toutes les 30 secondes (`control.interval`). Il y lit la version cible, les actions approuvées et les tests synthétiques qui lui reviennent. Le serveur ne se connecte jamais à l'agent : aucun port n'est ouvert sur vos machines.

## Mettre à jour une flotte

1. Posez `auto_update: true` dans la configuration des agents concernés.
2. Dans **Réglages › Agents**, sélectionnez un agent, plusieurs, ou toute la flotte d'un système, puis choisissez la version cible.
3. Suivez l'état en direct : téléchargement, vérification, installation, puis la nouvelle version au contact suivant.

À chaque mise à jour, l'agent :

1. télécharge `SHA256SUMS` et sa signature `SHA256SUMS.sig` depuis `<url>/install/` ;
2. vérifie la signature **ed25519** avec la clé publique intégrée à l'agent lors de sa construction ;
3. télécharge le binaire de sa plateforme et contrôle sa somme SHA-256 ;
4. lance le nouveau binaire pour vérifier sa version et la configuration en place ;
5. le pose, puis redémarre : sous Linux par systemd, sous Windows par un processus détaché.

Une signature absente ou fausse arrête tout : l'agent garde son binaire et signale l'échec. `SHA256SUMS` signé doit nommer `version.txt` : une publication sans cette ligne est refusée. Un échec est retenté une heure plus tard, trois fois au plus.

La mise à jour automatique ne revient jamais à une version plus ancienne : une version cible inférieure à la version en place est refusée (« rétrogradation refusée » dans la colonne Mise à jour). Pour revenir en arrière, proposez puis approuvez l'action **Mettre l'agent à jour** vers cette version.

Poser une version cible demande une session ouverte dans l'interface : une clé d'application reçoit un refus (403).

Sous Linux, `/usr` reste en lecture seule pour l'agent : il prépare le binaire vérifié sous `/var/lib/hypha`, et c'est le démarrage suivant de l'unité qui revérifie la signature et le pose.

En conteneur, l'agent ne se met jamais à jour lui-même : changez la version de l'image.

## Antivirus et mise à jour automatique

Avant de poser une nouvelle version, l'agent lance une fois le binaire téléchargé (`version`, puis `check-config`). Certains antivirus retiennent ce premier lancement d'un exécutable inconnu (environ une minute pour Norton 360), le refusent (« Accès refusé ») ou mettent le fichier en quarantaine.

L'agent attend 3 minutes au plus. Au-delà, ou si le lancement est refusé, il garde son binaire et publie l'état **bloquée par l'antivirus** (code `blocked_by_security_software`), avec le message complet. La page Agents l'affiche en tête, avec la liste des agents concernés.

Remède, au choix :

1. autorisez le dossier `C:\ProgramData\Hypha\update\` dans l'antivirus (sous Linux, `/var/lib/hypha/update/` : montage `noexec`, SELinux ou fapolicyd) ;
2. ou lancez une fois le nouveau binaire en administrateur, pour que l'antivirus l'apprenne.

Redémarrez ensuite le service **HyphaAgent** : un nouvel essai part au contact suivant, sans attendre l'heure. Sinon l'agent réessaie une heure plus tard, trois fois au plus.

## Identité propre de chaque agent

Chaque agent reçoit du serveur, à son premier contact, un secret qui n'appartient qu'à lui. Il le garde dans son dossier d'état (`/var/lib/hypha/agent_secret`, lisible par root seul ; sous Windows `C:\ProgramData\Hypha\agent_secret`, SYSTEM et Administrateurs seuls) et le présente à chaque envoi. Le serveur n'en garde que l'empreinte. Dès que l'agent l'a présenté une fois, le serveur refuse toute requête qui porte son identifiant sans ce secret : une autre machine qui détient la clé d'ingestion ne peut plus se faire passer pour lui ni prendre ses actions. Un agent ne change plus d'organisation sans présenter son secret.

Un agent réinstallé qui a perdu son dossier d'état est refusé (« identité de l'agent refusée » dans sa dernière erreur). Sélectionnez-le dans la page Agents, puis **Réinitialiser l'identité** (administrateur, session ouverte) : il reçoit un nouveau secret au contact suivant.

Les agents 0.15 et plus anciens n'ont pas de secret propre et continuent de fonctionner comme avant.

## Auto-hébergement

Le kit d'auto-hébergement sert les binaires signés et leur signature sous `/install/` de votre serveur : vos agents se mettent à jour depuis chez vous, sans joindre S33D.
