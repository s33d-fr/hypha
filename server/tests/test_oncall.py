"""Agent d'astreinte (contrat § 55) : boucle d'enquête, appel du modèle, routes et droits. Aucun réseau, aucune base."""
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from fausse_base import MEMBER, OWNER, mk, run  # noqa: F401

from hypha.oncall import loop, tools
from hypha.oncall.llm import Model, ModelError
from hypha.oncall.service import Agent

NOW = datetime(2026, 12, 16, 5, 0, tzinfo=timezone.utc)
VERDICT = {"cause": "le jail apache-auth n'a aucun journal", "preuves": ["ligne lue"], "geste": "corriger_reglage",
           "cible": "app-01", "detail": "couper le jail", "confiance": "moyenne", "preuve_manquante": ""}


def step(lecture, texte="", hote="", minutes=60, constat="note"):
    return {"constat": constat, "lecture": lecture, "hote": hote, "texte": texte, "minutes": minutes}


class Fake:
    """Modèle simulé : rend les réponses prévues et garde les messages reçus."""
    def __init__(self, *answers):
        self.answers, self.seen = list(answers), []

    async def ask(self, messages, name, schema, max_tokens=3500):
        self.seen.append((name, messages))
        a = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        return a() if callable(a) else dict(a)


def enquete(model, read=None):
    kept = []

    async def default_read(s):
        return f"résultat {s['texte']}"

    async def on_step(n, s, text):
        kept.append((n, s["lecture"], text))
    return run(loop.investigate(model, "ALERTE", "fr", read or default_read, on_step)), kept


def test_investigation_stops_when_the_model_concludes():
    m = Fake(step("unite", "fail2ban"), step("conclure"), VERDICT)
    verdict, kept = enquete(m)
    assert verdict["geste"] == "corriger_reglage" and [k[1] for k in kept] == ["unite"]
    assert [n for n, _ in m.seen] == ["etape", "etape", "conclusion"]


def test_investigation_is_bounded_and_repeated_reads_are_not_replayed():
    reads = []

    async def read(s):
        reads.append(s["texte"])
        return "ligne"
    m = Fake(step("journaux", "x"))
    m.answers = [step("journaux", "x")] * loop.MAX_READS + [VERDICT]
    verdict, kept = enquete(m, read)
    assert len(kept) == loop.MAX_READS and reads == ["x"], "la même lecture n'est faite qu'une fois"
    assert verdict["confiance"] == "moyenne"


def test_old_results_leave_the_context_but_notes_stay():
    async def read(s):
        return s["texte"] * 3600
    m = Fake(step("journaux"))
    m.answers = [step("journaux", c, constat=f"constat {c}") for c in "abcdefghij"] + [VERDICT]
    enquete(m, read)
    for _, messages in m.seen:
        assert sum(len(x["content"]) for x in messages) < loop.MAX_CONTEXT + 8000
    assert "constat a" in json.dumps(m.seen[-1][1], ensure_ascii=False)


def test_unknown_gesture_is_handed_over():
    verdict, _ = enquete(Fake(step("conclure"), {**VERDICT, "geste": "rm -rf /"}))
    assert verdict["geste"] == "transmettre"


def _model(handler):
    return Model("http://llm", "m", transport=httpx.MockTransport(handler))


def _reply(content, status=200):
    return httpx.Response(status, json={"choices": [{"message": {"content": content}}], "usage": {"total_tokens": 7}})


def test_model_retries_an_unreadable_answer_then_gives_up():
    calls = []

    def handler(request):
        body = json.loads(request.content)
        calls.append(body)
        return _reply("pas du JSON") if len(calls) == 1 else _reply(json.dumps(VERDICT))
    m = _model(handler)
    assert run(m.ask([], "conclusion", loop.VERDICT_SCHEMA))["geste"] == "corriger_reglage"
    assert m.tokens == 14 - 7 and calls[0]["response_format"]["type"] == "json_schema"
    with pytest.raises(ModelError):
        run(_model(lambda r: _reply("{}")).ask([], "conclusion", loop.VERDICT_SCHEMA))
    refused = []
    with pytest.raises(ModelError, match="400"):
        run(_model(lambda r: refused.append(1) or httpx.Response(400)).ask([], "x", loop.VERDICT_SCHEMA))
    assert len(refused) == 1, "un refus du serveur ne se rejoue pas"


def test_repeated_lines_are_counted_and_the_text_is_bounded():
    rows = [{"ts": NOW - timedelta(seconds=i), "hostname": "app-01", "service": "x", "status": "error",
             "message": f"échec numéro {i}"} for i in range(50)]
    text = tools.group_lines(rows)
    assert text.count("\n") == 0 and " x50 " in text
    assert tools.group_lines([]) == "aucune ligne"
    assert tools.patterns("50%| |a_b") == ["%50\\%%", "%a\\_b%"]


def test_reads_carry_the_organisation_and_the_alert_time(mk):
    c = mk(lambda s, p: [])
    r = tools.Reader(1, {"id": 10, "hostname": "app-01"}, NOW)

    async def go():
        async with c.db.reader() as conn:
            for tool in loop.READS:
                if tool != "conclure":
                    for text in ("", "nginx|php"):
                        assert isinstance(await r.read(conn, tool, "", text, 99999), str)
            assert await r.read(conn, "effacer", "", "", 1) == "lecture inconnue"
            assert "inconnue" in await r.read(conn, "journaux", "autre", "", 10)
    run(go())
    for _, sql, params in [e for e in c.db.log if e[0] == "SQL"]:
        assert sql.split()[0] == "SELECT" and "org_id = %s" in sql, sql
        if " ts <= %s" in sql:
            assert NOW in params, sql


def test_verdict_is_written_and_never_touches_the_alert(mk):
    def respond(s, p):
        if "FROM monitors WHERE" in s:
            return [{"name": "Unité systemd", "query": {}, "thresholds": {}}]
        return None
    c = mk(respond)
    answers = [step("journaux", "fail2ban"), step("conclure"), VERDICT]

    def handler(request):
        return _reply(json.dumps(answers.pop(0)))
    from hypha.runtime import rt
    s = replace(rt().settings, oncall_llm_url="http://llm", oncall_llm_model="m")
    agent = Agent(c.db, s, transport=httpx.MockTransport(handler))
    run(agent.run({"id": 5, "org_id": 1, "monitor_id": 6, "group_key": "host:app-01", "groups": ["host:app-01"],
                   "host_id": None, "alert_ts": NOW, "attempts": 1}))
    done = c.db.params_of("UPDATE oncall_runs SET status = 'done'")
    assert done and done[0][2] == "corriger_reglage" and len(c.db.params_of("INSERT INTO oncall_steps")) == 1
    for sql in c.db.sqls():
        assert not any(w in sql for w in ("UPDATE monitor_states", "INSERT INTO agent_actions", "UPDATE agent_actions",
                                          "INSERT INTO alert_events")), sql


def test_a_silent_model_fails_the_run_after_two_attempts(mk):
    c = mk(lambda s, p: None)
    from hypha.runtime import rt
    s = replace(rt().settings, oncall_llm_url="http://llm", oncall_llm_model="m")
    agent = Agent(c.db, s, transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    base = {"id": 5, "org_id": 1, "monitor_id": 6, "group_key": "*", "groups": ["*"], "host_id": None, "alert_ts": NOW}
    run(agent.run({**base, "attempts": 1}))
    run(agent.run({**base, "attempts": 2}))
    assert [p[0] for p in c.db.params_of("UPDATE oncall_runs SET status = %s")] == ["queued", "failed"]


def test_mode_is_set_by_an_admin_in_session_only(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_ONCALL_LLM_URL", "http://llm/v1")
    monkeypatch.setenv("HYPHA_ONCALL_LLM_MODEL", "m")
    c = mk()
    assert c.put("/api/v1/oncall", json={"mode": "observe"}, headers=OWNER).status_code == 403, "clé d'application refusée"
    assert c.put("/api/v1/oncall", json={"mode": "observe"}, headers=MEMBER).status_code == 403
    assert not c.db.params_of("INSERT INTO oncall_settings")
    out = c.get("/api/v1/oncall", headers=MEMBER).json()
    data = out.get("data", out)
    assert data["mode"] == "off" and data["available"] is True


def test_review_needs_a_finished_run_of_the_organisation(mk):
    rows = {7: {"id": 7, "status": "done", "review": None}, 8: {"id": 8, "status": "running", "review": None}}

    def respond(s, p):
        if "FROM oncall_runs r JOIN" in s:
            assert p[0] == 1
            return [rows[p[1]]] if p[1] in rows else []
        return None
    c = mk(respond)
    assert c.post("/api/v1/oncall/runs/9/review", json={"review": "right"}, headers=MEMBER).status_code == 404
    assert c.post("/api/v1/oncall/runs/8/review", json={"review": "right"}, headers=MEMBER).status_code == 409
    assert c.post("/api/v1/oncall/runs/7/review", json={"review": "oui"}, headers=MEMBER).status_code == 400
    assert c.post("/api/v1/oncall/runs/7/review", json={"review": "wrong", "note": "n"}, headers=MEMBER).status_code == 200
    assert c.db.params_of("UPDATE oncall_runs SET review")[0][:2] == ("wrong", "n")


def test_only_the_admitted_organisations_can_open_the_agent(mk, monkeypatch):
    monkeypatch.setenv("HYPHA_ONCALL_LLM_URL", "http://llm")
    monkeypatch.setenv("HYPHA_ONCALL_LLM_MODEL", "m")
    monkeypatch.setenv("HYPHA_ONCALL_ORGS", "7, 9")
    c = mk()
    out = c.get("/api/v1/oncall", headers=MEMBER).json()
    data = out.get("data", out)
    assert data["available"] is False and data["model"] is None
    from hypha.runtime import rt
    s = rt().settings
    assert s.oncall_open(9) and not s.oncall_open(1) and replace(s, oncall_orgs=()).oncall_open(1)
