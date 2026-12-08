#!/usr/bin/env python3
"""Incident Response Playbook — command-line interface (defensive only)."""
import argparse
import sys
from pathlib import Path

import db as dbmod
import playbooks


def cmd_list(_args):
    for pb in playbooks.list_playbooks():
        print(f"{pb['id']:22} {pb['title']} ({len(pb['steps'])} steps)")
        print(f"{'':22} {pb['description']}")


def cmd_start(args):
    incident_id = dbmod.start_incident(args.playbook, args.title)
    pb = playbooks.get_playbook(args.playbook)
    print(f"Incident #{incident_id} started: {args.title}")
    print(f"Playbook: {pb['title']} — {len(pb['steps'])} steps")


def cmd_incidents(args):
    incidents = dbmod.list_incidents(status=args.status)
    if not incidents:
        print("No incidents.")
        return
    for i in incidents:
        print(f"[{i['id']}] {i['status']:10} {i['title']} "
              f"({i['done']}/{i['total']} steps) — {i['created_at']}")


def cmd_steps(args):
    inc = dbmod.get_incident(args.id)
    if not inc:
        print(f"No incident {args.id}.")
        return
    print(f"Incident #{inc['id']}: {inc['title']} [{inc['status']}]")
    for s in inc["steps"]:
        mark = "x" if s["done"] else " "
        print(f"  [{mark}] {s['step_id']:15} {s['title']} (assigned: {s['assignee']})")


def cmd_tick(args):
    done = dbmod.tick_step(args.id, args.step, actor=args.by)
    print(f"Step {args.step} marked {'done' if done else 'not done'}.")


def cmd_assign(args):
    dbmod.assign_step(args.id, args.step, args.person, actor=args.by)
    print(f"Step {args.step} assigned to {args.person}.")


def cmd_note(args):
    dbmod.add_note(args.id, args.text, actor=args.by)
    print("Note added.")


def cmd_status(args):
    n = dbmod.set_status(args.id, args.status)
    print("Status updated." if n else f"No incident {args.id}.")


def cmd_report(args):
    inc = dbmod.get_incident(args.id)
    if not inc:
        print(f"No incident {args.id}.")
        return
    md = dbmod.render_report_markdown(inc)
    if args.output:
        Path(args.output).write_text(md, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(md)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Incident Response Playbook")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="List the 4 playbooks")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("start", help="Start a new incident")
    p.add_argument("playbook", choices=list(playbooks.PLAYBOOKS))
    p.add_argument("--title", required=True)
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("incidents", help="List incidents")
    p.add_argument("--status", choices=["open", "contained", "resolved"])
    p.set_defaults(func=cmd_incidents)

    p = sub.add_parser("steps", help="Show an incident's checklist")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_steps)

    p = sub.add_parser("tick", help="Tick/untick a checklist step")
    p.add_argument("id", type=int)
    p.add_argument("step")
    p.add_argument("--by", default="user")
    p.set_defaults(func=cmd_tick)

    p = sub.add_parser("assign", help="Assign a step to someone")
    p.add_argument("id", type=int)
    p.add_argument("step")
    p.add_argument("person")
    p.add_argument("--by", default="user")
    p.set_defaults(func=cmd_assign)

    p = sub.add_parser("note", help="Add a note to the timeline")
    p.add_argument("id", type=int)
    p.add_argument("--text", required=True)
    p.add_argument("--by", default="user")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("status", help="Change incident status")
    p.add_argument("id", type=int)
    p.add_argument("status", choices=["open", "contained", "resolved"])
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("report", help="Markdown incident report")
    p.add_argument("id", type=int)
    p.add_argument("--output")
    p.set_defaults(func=cmd_report)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
