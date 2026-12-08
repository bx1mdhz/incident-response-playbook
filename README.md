# Incident Response Playbook App v1

Step-by-step checklists for handling security incidents at a small company.
Start an incident, tick off each step as it is done, assign tasks, add
notes — every action is logged with a timestamp — and download a final
incident report as Markdown.

> ⚠️ **Legal warning — read this first.**
> These checklists help a small company **respond to and recover from**
> security incidents. They contain no attack steps and no exploit code.
> If a crime happened, also report it to the police.

## The 4 playbooks

| Playbook | Steps | First thing to do |
|---|---|---|
| Hacked Facebook Page | 8 | Secure your own account, remove the attacker as admin |
| Ransomware Infection | 9 | Disconnect the infected computer NOW, do not pay yet |
| Stolen Laptop | 8 | Lock / wipe remotely, change passwords from another device |
| Phishing Link Clicked | 8 | Change any typed password immediately, tell IT |

## Run it

```bash
cd incident-response-playbook
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:3131
```

Pick a playbook, give the incident a title, then work through the
checklist: mark steps done, assign steps to people, add notes. The
timeline records everything with timestamps. Download the Markdown
report when the incident is resolved.

## CLI

```bash
python incident_tool.py list
python incident_tool.py start ransomware --title "Shop PC encrypted"
python incident_tool.py steps 1
python incident_tool.py tick 1 isolate
python incident_tool.py assign 1 rebuild Kadim
python incident_tool.py note 1 --text "Photo of ransom note taken."
python incident_tool.py status 1 contained
python incident_tool.py report 1 --output incident-report-1.md
```

## Files

| File | What it does |
|---|---|
| `app.py` | Flask web UI (start incident, checklist, notes, report) |
| `incident_tool.py` | Command-line interface |
| `playbooks.py` | The 4 playbook checklists |
| `db.py` | SQLite incidents / steps / action log (`incidents.db`) + Markdown report |
| `templates/`, `static/` | Web UI |
| `tests/test_playbook.py` | Unit tests (pytest) |

## Test it

```bash
pip install pytest
pytest -q
```

## License

MIT — Mohamed Kadim, 2026. Defensive use only.

---

![Signature — KADIM Mohamed](static/signature.svg)

**BY: KADIM Mohamed**
