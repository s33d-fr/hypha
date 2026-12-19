---
id: alerts
path: /docs/alertes-et-canaux/
title: Alertes, vue Problèmes et canaux de notification
nav: Alertes et canaux
section: Alerter et agir
order: 41
updated: 2026-12-19
description: La vue Problèmes de HYPHA, l'acquittement, les priorités, les escalades, et les canaux de notification (e-mail, notifications push, webhook, Slack, Teams, Telegram, Discord, Google Chat, Mattermost, ntfy, PagerDuty, Opsgenie) et les outils de tickets : GLPI, ServiceNow, Jira, iTop, Znuny, Redmine.
lead: Une seule liste de ce qui ne va pas, triée par priorité, et des notifications qui arrivent là où l'équipe travaille.
---
## La vue Problèmes

En tête de la barre latérale, **Problèmes** liste tous les groupes de moniteurs hors OK de l'espace, triés par priorité puis par ancienneté. Un compteur des problèmes non acquittés reste visible dans la barre latérale.

Pour chaque ligne : priorité, état, moniteur, groupe, hôte, valeur, durée qui court, prise en charge, dernière notification. Les actions :

- **Acquitter**, avec un commentaire : les relances et les escalades s'arrêtent ; un retour à OK efface l'acquittement. La sélection multiple acquitte en lot.
- **Expliquer** : l'IA de S33D décrit la cause probable (voir [Explication et réparation](/docs/explication-et-reparation/)).
- **Mettre en maintenance** (voir [Maintenances](/docs/maintenances/)).
- **Ouvrir un incident**, prérempli avec le moniteur, le groupe et leur historique (voir [Incidents](/docs/incidents/)).

Filtres : priorité, état, acquittés ou non, mis en attente par une maintenance ou une dépendance, texte libre.

## Priorités

| Priorité | Couleur | Usage conseillé |
|---|---|---|
| P1 | rouge | service arrêté pour les clients |
| P2 | orange | panne qui s'aggrave ou touche une fonction |
| P3 | jaune | dégradation à traiter dans la journée |
| P4 | bleu | à planifier |
| P5 | gris | information |

## Canaux de notification

**Réglages › Canaux de notification** (rôle administrateur). Chaque canal a un bouton **Envoyer un essai**.

| Canal | Réglage |
|---|---|
| E-mail | une ou plusieurs adresses ; message en HTML sobre avec l'état, la valeur, le seuil, le lien vers le moniteur et vers l'explication, et les dernières lignes de journal de l'hôte |
| Notifications push | tous les membres de l'espace ou des membres choisis ; notification sur les téléphones et ordinateurs qu'ils ont activés, avec le lien vers le problème et son explication, et un bouton **Acquitter** (voir [Application mobile](/docs/application-mobile/)) |
| Webhook | adresse et en-têtes ; corps JSON `{monitor, group, state, value, message, url}` |
| Slack, Microsoft Teams, Google Chat, Discord, Mattermost | adresse du webhook entrant |
| Telegram | jeton du robot et identifiant de la conversation |
| ntfy | serveur, sujet, jeton facultatif |
| PagerDuty | clé de routage (Events API v2) : déclenchement puis résolution |
| Opsgenie | clé d'API et région (UE ou US) : création puis fermeture |
| GLPI, ServiceNow, Jira, iTop, Znuny, Redmine | outils de tickets, branchés dans Réglages › Gestion des tickets (voir ci-dessous) |

Chaque envoi a 10 secondes pour aboutir, et deux nouvelles tentatives. Les secrets d'un canal (jetons, clés, en-têtes) ne sont jamais réaffichés.

Les notifications par SMS, prévues dans les formules Pro et Entreprise (0,10 € HT l'unité), ne sont pas encore ouvertes.

### Outils de tickets

Réglages › **Gestion des tickets** branche GLPI, ServiceNow, Jira (Cloud ou Data Center, Jira Service Management compris), iTop, Znuny (ou l'OTRS communautaire) et Redmine. HYPHA y ouvre trois sortes de tickets :

- **Problèmes** : l'outil s'ajoute comme canal aux moniteurs qui doivent ouvrir des tickets. Un ticket par moniteur et par groupe tant qu'il n'est pas résolu. Par défaut seule une alerte en ouvre un ; le réglage « Avertissement et alerte » ajoute les avertissements et l'absence de données.
- **Incidents déclarés** : la case **Incidents** d'un outil y ouvre un ticket pour chaque incident déclaré (voir [Incidents](/docs/incidents/)), quelle que soit sa sévérité. Chaque changement de statut y écrit une note ; l'incident résolu le résout. Les tickets d'un incident s'affichent sur sa page.
- **Maintenances** : avec la case des maintenances, chaque maintenance planifiée devient un **changement** (voir [Maintenances](/docs/maintenances/)), avec sa fenêtre. Une modification y écrit une note ; la fin de la fenêtre ou la suppression de la maintenance le clôt (ServiceNow et iTop : une note seulement, la clôture d'un changement reste à leur processus de changement). Une maintenance déjà finie à sa création n'ouvre rien ; une maintenance récurrente ouvre un seul changement.

Le titre porte une référence stable (`[HYPHA-1a2b3c4d5e]`), écrite aussi dans le champ de corrélation de ServiceNow et en étiquette Jira. Les notifications suivantes (relance, escalade, instabilité, rappel) écrivent une note sur le ticket ouvert. Au retour à la normale, HYPHA résout le ticket, puis le relit : une résolution que l'outil n'a pas prise est affichée en erreur.

**Suivi** : toutes les deux minutes, HYPHA relit chaque ticket ouvert. Le numéro, le statut et la personne affectée s'affichent sur le problème, sur l'incident et dans Réglages › Gestion des tickets. Un ticket fermé à la main dans l'outil ne ferme jamais l'alerte ; une reprise qui n'a pas pu être transmise est rattrapée à cette relecture.

Rien n'est perdu quand l'outil est injoignable : la demande attend dans la file de HYPHA, réessayée à 1, 2, 5, 15, 30 puis 60 minutes (ou au délai demandé par l'outil) pendant 24 heures. Avant chaque création, HYPHA cherche la référence dans l'outil : un envoi coupé après la création reprend le ticket existant au lieu d'en ouvrir un second. **Envoyer un essai** ouvre un ticket, y écrit une note et le résout aussitôt.

| Outil | Accès | Ce que fait HYPHA |
|---|---|---|
| GLPI | adresse de l'API REST (`apirest.php`), jeton de l'application, jeton d'API d'un utilisateur (Préférences › Clés d'accès distant), de préférence un compte de service au profil Technicien | ticket (incident ou demande), suivis, solution (statut « Résolu ») ; maintenance en changement, résolu à la fin. Urgence d'après la priorité du moniteur. Facultatifs : entité, catégorie ITIL, source de la demande |
| ServiceNow | adresse de l'instance, compte et mot de passe ou client OAuth ; rôle itil | incident, notes de travail, état et code de résolution réglables (code vide : un code actif de l'instance) ; maintenance en demande de changement (`change_request`, type réglable), note à la fin |
| Jira | adresse du site, jeton d'API (Cloud) ou jeton d'accès personnel (Data Center), clé du projet | ticket du type choisi (un type pour les incidents et un pour les maintenances, facultatifs), commentaires, transition vers un statut terminé |
| iTop | adresse, compte au profil « REST Services User », organisation, équipe et agent | demande utilisateur (ou incident, classe réglable), journal privé ; à la reprise, affectation à l'équipe et à l'agent (iTop ne résout pas une demande nouvelle) puis résolution ; maintenance en changement normal, note à la fin, clôture laissée au processus de changement |
| Znuny | adresse en `/otrs`, agent et mot de passe, utilisateur client existant, service web importé du modèle GenericTicketConnectorREST | ticket dans la file choisie avec un article interne, articles internes ensuite, état de clôture réglable (« closed successful ») ; maintenance en ticket du type choisi. Les relectures passent par une session Znuny : le mot de passe ne figure jamais dans une adresse |
| Redmine | adresse, clé d'API (service web REST activé), projet | demande du tracker choisi, notes, statut fermé ; maintenance en demande datée de la fenêtre |

GLPI, iTop, Znuny et Redmine admettent une adresse en http pour un outil de votre réseau ; ServiceNow et Jira exigent https. Un outil sur un réseau privé n'est joint que si l'espace autorise les cibles privées (auto-hébergement).

Éprouvé en décembre 2026 contre Jira Cloud, une instance de développeur ServiceNow (compte au seul rôle itil), GLPI 12.0.3, iTop 3.2.2, Znuny 7.3.8 et Redmine 6.1.7 : pour chacun, essai du canal, incident déclaré ouvert puis résolu, maintenance ouverte en changement puis close, affectation faite dans l'outil puis relue. Jira : une vraie alerte a ouvert un ticket en 30 secondes, et un ticket fermé à la main a été relu sans fermer l'alerte. ServiceNow : « Solution provided » n'existe plus sur cette instance ; laissé vide, le code de résolution est pris parmi les codes que l'instance accepte.

## Escalades

Dans les options d'un moniteur : si un groupe reste hors OK et non acquitté après un délai (par exemple 15 minutes), HYPHA prévient d'autres canaux, avec leur propre message. Plusieurs marches se suivent.

## Rapports programmés

**Réglages › Rapports** envoie par e-mail, à l'échéance choisie :

- un **résumé** : disponibilité des hôtes, alertes par priorité, moniteurs les plus bruyants, durée des problèmes, SLO, incidents, hôtes apparus ou disparus, mises à jour de sécurité en attente, certificats à renouveler sous 30 jours ;
- l'**état des SLO** ;
- un **tableau de bord** rendu en valeurs et petites courbes.

Chaque rapport a un aperçu et un bouton d'envoi immédiat.
