"""Les vingt-deux langues de l'interface, partout où le serveur et la base filtrent une langue."""
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
LANGUES = ("fr", "en", "es", "de", "it", "pt", "pl", "el", "ar", "zh",
           "nl", "sv", "nb", "cs", "hu", "ro", "sk", "hr", "sl", "tr", "ja", "ko")


def _lire(rel):
    return (RACINE / rel).read_text(encoding="utf-8")


def test_langues_des_canaux():
    from hypha.api.settings_routes import CHANNEL_LANGS
    assert tuple(CHANNEL_LANGS) == LANGUES


def test_motifs_des_appareils_push_et_du_fournisseur():
    attendu = "^(" + "|".join(LANGUES) + ")$"
    assert f'pattern="{attendu}"' in _lire("server/hypha/api/push.py")
    assert f'LANGS = "{attendu}"' in _lire("server/hypha/api/provider.py")


def test_contrainte_de_la_base():
    sql = _lire("schema/017_push_langues22.sql")
    check = re.search(r"CHECK \(lang IN \((.*?)\)\);", sql, re.S).group(1)
    assert tuple(re.findall(r"'([a-z]{2})'", check)) == LANGUES
    assert "DROP CONSTRAINT IF EXISTS push_subscriptions_lang_check" in sql   # rejouable


def test_textes_des_notifications_push():
    """Boutons et notes des notifications (ui/sw.js) : les 22 langues, toutes avec les mêmes textes."""
    bloc = _lire("ui/sw.js").split("const TEXT = {", 1)[1].split("\n};", 1)[0]
    assert tuple(re.findall(r"^  ([a-z]{2}): \{", bloc, re.M)) == LANGUES
    for cle in ("ack", "open", "acked", "ack_failed", "login", "ok_now", "offline", "sep", "renewed"):
        assert len(re.findall(rf"\b{cle}: '[^']+'", bloc)) == len(LANGUES), cle
