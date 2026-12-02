"""Revue de sécurité du 01/12/2026, B5 : une maintenance sans portée ne publie plus son nom (interne)
sur les pages de statut publiques, mais un libellé générique et ses horaires."""
from datetime import timedelta

import fausse_base  # noqa: F401  (environnement des tests sans base)
from fausse_base import NOW

from hypha.status import service as S


def test_global_maintenance_name_is_not_published():
    base = {"start_ts": NOW - timedelta(minutes=10), "end_ts": NOW + timedelta(minutes=50), "recurrence": None,
            "enabled": True}
    downtimes = [{"id": 1, "name": "bascule PROD-SQL-02, rotation des mots de passe", "scope": {}, **base},
                 {"id": 2, "name": "Mise à jour de l'API", "scope": {"monitor_ids": [3]}, **base}]
    comps = [{"name": "API", "kind": "monitor", "ref_id": 3}]
    out = S._maintenances(downtimes, NOW, comps, {3: {"current": {}}}, {})
    assert len(out) == 2
    generic = [m for m in out if m.get("generic")]
    assert len(generic) == 1 and generic[0]["name"] == S.GENERIC_MAINTENANCE
    assert generic[0]["start"] and generic[0]["end"], "horaires gardés"
    assert not any("PROD-SQL" in m["name"] for m in out), "nom interne jamais publié"
    assert [m["name"] for m in out if not m.get("generic")] == ["Mise à jour de l'API"]
