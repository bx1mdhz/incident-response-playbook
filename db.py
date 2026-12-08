#!/usr/bin/env python3
"""SQLite store for Incident Response Playbook incidents."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import playbooks

DB_PATH = Path(__file__).parent / "incidents.db"


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def get_db(path=None):
    db_path = Path(path) if path else DB_PATH
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS incidents (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               playbook_id TEXT, title TEXT, status TEXT DEFAULT 'open',
               created_at TEXT)"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS incident_steps (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               incident_id INTEGER, step_id TEXT, title TEXT, detail TEXT,
               assignee TEXT, done INTEGER DEFAULT 0, done_at TEXT)"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS action_log (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               incident_id INTEGER, ts TEXT, kind TEXT, actor TEXT,
               action TEXT)"""
    )
    conn.commit()
    return conn


def start_incident(playbook_id, title, path=None):
    pb = playbooks.get_playbook(playbook_id)
    if not pb:
        raise ValueError(f"Unknown playbook: {playbook_id}")
    conn = get_db(path)
    cur = conn.execute(
        "INSERT INTO incidents (playbook_id, title, created_at)"
        " VALUES (?, ?, ?)", (playbook_id, title, _now()))
    incident_id = cur.lastrowid
    for step in pb["steps"]:
        conn.execute(
            "INSERT INTO incident_steps (incident_id, step_id, title, detail, assignee)"
            " VALUES (?, ?, ?, ?, ?)",
            (incident_id, step["id"], step["title"], step["detail"],
             step["assignee"]))
    _log(conn, incident_id, "start", "system",
         f"Incident started: {title} (playbook: {pb['title']})")
    conn.commit()
    conn.close()
    return incident_id


def _log(conn, incident_id, kind, actor, action):
    conn.execute(
        "INSERT INTO action_log (incident_id, ts, kind, actor, action)"
        " VALUES (?, ?, ?, ?, ?)",
        (incident_id, _now(), kind, actor, action))


def list_incidents(status=None, path=None):
    conn = get_db(path)
    q = ("SELECT i.id, i.playbook_id, i.title, i.status, i.created_at,"
         " (SELECT COUNT(*) FROM incident_steps s WHERE s.incident_id=i.id AND s.done=1),"
         " (SELECT COUNT(*) FROM incident_steps s WHERE s.incident_id=i.id)"
         " FROM incidents i WHERE 1=1")
    params = []
    if status:
        q += " AND i.status=?"
        params.append(status)
    q += " ORDER BY i.id DESC"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [{"id": r[0], "playbook_id": r[1], "title": r[2], "status": r[3],
             "created_at": r[4], "done": r[5], "total": r[6]} for r in rows]


def get_incident(incident_id, path=None):
    conn = get_db(path)
    row = conn.execute(
        "SELECT id, playbook_id, title, status, created_at FROM incidents"
        " WHERE id=?", (incident_id,)).fetchone()
    if not row:
        conn.close()
        return None
    incident = {"id": row[0], "playbook_id": row[1], "title": row[2],
                "status": row[3], "created_at": row[4]}
    steps = conn.execute(
        "SELECT id, step_id, title, detail, assignee, done, done_at"
        " FROM incident_steps WHERE incident_id=? ORDER BY id",
        (incident_id,)).fetchall()
    incident["steps"] = [
        {"id": s[0], "step_id": s[1], "title": s[2], "detail": s[3],
         "assignee": s[4], "done": bool(s[5]), "done_at": s[6]}
        for s in steps]
    log = conn.execute(
        "SELECT ts, kind, actor, action FROM action_log"
        " WHERE incident_id=? ORDER BY id", (incident_id,)).fetchall()
    incident["log"] = [{"ts": l[0], "kind": l[1], "actor": l[2],
                        "action": l[3]} for l in log]
    conn.close()
    return incident


def tick_step(incident_id, step_id, actor="user", path=None):
    conn = get_db(path)
    row = conn.execute(
        "SELECT id, title, done FROM incident_steps"
        " WHERE incident_id=? AND step_id=?", (incident_id, step_id)).fetchone()
    if not row:
        conn.close()
        raise ValueError(f"No step {step_id} in incident {incident_id}")
    new_done = 0 if row[2] else 1
    conn.execute(
        "UPDATE incident_steps SET done=?, done_at=? WHERE id=?",
        (new_done, _now() if new_done else None, row[0]))
    _log(conn, incident_id, "step", actor,
         f"{'Completed' if new_done else 'Reopened'} step: {row[1]}")
    conn.commit()
    conn.close()
    return bool(new_done)


def assign_step(incident_id, step_id, assignee, actor="user", path=None):
    conn = get_db(path)
    row = conn.execute(
        "SELECT id, title FROM incident_steps"
        " WHERE incident_id=? AND step_id=?", (incident_id, step_id)).fetchone()
    if not row:
        conn.close()
        raise ValueError(f"No step {step_id} in incident {incident_id}")
    conn.execute("UPDATE incident_steps SET assignee=? WHERE id=?",
                 (assignee, row[0]))
    _log(conn, incident_id, "assign", actor,
         f"Assigned step '{row[1]}' to {assignee}")
    conn.commit()
    conn.close()


def add_note(incident_id, text, actor="user", path=None):
    if not text.strip():
        raise ValueError("Note text is empty.")
    conn = get_db(path)
    if not conn.execute("SELECT id FROM incidents WHERE id=?",
                        (incident_id,)).fetchone():
        conn.close()
        raise ValueError(f"No incident {incident_id}")
    _log(conn, incident_id, "note", actor, text.strip())
    conn.commit()
    conn.close()


def set_status(incident_id, status, actor="user", path=None):
    if status not in ("open", "contained", "resolved"):
        raise ValueError(f"Unknown status: {status}")
    conn = get_db(path)
    cur = conn.execute("UPDATE incidents SET status=? WHERE id=?",
                       (status, incident_id))
    if cur.rowcount:
        _log(conn, incident_id, "status", actor,
             f"Status changed to {status}")
    conn.commit()
    conn.close()
    return cur.rowcount


def render_report_markdown(incident):
    pb = playbooks.get_playbook(incident["playbook_id"])
    done = sum(1 for s in incident["steps"] if s["done"])
    lines = [f"# Incident Report — {incident['title']}", "",
             f"- **Playbook:** {pb['title'] if pb else incident['playbook_id']}",
             f"- **Status:** {incident['status']}",
             f"- **Started:** {incident['created_at']}",
             f"- **Progress:** {done}/{len(incident['steps'])} steps done", "",
             "## Checklist", ""]
    for s in incident["steps"]:
        mark = "x" if s["done"] else " "
        extra = f" (done {s['done_at']})" if s["done"] else ""
        lines.append(f"- [{mark}] **{s['title']}** — assigned to {s['assignee']}{extra}")
        lines.append(f"  - {s['detail']}")
    lines += ["", "## Timeline", ""]
    for entry in incident["log"]:
        lines.append(f"- {entry['ts']} [{entry['kind']}] {entry['actor']}: {entry['action']}")
    lines += ["", "## Notes", ""]
    notes = [e for e in incident["log"] if e["kind"] == "note"]
    if notes:
        for n in notes:
            lines.append(f"- {n['ts']} {n['actor']}: {n['action']}")
    else:
        lines.append("- No notes recorded.")
    return "\n".join(lines) + "\n"
