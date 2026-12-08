#!/usr/bin/env python3
"""Incident Response Playbooks — step-by-step checklists (defensive only).

Four incident types. Each step is something a small company should DO
during an incident — no attack steps, no exploit code.
"""

PLAYBOOKS = {
    "hacked_facebook_page": {
        "id": "hacked_facebook_page",
        "title": "Hacked Facebook Page",
        "description": "Someone else took over the company Facebook Page "
                       "and is posting as the business.",
        "steps": [
            {"id": "confirm", "title": "Confirm the hack",
             "detail": "Check the Page from a second account: unknown posts, "
                       "changed admins, changed contact email.",
             "assignee": "Page admin"},
            {"id": "secure_account", "title": "Secure your own Facebook account",
             "detail": "Change your password, turn on two-factor authentication, "
                       "and check Settings > Security for unknown logins. Log out "
                       "all other sessions.",
             "assignee": "Page admin"},
            {"id": "remove_attacker", "title": "Remove the attacker as admin",
             "detail": "If you still have admin access: Page settings > Page "
                       "access > remove unknown people immediately.",
             "assignee": "Page admin"},
            {"id": "report", "title": "Report the hack to Meta",
             "detail": "Use facebook.com/hacked and Help Center > Report a "
                       "hacked Page. Save the case number.",
             "assignee": "Page admin"},
            {"id": "warn_customers", "title": "Warn customers on other channels",
             "detail": "Post on WhatsApp / Instagram / the website: do not click "
                       "links or send money to the hacked Page.",
             "assignee": "Manager"},
            {"id": "check_ads", "title": "Check Ads Manager and payments",
             "detail": "Look for unknown ad campaigns or added payment methods. "
                       "Pause ads if anything is unfamiliar.",
             "assignee": "Manager"},
            {"id": "restore", "title": "Restore the Page and review access",
             "detail": "Once Meta returns access: change the Page password, "
                       "re-add only trusted admins, enable two-factor for all.",
             "assignee": "Page admin"},
            {"id": "lessons", "title": "Write down what happened",
             "detail": "Note how the attacker got in (phishing? weak password?) "
                       "and what to change so it does not happen again.",
             "assignee": "Manager"},
        ],
    },
    "ransomware": {
        "id": "ransomware",
        "title": "Ransomware Infection",
        "description": "Files are encrypted and a ransom note appeared on a "
                       "company computer.",
        "steps": [
            {"id": "isolate", "title": "Disconnect the infected computer NOW",
             "detail": "Unplug the network cable and turn off Wi-Fi. Do NOT "
                       "shut the computer down yet — take a photo of the "
                       "ransom note screen first.",
             "assignee": "IT technician"},
            {"id": "alert", "title": "Alert everyone and stop the spread",
             "detail": "Tell all staff to stop opening email attachments. "
                       "Disconnect other computers from the shared drive if "
                       "files there look encrypted too.",
             "assignee": "Manager"},
            {"id": "identify", "title": "Identify the ransomware",
             "detail": "Note the ransom note file name and encrypted file "
                       "extension. Check id-ransomware (free, no upload of "
                       "sensitive files) only if you are sure it is safe.",
             "assignee": "IT technician"},
            {"id": "no_pay", "title": "Do NOT pay the ransom yet",
             "detail": "Paying does not guarantee your files back and marks "
                       "you as a payer. Decide with the manager first.",
             "assignee": "Manager"},
            {"id": "backups", "title": "Check clean backups",
             "detail": "Find the latest backup made BEFORE the infection. "
                       "Verify it is not encrypted before restoring anything.",
             "assignee": "IT technician"},
            {"id": "report_police", "title": "Report to the authorities",
             "detail": "File a report with the police cybercrime unit and "
                       "keep the reference number. In Morocco: BNPJ / DGSN.",
             "assignee": "Manager"},
            {"id": "rebuild", "title": "Wipe and rebuild the computer",
             "detail": "Format the infected computer and reinstall the OS "
                       "from a clean source. Restore data only from the "
                       "verified clean backup.",
             "assignee": "IT technician"},
            {"id": "passwords", "title": "Reset all passwords",
             "detail": "Reset passwords for email, shared drives and admin "
                       "accounts from a clean computer. Turn on MFA.",
             "assignee": "IT technician"},
            {"id": "lessons", "title": "Write down what happened",
             "detail": "How did it get in (email attachment? USB?)? What "
                       "changes now: backups, email filtering, training?",
             "assignee": "Manager"},
        ],
    },
    "stolen_laptop": {
        "id": "stolen_laptop",
        "title": "Stolen Laptop",
        "description": "A company laptop was stolen or lost.",
        "steps": [
            {"id": "confirm", "title": "Confirm it is really gone",
             "detail": "Check the office, the car, and ask colleagues. Note "
                       "the exact time and place it was last seen.",
             "assignee": "Owner"},
            {"id": "remote_lock", "title": "Lock / wipe it remotely if possible",
             "detail": "Use Find My Device (Microsoft / Apple / Google) to "
                       "lock it or erase it. Do this before changing passwords.",
             "assignee": "IT technician"},
            {"id": "passwords", "title": "Change passwords from another device",
             "detail": "Email, company drives, banking, social media — "
                       "anything that was logged in on the laptop. Start "
                       "with email, then the rest.",
             "assignee": "Owner"},
            {"id": "sessions", "title": "Revoke active sessions",
             "detail": "In Gmail / Microsoft / Facebook: sign out of all "
                       "other sessions so the thief is kicked out.",
             "assignee": "Owner"},
            {"id": "report_police", "title": "Report the theft to the police",
             "detail": "File a report with the laptop serial number and keep "
                       "the reference number for insurance.",
             "assignee": "Manager"},
            {"id": "notify", "title": "Tell the manager and IT",
             "detail": "List what was on the laptop: customer data? passwords "
                       "saved in the browser? company files?",
             "assignee": "Owner"},
            {"id": "insurance", "title": "Contact insurance if covered",
             "detail": "Send the police report and the purchase invoice to "
                       "the insurer.",
             "assignee": "Manager"},
            {"id": "replace", "title": "Set up a replacement securely",
             "detail": "Full-disk encryption on, strong password, MFA, and "
                       "automatic backups from day one.",
             "assignee": "IT technician"},
        ],
    },
    "phishing_click": {
        "id": "phishing_click",
        "title": "Phishing Link Clicked",
        "description": "Someone clicked a suspicious link or opened a "
                       "malicious attachment in an email.",
        "steps": [
            {"id": "stop", "title": "Stop and disconnect if something downloaded",
             "detail": "If a file downloaded or a login page opened, close it. "
                       "Disconnect from Wi-Fi if anything started installing.",
             "assignee": "Employee"},
            {"id": "no_password", "title": "Did you type a password? Change it NOW",
             "detail": "If you entered a password on the fake page, change "
                       "that password immediately from the real site — and "
                       "anywhere else you used the same password.",
             "assignee": "Employee"},
            {"id": "report_it", "title": "Tell IT / the manager",
             "detail": "Forward the email (as an attachment, do not just "
                       "forward the link) and say exactly what you clicked.",
             "assignee": "Employee"},
            {"id": "scan", "title": "Scan the computer",
             "detail": "Run a full scan with Windows Defender / the company "
                       "antivirus. Quarantine anything it finds.",
             "assignee": "IT technician"},
            {"id": "check_account", "title": "Check the account for misuse",
             "detail": "Look at sent emails, login history and connected "
                       "apps for anything you did not do.",
             "assignee": "Employee"},
            {"id": "block_sender", "title": "Block the sender and report the email",
             "detail": "Mark it as phishing in Gmail / Outlook so the filter "
                       "learns. Block the sender address.",
             "assignee": "IT technician"},
            {"id": "warn_team", "title": "Warn the rest of the team",
             "detail": "Share a screenshot of the email (without clicking "
                       "anything) so others do not fall for the same one.",
             "assignee": "Manager"},
            {"id": "lessons", "title": "Write down what happened",
             "detail": "What made the email look real? Add it to the next "
                       "security training.",
             "assignee": "Manager"},
        ],
    },
}


def get_playbook(playbook_id):
    """Return a playbook dict or None."""
    return PLAYBOOKS.get(playbook_id)


def list_playbooks():
    return list(PLAYBOOKS.values())


def get_step(playbook_id, step_id):
    pb = get_playbook(playbook_id)
    if not pb:
        return None
    return next((s for s in pb["steps"] if s["id"] == step_id), None)
