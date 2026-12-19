"""Retenue des notifications (contrat § 55) : une alerte confiée à l'agent attend, puis part ou se tait. Aucune base."""
from datetime import datetime, timedelta, timezone

import pytest
from fausse_base import MEMBER, OWNER, Conn, DB, mk, run  # noqa: F401

from hypha.monitors import evaluate as ev
from hypha.oncall import gestures as G
from hypha.oncall import hold as H

T0 = datetime(2026, 12, 16, 9, 0, tzinfo=timezone.utc)
G1 = "host:app-01,unit:diag.service"
MON = {"id": 6, "org_id": 1, "priority": 3, "muted_until": None}


@pytest.fixture()
def world(monkeypatch):
    w = {"can": True, "given_up": False, "asked": 0}

    async def can(*a):
        w["asked"] += 1
        return w["can"]

    async def up(*a):
        return w["given_up"]
    monkeypatch.setattr(H, "_can_wait", can)
    monkeypatch.setattr(H, "_given_up", up)
    return w


def step(prev, state, now, m=None, minutes=20, renotify_s=0, suppress=None, opts=None, recent=None):
    """Un tour du worker : plan, retenue ; rend (nouvel état, groupes notifiés, plan)."""
    p = ev.plan(prev, {G1: (state, 1.0)} if state else {}, now, 600, False, renotify_s, False, opts=opts, suppress=suppress,
                recent_changes=recent)
    held = run(H.retain(None, None, m or MON, prev, p, now, minutes, suppress))
    old = prev.get(G1)
    if not p.upserts:
        return {}, [(n[3], n[1]) for n in p.notices], p
    u = p.upserts[0]
    until = held[G1] if G1 in held else old.held_until if old else None
    new = {G1: ev.PrevState(u[1], u[2], u[3], u[4], u[5], escalation_step=p.flags[G1][1], suppressed=p.flags[G1][2],
                            held_until=until)}
    sent = [("change", t[2]) for t in p.transitions if t[4]] + [(n[3], n[1]) for n in p.notices]
    sent += [("renotify", r[1]) for r in p.renotify] + [("escalation", e[1]) for e in p.escalations]
    return new, sent, p


def test_solved_while_waiting_nobody_is_told(world):
    s, sent, p = step({}, "ALERT", T0)
    assert sent == [] and s[G1].held_until == T0 + timedelta(minutes=20) and s[G1].last_notified is None
    assert p.transitions == [(G1, "OK", "ALERT", 1.0, False)], "le changement reste à l'historique"
    s, sent, _ = step(s, "ALERT", T0 + timedelta(minutes=5), renotify_s=60,
                      opts=ev.Options.of({"escalations": [{"after_s": 60, "channel_ids": [8]}]}))
    assert sent == [] and s[G1].held_until and s[G1].escalation_step == 0
    s, sent, _ = step(s, "OK", T0 + timedelta(minutes=9))
    assert sent == [] and s[G1].held_until is None
    assert world["asked"] == 1, "un accord n'est cherché qu'à l'ouverture"


@pytest.mark.parametrize("why", ["délai", "l'agent rend la main", "agent arrêté ou mode quitté"])
def test_released_once_then_behaves_like_any_alert(world, why):
    s, _, _ = step({}, "ALERT", T0)
    world["given_up"] = why == "l'agent rend la main"
    now = T0 + timedelta(minutes=21 if why == "délai" else 3)
    s, sent, _ = step(s, "ALERT", now, minutes=0 if why.startswith("agent") else 20)
    assert sent == [("released", "ALERT")] and s[G1].held_until is None and s[G1].last_notified == now
    s, sent, _ = step(s, "ALERT", now + timedelta(minutes=1))
    assert sent == []
    s, sent, _ = step(s, "OK", now + timedelta(minutes=2))
    assert sent == [("change", "OK")], "une alerte annoncée annonce son retour"


def test_never_waits(world):
    assert step({}, "ALERT", T0, m={**MON, "priority": 1})[1] == [("change", "ALERT")]
    assert step({}, "ALERT", T0, minutes=0)[1] == [("change", "ALERT")]
    assert step({}, "WARN", T0)[1] == [("change", "WARN")]
    warned = {G1: ev.PrevState("WARN", 1.0, T0, T0, T0)}
    assert step(warned, "ALERT", T0)[1] == [("change", "ALERT")], "avertissement déjà annoncé : la suite l'est aussi"
    assert world["asked"] == 0
    world["can"] = False
    assert step({}, "ALERT", T0)[1] == [("change", "ALERT")] and world["asked"] == 1


def test_other_ways_out(world):
    s, _, _ = step({}, "ALERT", T0)
    later = T0 + timedelta(minutes=2)
    new, sent, _ = step(s, "WARN", later)
    assert sent == [("change", "WARN")] and new[G1].held_until is None
    new, sent, _ = step(s, "ALERT", later, suppress={G1: ev.DOWNTIME})
    assert sent == [] and new[G1].held_until is None
    assert step(new, "ALERT", later + timedelta(minutes=1))[1] == [("suppression_end", "ALERT")], "fin de maintenance"
    acked = {G1: ev.PrevState("ALERT", 1.0, T0, T0, None, acked=True, held_until=T0 + timedelta(minutes=20))}
    assert step(acked, "ALERT", later)[1] == [], "quelqu'un l'a déjà prise"
    new, sent, _ = step(s, "ALERT", later, m={**MON, "muted_until": later + timedelta(hours=1)}, minutes=0)
    assert sent == [] and new[G1].held_until is None


@pytest.mark.parametrize("minutes_later,kept", [(5, True), (12, False)])
def test_a_silent_machine_releases_its_alert(world, minutes_later, kept):
    """Machine muette pendant l'attente (aucune mesure, puis groupe oublié) : l'alerte est annoncée, une fois."""
    s, _, _ = step({}, "ALERT", T0)
    now = T0 + timedelta(minutes=minutes_later)
    new, sent, p = step(s, None, now)
    assert sent == [("released", "ALERT")]
    if not kept:
        assert p.deletes == [G1]
        return
    assert new[G1].held_until is None and new[G1].last_notified == now and new[G1].last_eval == T0
    assert step(new, None, now + timedelta(minutes=1))[1] == [], "une seule fois"
    s2, sent, _ = step(s, None, now, suppress={G1: ev.DOWNTIME})
    assert sent == [], "maintenance posée entre-temps"


def test_several_failures_at_once_are_all_told(world):
    g2 = G1.replace("diag", "autre")
    p = ev.plan({}, {G1: ("ALERT", 1.0), g2: ("ALERT", 1.0)}, T0, 600, False, 0, False)
    assert run(H.retain(None, None, MON, {}, p, T0, 20)) == {} and all(t[4] for t in p.transitions)
    s, _, _ = step({}, "ALERT", T0)
    p = ev.plan(s, {G1: ("ALERT", 1.0), g2: ("ALERT", 1.0)}, T0, 600, False, 0, False)
    assert run(H.retain(None, None, MON, s, p, T0, 20)) == {}, "la première attend encore, la seconde part"
    assert p.transitions == [(g2, "OK", "ALERT", 1.0, True)] and world["asked"] == 1


def test_an_error_anywhere_releases_everything(world, monkeypatch):
    s, _, _ = step({}, "ALERT", T0)

    async def boom(*a):
        raise RuntimeError("imprévu")
    monkeypatch.setattr(H, "_given_up", boom)
    new, sent, p = step(s, "ALERT", T0 + timedelta(minutes=1))
    assert sent == [("released", "ALERT")] and new[G1].held_until is None and len(p.upserts) == 1
    monkeypatch.setattr(H, "_can_wait", boom)
    assert step({}, "ALERT", T0)[1] == [("change", "ALERT")]


def test_errors_never_keep_an_alert_silent(monkeypatch):
    async def boom(*a):
        raise RuntimeError("accord illisible")
    monkeypatch.setattr(G, "possible", boom)
    conn = Conn(DB(lambda s, p: boom_rows()))

    def boom_rows():
        raise RuntimeError("requête refusée")
    assert run(H._can_wait(conn, None, MON, G1, T0)) is False
    assert run(H._given_up(conn, MON, G1, T0)) is True
    assert run(H.orgs(conn)) == {}


@pytest.mark.parametrize("row,expected", [
    (None, False), ({"status": "running"}, False), ({"status": "running", "n": 2}, True), ({"status": "queued"}, False), ({"status": "failed"}, True),
    ({"status": "done", "action_id": None}, True),
    ({"status": "done", "action_id": 3, "action_status": "approved"}, False),
    ({"status": "done", "action_id": 3, "action_status": "succeeded", "outcome": "cleared"}, False),
    ({"status": "done", "action_id": 3, "action_status": "succeeded", "outcome": "unsolved"}, True),
    ({"status": "done", "action_id": 3, "action_status": "refused_by_agent"}, True),
    ({"status": "done", "action_id": 3, "action_status": "expired"}, True),
    ({"status": "done", "action_id": 3, "action_status": "succeeded", "group_key": "host:app-02,unit:x.service"}, True)])
def test_when_the_agent_hands_over(row, expected):
    full = row and {"group_key": G1, "n": 1, "action_id": None, "outcome": None, "action_status": None, **row}
    assert run(H._given_up(Conn(DB(lambda s, p: [full] if full else [])), MON, G1, T0)) is expected


def test_the_delay_is_set_by_an_administrator(mk, monkeypatch):
    sid, row = "o" * 43, {"mode": "act", "lang": "fr", "updated_at": None, "breaker_at": None, "hold_minutes": 20}

    def respond(s, p):
        if "FROM sessions s JOIN users u" in s:
            return [{"id": sid, "user_id": 1, "org_id": 1, "expires_at": datetime.now(timezone.utc) + timedelta(hours=1),
                     "email": "a@example.org", "name": "Alice", "role": "owner"}]
        return [row] if "FROM oncall_settings" in s else None
    c = mk(respond)
    who = {"Origin": "https://hypha.s33d.fr", "Cookie": f"__Host-hypha_session={sid}"}
    put = lambda body: c.put("/api/v1/oncall", json=body, headers=who)  # noqa: E731
    for bad in (-1, 61, "20", True, 2.5):
        assert put({"mode": "off", "hold_minutes": bad}).status_code == 400, bad
    assert put({"mode": "off", "hold_minutes": 0}).status_code == 200
    assert put({"mode": "off"}).status_code == 200
    assert [p[3] for p in c.db.params_of("INSERT INTO oncall_settings")] == [0, 20], "sans délai donné, l'ancien reste"
    assert c.put("/api/v1/oncall", json={"mode": "off"}, headers=OWNER).status_code == 403
