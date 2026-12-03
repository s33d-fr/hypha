"""Modèles de moniteurs des box opérateur et de la défense de l'hôte (agent 0.17.0).

Box : joignabilité et lecture, ligne Internet, ce que la box ouvre vers Internet, températures.
Défense : port en écoute hors de la référence acceptée, rafales d'échecs d'authentification (et
connexion réussie après une rafale), sondages web. Ajoutés en fin de catalogue par `templates.py` ;
chaque contrôle ou métrique visé est publié par l'agent (vérifié par `tests/test_defense.py` contre
le code de l'agent). Les fonctions de construction viennent de `templates.py` en paramètres.
"""


def defense(_v, _metric, _check, two, SCOPE):
    BOX, SEC = "Box opérateur", "Sécurité"

    def check(tid, family, name, desc, check_name, by, alert, recovery, priority=2):
        return {"id": tid, "family": family, "name": name, "description": desc, "vars": [],
                "build": lambda v: _check(name, check_name, list(by), priority=priority, message=two(alert, recovery))}

    return [
        # ── Box opérateur ─────────────────────────────────────────────────────────────────────
        check("box_down", BOX, "Box injoignable ou lecture refusée",
              "L'agent ne lit plus la box : box éteinte, mot de passe ou jeton refusé, ou certificat de la box changé "
              "(box remplacée, ou interception sur le réseau local). Le message dit lequel.",
              "box.can_connect", ("host", "box"), "Box {{tags.box}} (lue par {{host}}) injoignable ou lecture refusée.",
              "Box {{tags.box}} de nouveau lue par {{host}}.", 2),
        check("box_wan_down", BOX, "Ligne Internet de la box coupée",
              "La box dit sa ligne Internet coupée (fibre, cuivre ou 4G de secours non comprise).",
              "box.wan", ("host", "box"), "Ligne Internet de la box {{tags.box}} coupée.",
              "Ligne Internet de la box {{tags.box}} de nouveau en service.", 1),
        check("box_exposure", BOX, "La box ouvre quelque chose de nouveau vers Internet",
              "Redirection de port, ouverture UPnP, zone exposée (DMZ), accès à distance, service de la box ou pare-feu IPv6 "
              "coupé apparus hors de la référence acceptée. Si c'est voulu : « hypha-agent exposition accepter box-<nom> » sur "
              "l'hôte de l'agent ; l'alerte tombe aussi dès que l'ouverture disparaît.",
              "box.exposure", ("host", "box"), "La box {{tags.box}} ouvre quelque chose de nouveau vers Internet.",
              "Plus rien d'ouvert hors référence sur la box {{tags.box}}.", 2),
        {"id": "box_new_device", "family": BOX, "name": "Nouvel appareil sur la box",
         "description": "Un appareil que l'agent n'avait jamais vu s'est branché ou connecté au Wi-Fi de la box. L'agent "
                        "garde sur l'hôte l'empreinte des appareils déjà vus (une box qui oublie puis réapprend un appareil "
                        "ne déclenche rien) ; HYPHA ne reçoit que le nombre, l'appareil se lit dans l'interface de la box. "
                        "L'alerte tombe une heure après. Agent 0.17.3 ou suivant.",
         "vars": [SCOPE],
         "build": lambda v: _metric("Nouvel appareil sur la box", f"max:box.devices.new{{{v['scope']}}} by {{host,box}}", ">=", 1,
                                    window_s=600, aggregation="max", priority=3,
                                    message=two("Box {{tags.box}} : {{value}} appareil(s) jamais vu(s) depuis une heure.",
                                                "Box {{tags.box}} : plus d'appareil nouveau depuis une heure."))},
        {"id": "box_temperature", "family": BOX, "name": "Box trop chaude",
         "description": "Un capteur de la box (processeur, disque) au-dessus du seuil pendant 15 minutes. Les processeurs d'une "
                        "Freebox Delta tournent couramment vers 80 °C.",
         "vars": [SCOPE, _v("critical", "Température critique (°C)", default=95), _v("warning", "Avertissement (°C)", default=90)],
         "build": lambda v: _metric("Box trop chaude", f"max:box.temperature{{{v['scope']}}} by {{host,box,sensor}}", ">",
                                    v["critical"], v["warning"], window_s=900, aggregation="min", priority=3,
                                    message=two("Box {{tags.box}} : capteur {{tags.sensor}} à {{value}} °C.",
                                                "Box {{tags.box}} : capteur {{tags.sensor}} revenu sous le seuil."))},

        # ── Défense de l'hôte ─────────────────────────────────────────────────────────────────
        check("defense_new_listener", SEC, "Nouveau port en écoute sur le réseau",
              "Un port s'est ouvert sur une adresse réseau de l'hôte hors de la référence acceptée (la boucle locale n'est "
              "jamais comptée). Si c'est voulu : « hypha-agent exposition accepter listeners » ; l'alerte tombe aussi dès que "
              "le port se ferme.",
              "defense.listeners", ("host",), "{{host}} : nouveau port en écoute sur le réseau.",
              "{{host}} : plus de port en écoute hors référence.", 3),
        check("defense_auth_burst", SEC, "Rafale d'échecs d'authentification",
              "Avertissement : une adresse dépasse le seuil d'échecs (SSH, SMTP, IMAP, Windows) dans la fenêtre, ou toutes "
              "ensemble dépassent le seuil global. Critique : connexion réussie depuis une adresse qui venait d'échouer.",
              "defense.auth", ("host",), "{{host}} : rafale d'échecs d'authentification, ou connexion réussie juste après.",
              "{{host}} : plus de rafale d'échecs d'authentification.", 2),
        check("defense_web_probes", SEC, "Sondage web en rafale",
              "Une adresse demande en rafale des fichiers sensibles (.env, .git, sauvegardes de configuration) ou du système "
              "(etc/passwd), ou remonte l'arborescence, d'après les journaux d'accès lus sur place.",
              "defense.web", ("host",), "{{host}} : sondage web en rafale.", "{{host}} : plus de sondage web en rafale.", 3),
    ]
