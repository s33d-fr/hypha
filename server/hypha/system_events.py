"""Événements écrits par HYPHA lui-même dans le flux d'une organisation (source `hypha`) : ce que le
serveur a ignoré ou refusé pour elle (règle de masquage illisible, plafond atteint…), pour que rien
ne se perde en silence. Un même événement (`key`) n'est écrit qu'une fois par jour et par espace,
quel que soit le nombre de nœuds et de processus.

Écrit dans un point de sauvegarde : un échec est journalisé, il n'annule jamais la requête en cours.
"""
import logging

log = logging.getLogger("hypha.events")

ONCE_A_DAY = """
    INSERT INTO events (org_id, ts, host_id, source, event_type, title, text, alert_type, priority, tags,
                        aggregation_key)
    SELECT %s, now(), NULL, 'hypha', %s, %s, %s, %s, 'normal', '{}'::jsonb, %s
     WHERE NOT EXISTS (SELECT 1 FROM events WHERE org_id = %s AND aggregation_key = %s
                          AND ts > now() - interval '1 day')
"""


async def once_a_day(conn, org_id: int, event_type: str, key: str, title: str, text: str = "",
                     alert_type: str = "warning") -> bool:
    """Écrit l'événement s'il n'a pas déjà été écrit dans les dernières 24 h ; vrai si la requête est passée."""
    import psycopg
    key = f"hypha:{key}"[:200]
    try:
        async with conn.transaction():
            await conn.execute(ONCE_A_DAY, (org_id, event_type, title[:500], text[:4000], alert_type, key,
                                            org_id, key))
        return True
    except psycopg.OperationalError:
        raise
    except psycopg.Error as e:
        log.warning("événement %s non écrit (org %s) : %s", key, org_id, str(e).splitlines()[0] if str(e) else e)
        return False
