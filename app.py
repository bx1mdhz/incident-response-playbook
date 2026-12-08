#!/usr/bin/env python3
"""Incident Response Playbook App v1 — Flask web UI.

Defensive / legal only. Step-by-step checklists for handling security
incidents at a small company. Every action is logged with a timestamp.
No exploit code, no attack features.
"""
from flask import Flask, redirect, render_template, request, url_for

import db as dbmod
import playbooks

app = Flask(__name__)
app.secret_key = "incident-playbook-local-only-change-me"


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html", playbooks=playbooks.list_playbooks(),
        incidents=dbmod.list_incidents(), message=None)


@app.route("/start", methods=["POST"])
def start():
    playbook_id = request.form.get("playbook", "")
    title = request.form.get("title", "").strip()
    if not playbook_id or not title:
        return redirect(url_for("index"))
    try:
        incident_id = dbmod.start_incident(playbook_id, title)
    except ValueError as exc:
        return str(exc), 400
    return redirect(url_for("incident", incident_id=incident_id))


@app.route("/incident/<int:incident_id>", methods=["GET"])
def incident(incident_id):
    inc = dbmod.get_incident(incident_id)
    if not inc:
        return "Incident not found.", 404
    pb = playbooks.get_playbook(inc["playbook_id"])
    return render_template("incident.html", incident=inc, playbook=pb,
                           message=None)


@app.route("/incident/<int:incident_id>/tick/<step_id>", methods=["POST"])
def tick(incident_id, step_id):
    try:
        dbmod.tick_step(incident_id, step_id)
    except ValueError as exc:
        return str(exc), 400
    return redirect(url_for("incident", incident_id=incident_id))


@app.route("/incident/<int:incident_id>/assign", methods=["POST"])
def assign(incident_id):
    step_id = request.form.get("step_id", "")
    person = request.form.get("person", "").strip()
    if step_id and person:
        try:
            dbmod.assign_step(incident_id, step_id, person)
        except ValueError as exc:
            return str(exc), 400
    return redirect(url_for("incident", incident_id=incident_id))


@app.route("/incident/<int:incident_id>/note", methods=["POST"])
def note(incident_id):
    text = request.form.get("text", "")
    if text.strip():
        try:
            dbmod.add_note(incident_id, text)
        except ValueError as exc:
            return str(exc), 400
    return redirect(url_for("incident", incident_id=incident_id))


@app.route("/incident/<int:incident_id>/status", methods=["POST"])
def status(incident_id):
    try:
        dbmod.set_status(incident_id, request.form.get("status", "open"))
    except ValueError as exc:
        return str(exc), 400
    return redirect(url_for("incident", incident_id=incident_id))


@app.route("/incident/<int:incident_id>/report", methods=["GET"])
def report(incident_id):
    inc = dbmod.get_incident(incident_id)
    if not inc:
        return "Incident not found.", 404
    md = dbmod.render_report_markdown(inc)
    return md, 200, {
        "Content-Type": "text/markdown; charset=utf-8",
        "Content-Disposition":
            f"attachment; filename=incident-report-{incident_id}.md",
    }


if __name__ == "__main__":
    print("Incident Response Playbook v1 — http://127.0.0.1:3131")
    print("Defensive use only: checklists for handling real incidents.")
    app.run(host="127.0.0.1", port=3131, debug=False)
