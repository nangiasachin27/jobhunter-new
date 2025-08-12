JOB HUNTER - Raspberry Pi (Multi-Portal Ready)
==============================================
Overview
--------
Lightweight, modular job-hunter designed to run on a Raspberry Pi. Starts with a Seek portal plugin, includes a LinkedIn placeholder, resume parser, email alerting via Gmail (App Password), SQLite storage, TF-IDF matcher and configurable scheduler.

Quick Start
-----------
1. Unzip on your Raspberry Pi:
   unzip job_hunter_pi_multi.zip -d job_hunter
2. Create a Python venv and install deps:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
3. Edit config.yaml (especially email.address and email.app_password).
4. Place your resume as plain text in resumes/resume.txt (or update config to point to your file).
5. Test email:
   python main.py --test-email
6. Test a single run:
   python main.py --once
7. Run continuously (recommended via systemd; sample service file included):
   sudo cp systemd/job_hunter.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now job_hunter
Files
-----
- main.py                : orchestrator + scheduler CLI
- config.yaml            : user settings (scheduler interval, keywords, portals, email)
- requirements.txt       : Python dependencies
- portals/base_portal.py : portal interface
- portals/seek.py        : Seek portal implementation
- portals/linkedin.py    : LinkedIn placeholder (to implement later)
- parsers/resume_parser.py : simple resume parser (text)
- matcher.py             : TF-IDF matcher
- alerts/email_alert.py  : Gmail SMTP email notifier
- storage/storage.py     : SQLite storage to avoid duplicates
- systemd/job_hunter.service : example systemd service
Security notes
--------------
- Do NOT commit config.yaml with real credentials.
- Use Gmail App Password (requires 2FA). Store it in config.yaml on the Pi (local only).
