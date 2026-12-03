"""Tableaux prêts des box opérateur et de la défense de l'hôte (agent 0.17.0).

Ajoutés en fin de catalogue par `dashboard_catalogue.py` ; chaque métrique et chaque contrôle visés
sont vérifiés contre le code de l'agent par `tests/test_defense.py`.
"""


def boards(board, ts, qv, top, checks, WARN80):
    H = "{$host}"
    B = "{$host,$box}"
    return [
        board("box", "Box opérateur", "Box opérateur", "Ligne Internet, débits et bande passante, températures, appareils "
              "connectés (nombres seuls), et ce que la box ouvre vers Internet.", ["box"], [
                  checks("w1", "Box lue", 0, 0, "box.can_connect"),
                  checks("w2", "Ligne Internet", 3, 0, "box.wan"),
                  checks("w3", "Ouvertures vers Internet", 6, 0, "box.exposure"),
                  qv("w4", "Éléments ouverts", 9, 0, f"max:box.exposure.items{B}", "count"),
                  ts("w5", "Débit (octets/s)", 0, 3, [f"avg:box.wan.rate_in{B}", f"avg:box.wan.rate_out{B}"], "byte_per_second"),
                  ts("w6", "Appareils connectés", 6, 3, [f"max:box.devices.active{B}", f"max:box.devices.total{B}"], "count", precision=0),
                  ts("w7", "Températures", 0, 7, [f"max:box.temperature{B} by {{sensor}}"], "degree_celsius"),
                  qv("w8", "Hors référence", 6, 7, f"max:box.exposure.new{B}", "count", thresholds=[{"value": 1, "color": "warn"}]),
                  qv("w9", "En service depuis", 9, 7, f"max:box.uptime{B}", "second"),
                  qv("w10", "Bande passante descendante", 6, 9, f"max:box.wan.bandwidth_in{B}", "bit_per_second"),
                  qv("w11", "Bande passante montante", 9, 9, f"max:box.wan.bandwidth_out{B}", "bit_per_second"),
              ], tvars=[{"name": "host", "tag": "host", "default": "*"}, {"name": "box", "tag": "box", "default": "*"}]),
        board("defense", "Sécurité", "Défense de l'hôte", "Ports en écoute sur le réseau, échecs d'authentification par service "
              "et par adresse, sondages web lus dans les journaux d'accès.", ["defense_listeners", "defense_auth", "defense_web"], [
                  checks("w1", "Ports en écoute", 0, 0, "defense.listeners"),
                  checks("w2", "Authentification", 3, 0, "defense.auth"),
                  checks("w3", "Sondages web", 6, 0, "defense.web"),
                  qv("w4", "Ports hors référence", 9, 0, f"max:defense.listeners.new{H}", "count", thresholds=[{"value": 1, "color": "warn"}]),
                  ts("w5", "Échecs d'authentification par service", 0, 3, [f"sum:defense.auth.failures{H} by {{service}}"], "count",
                     display="bars", precision=0),
                  ts("w6", "Adresses en échec (fenêtre)", 6, 3, [f"max:defense.auth.sources{H}", f"max:defense.auth.offenders{H}"],
                     "count", precision=0),
                  ts("w7", "Sondages web par type", 0, 7, [f"sum:defense.web.probes{H} by {{kind}}"], "count", display="bars", precision=0),
                  ts("w8", "Lignes d'accès lues", 6, 7, [f"sum:defense.web.lines{H}"], "count", precision=0),
                  top("w9", "Ports en écoute par hôte", 0, 11, f"max:defense.listeners.exposed{H} by {{host}}", "count", precision=0),
                  qv("w10", "Octets sautés (lecture bornée)", 6, 11, f"sum:defense.web.skipped{H}", "byte",
                     thresholds=[{"value": 1, "color": "warn"}]),
              ]),
    ]
