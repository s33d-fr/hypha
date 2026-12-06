---
id: agent-macos
path: /docs/agent-macos/
title: Installer l'agent sous macOS
nav: macOS
section: Installer l'agent
order: 11
updated: 2026-12-04
description: Installer hypha-agent sous macOS en une commande, en démon launchd ; ce qu'il collecte, vérifier, mettre à jour et désinstaller.
lead: Le même agent, en démon launchd, pour les Mac à puce Apple et les Mac Intel.
---
## Ce qu'il faut

- Un Mac à puce Apple (arm64) ou Intel (amd64). Sous Rosetta, le script choisit quand même le binaire arm64.
- Un compte administrateur (`sudo`).
- Un accès sortant en HTTPS vers `hypha.s33d.fr`. L'agent n'ouvre aucun port sur le réseau.
- Une clé d'ingestion : **Réglages › Clés API**, ou le bouton **Créer une clé et l'insérer** de la page **Installer l'agent**.

## Installer en une commande

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo HYPHA_API_KEY=hph_votre_cle bash
```

Le script télécharge le binaire, vérifie sa somme SHA-256, écrit `/etc/hypha/hypha.yaml` (droits 600), pose le démon `fr.s33d.hypha-agent` dans `/Library/LaunchDaemons`, puis le démarre. Les variables `HYPHA_URL`, `HYPHA_TAGS`, `HYPHA_HOSTNAME`, `HYPHA_LANG`, `HYPHA_FORCE_CONF` et `HYPHA_TLS_PIN` sont celles de [Linux](/docs/agent-linux/).

| Chemin | Contenu |
|---|---|
| `/usr/local/bin/hypha-agent` | le binaire |
| `/etc/hypha/hypha.yaml`, `/etc/hypha/conf.d/*.yaml` | la configuration |
| `/var/lib/hypha` | l'état et le tampon d'envoi |
| `/var/log/hypha-agent.log` | le journal de l'agent, qu'il fait tourner lui-même à 10 Mo |

Téléchargé par `curl`, le binaire ne porte pas l'attribut de quarantaine : Gatekeeper ne l'arrête pas.

## Vérifier

```bash
sudo hypha-agent status                           # état des collecteurs et du dernier envoi
sudo hypha-agent check-config                     # configuration fusionnée, secrets masqués
sudo launchctl print system/fr.s33d.hypha-agent   # « state = running »
tail -n 50 /var/log/hypha-agent.log
```

## Ce que l'agent collecte sous macOS

- Mesures du système toutes les 15 secondes : processeur, mémoire, échange, volumes, entrées-sorties, réseau, charge, processus, descripteurs ouverts. L'occupation du disque se lit sur `/System/Volumes/Data` : les volumes que macOS monte pour lui-même (système scellé, VM, Preboot…) sont écartés.
- Instantané des processus et des connexions réseau chaque minute.
- Inventaire au démarrage puis toutes les 6 heures : modèle, numéro de série, micrologiciel, puce, mémoire, disques NVMe et SATA (`system_profiler`), version de macOS, formules et casks de Homebrew, applications de `/Applications`.
- Mises à jour en attente : la liste que macOS garde après sa propre vérification. L'agent n'interroge jamais Apple.
- Démons launchd : un démon tiers de `/Library/LaunchDaemons` qui doit rester en marche (`KeepAlive`) et qu'on trouve arrêté deux relevés de suite donne le contrôle `launchd.job` en critique. `checks.launchd_jobs` ajoute des démons suivis à chaque relevé. Les démons d'Apple ne sont pas surveillés.
- Ports en écoute sur le réseau (contrôle `defense.listeners`) et les logiciels détectés, comme sous Linux.

Ce que l'agent ne voit pas sous macOS : le journal unifié (pas de collecte des journaux système, pas de comptage des échecs d'authentification), l'attente disque (`iowait`), et le besoin de redémarrer après une mise à jour, que macOS ne publie pas. Les gestes à distance (redémarrer un service) n'existent pas pour launchd.

## Mettre à jour

- Script : rejouez la commande d'installation ; seule une nouvelle version relance le démon.
- Automatique : avec `auto_update: true`, l'agent suit la version cible fixée dans **Réglages › Agents**, vérifie la signature du binaire, le remplace et s'arrête ; launchd relance le nouveau. Voir [Flotte et mises à jour](/docs/flotte/).

## Désinstaller

```bash
curl -fsSL https://hypha.s33d.fr/install/install.sh | sudo bash -s -- --uninstall
```

Le démon et le binaire sont retirés ; la configuration, l'état et le journal restent. Pour tout effacer : `sudo rm -rf /etc/hypha /var/lib/hypha /var/log/hypha-agent.log*`.
