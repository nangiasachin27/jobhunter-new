#!/usr/bin/env python3
import argparse, time, os, yaml
from datetime import datetime
from parsers.resume_parser import parse_resume_text
from storage.storage import Storage
from alerts.email_alert import EmailAlert
from matcher import match_jobs_tfidf
import importlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_config(path=os.path.join(BASE_DIR, 'config.yaml')):
    with open(path, 'r') as f:
        return yaml.safe_load(f)

def load_portal_module(name):
    module_name = f'portals.{name}'
    try:
        mod = importlib.import_module(module_name)
        return mod
    except Exception as e:
        print(f'[WARN] Could not load portal module {name}: {e}')
        return None

def run_check(config, resume_text):
    keywords = config['search'].get('keywords', [])
    location = config['search'].get('location', 'All-Australia')
    portals = config['search'].get('portals', ['seek'])
    max_pages = config['search'].get('max_pages_per_keyword', 1)

    storage = Storage(config['storage']['sqlite_db'])
    notifier = EmailAlert(config['email']) if config['email'].get('enabled', False) else None

    all_jobs = []
    for p in portals:
        mod = load_portal_module(p)
        if not mod:
            continue
        fetcher = mod.Portal(config)
        for kw in keywords:
            jobs = fetcher.fetch(kw, location=location, max_pages=max_pages)
            all_jobs.extend(jobs)

    # dedupe by id/link
    unique = {}
    for j in all_jobs:
        jid = str(j.get('id') or j.get('link'))
        unique[jid] = j
    jobs_list = list(unique.values())

    # filter unseen
    unseen = [j for j in jobs_list if not storage.seen(j)]
    if not unseen:
        print(f'[{datetime.utcnow()}] No unseen jobs found.')
        return

    # matching
    matches = match_jobs_tfidf(resume_text, unseen, threshold=config['matcher'].get('threshold', 0.6))
    if not matches:
        print(f'[{datetime.utcnow()}] No matches above threshold.')
        return

    # mark seen and notify
    body_lines = []
    for m in matches:
        storage.mark_seen(m)
        body_lines.append(f"[{m.get('match_score')}] {m.get('title')} - {m.get('company')} ({m.get('location')})\n{m.get('link')}")
    body = '\n\n'.join(body_lines)
    subject = f"New job matches: {len(matches)} found"
    if notifier:
        notifier.send(subject, body)
    print(f'[{datetime.utcnow()}] Notified {len(matches)} matches.')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', action='store_true', help='Run one check and exit')
    parser.add_argument('--test-email', action='store_true', help='Send a test email and exit')
    args = parser.parse_args()

    config = load_config()
    # ensure resume file exists
    resume_path = os.path.join(BASE_DIR, config['resume']['path'])
    if not os.path.exists(resume_path):
        print(f'Resume file not found at {resume_path}. Please add a plain-text resume there.')
        return
    with open(resume_path, 'r', encoding='utf-8') as f:
        resume_text = f.read()

    if args.test_email:
        if config['email'].get('enabled', False):
            notifier = EmailAlert(config['email'])
            notifier.send('Test email from Job Hunter', f'This is a test email from Job Hunter at {datetime.utcnow()}')
            print('Test email sent.')
        else:
            print('Emailing is disabled in config.')
        return

    if args.once:
        run_check(config, resume_text)
        return

    # scheduler loop
    interval = config['schedule'].get('interval_minutes', 60)
    print(f'Job Hunter started. Checking every {interval} minutes.')
    try:
        while True:
            run_check(config, resume_text)
            time.sleep(interval * 60)
    except KeyboardInterrupt:
        print('Stopping...')

if __name__ == '__main__':
    main()
