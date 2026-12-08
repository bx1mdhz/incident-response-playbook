"""Tests for the Incident Response Playbook App v1."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import db as dbmod  # noqa: E402
import playbooks  # noqa: E402


def test_four_playbooks_exist():
    pbs = playbooks.list_playbooks()
    assert {p["id"] for p in pbs} == {
        "hacked_facebook_page", "ransomware", "stolen_laptop", "phishing_click"}
    for pb in pbs:
        assert len(pb["steps"]) >= 6, f"{pb['id']} has too few steps"
        ids = [s["id"] for s in pb["steps"]]
        assert len(ids) == len(set(ids)), f"duplicate step ids in {pb['id']}"
        for s in pb["steps"]:
            assert s["title"] and s["detail"] and s["assignee"]


def test_start_incident_creates_checklist(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("ransomware", "Shop PC encrypted", path=db_path)
    inc = dbmod.get_incident(iid, path=db_path)
    assert inc["title"] == "Shop PC encrypted"
    assert inc["status"] == "open"
    assert len(inc["steps"]) == 9
    assert all(not s["done"] for s in inc["steps"])
    assert inc["log"][0]["kind"] == "start"


def test_start_unknown_playbook_raises(tmp_path):
    with pytest.raises(ValueError):
        dbmod.start_incident("alien_invasion", "x", path=tmp_path / "inc.db")


def test_tick_step_marks_done_and_logs(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("phishing_click", "Clicked bad link", path=db_path)
    assert dbmod.tick_step(iid, "stop", actor="Salma", path=db_path) is True
    inc = dbmod.get_incident(iid, path=db_path)
    step = next(s for s in inc["steps"] if s["step_id"] == "stop")
    assert step["done"] is True
    assert step["done_at"]
    assert any(e["kind"] == "step" and "stop" not in e["action"]
               or "Completed step" in e["action"] for e in inc["log"])
    # Ticking again reopens the step.
    assert dbmod.tick_step(iid, "stop", path=db_path) is False
    inc = dbmod.get_incident(iid, path=db_path)
    assert next(s for s in inc["steps"] if s["step_id"] == "stop")["done"] is False


def test_tick_unknown_step_raises(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("stolen_laptop", "Laptop gone", path=db_path)
    with pytest.raises(ValueError):
        dbmod.tick_step(iid, "nope", path=db_path)


def test_assign_and_note(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("hacked_facebook_page", "Page hacked", path=db_path)
    dbmod.assign_step(iid, "remove_attacker", "Kadim", path=db_path)
    dbmod.add_note(iid, "Called Meta support, case 12345.", actor="Kadim",
                   path=db_path)
    inc = dbmod.get_incident(iid, path=db_path)
    step = next(s for s in inc["steps"] if s["step_id"] == "remove_attacker")
    assert step["assignee"] == "Kadim"
    assert any(e["kind"] == "note" and "case 12345" in e["action"]
               for e in inc["log"])
    with pytest.raises(ValueError):
        dbmod.add_note(iid, "   ", path=db_path)
    with pytest.raises(ValueError):
        dbmod.assign_step(iid, "nope", "Kadim", path=db_path)


def test_status_flow(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("ransomware", "Ransom note", path=db_path)
    assert dbmod.set_status(iid, "contained", path=db_path) == 1
    assert dbmod.set_status(iid, "resolved", path=db_path) == 1
    assert dbmod.get_incident(iid, path=db_path)["status"] == "resolved"
    with pytest.raises(ValueError):
        dbmod.set_status(iid, "closed", path=db_path)
    assert dbmod.set_status(9999, "resolved", path=db_path) == 0


def test_list_incidents_counts_progress(tmp_path):
    db_path = tmp_path / "inc.db"
    a = dbmod.start_incident("phishing_click", "A", path=db_path)
    dbmod.start_incident("stolen_laptop", "B", path=db_path)
    dbmod.tick_step(a, "stop", path=db_path)
    incidents = dbmod.list_incidents(path=db_path)
    assert len(incidents) == 2
    first = next(i for i in incidents if i["id"] == a)
    assert first["done"] == 1
    assert first["total"] == 8
    assert len(dbmod.list_incidents(status="resolved", path=db_path)) == 0


def test_report_markdown(tmp_path):
    db_path = tmp_path / "inc.db"
    iid = dbmod.start_incident("hacked_facebook_page", "Page hacked",
                               path=db_path)
    dbmod.tick_step(iid, "confirm", path=db_path)
    dbmod.add_note(iid, "Attacker posted a fake giveaway.", path=db_path)
    inc = dbmod.get_incident(iid, path=db_path)
    md = dbmod.render_report_markdown(inc)
    assert "# Incident Report — Page hacked" in md
    assert "Hacked Facebook Page" in md
    assert "1/8 steps done" in md
    assert "- [x] **Confirm the hack**" in md
    assert "- [ ] **Secure your own Facebook account**" in md
    assert "fake giveaway" in md
    assert "## Timeline" in md


def test_flask_full_flow(tmp_path, monkeypatch):
    import app as appmod
    db_path = tmp_path / "web.db"
    monkeypatch.setattr(dbmod, "DB_PATH", db_path)
    appmod.app.config["TESTING"] = True
    client = appmod.app.test_client()

    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Incident Response Playbook" in resp.data
    assert b"Ransomware Infection" in resp.data

    resp = client.post("/start", data={
        "playbook": "ransomware", "title": "Shop PC encrypted"},
        follow_redirects=True)
    assert resp.status_code == 200
    assert b"Shop PC encrypted" in resp.data
    assert b"Disconnect the infected computer NOW" in resp.data

    resp = client.post("/incident/1/tick/isolate", follow_redirects=True)
    assert resp.status_code == 200
    assert "1/9 done".encode() in resp.data

    resp = client.post("/incident/1/note",
                       data={"text": "Photo of ransom note taken."},
                       follow_redirects=True)
    assert b"Photo of ransom note taken" in resp.data

    resp = client.post("/incident/1/assign",
                       data={"step_id": "rebuild", "person": "Kadim"},
                       follow_redirects=True)
    assert resp.status_code == 200

    resp = client.get("/incident/1/report")
    assert resp.status_code == 200
    assert b"# Incident Report" in resp.data
    assert b"Disconnect the infected computer NOW" in resp.data

    resp = client.get("/incident/999")
    assert resp.status_code == 404


def test_cli_list_and_report(tmp_path, monkeypatch, capsys):
    import incident_tool
    db_path = tmp_path / "cli.db"
    monkeypatch.setattr(dbmod, "DB_PATH", db_path)
    incident_tool.main(["list"])
    out = capsys.readouterr().out
    assert "ransomware" in out
    assert "phishing_click" in out
    incident_tool.main(["start", "stolen_laptop", "--title", "Laptop stolen"])
    out = capsys.readouterr().out
    assert "Incident #1 started" in out
    incident_tool.main(["report", "1"])
    out = capsys.readouterr().out
    assert "# Incident Report — Laptop stolen" in out
