import sqlite3, os

class Storage:
    def __init__(self, db_path='storage/jobs.db'):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path) or '.', exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._ensure_table()

    def _ensure_table(self):
        cur = self.conn.cursor()
        # Create table with expiry_date column if not exists
        cur.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                title TEXT,
                company TEXT,
                location TEXT,
                link TEXT,
                expiry_date TEXT,
                date_added TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Add expiry_date column if table already exists but missing it
        cur.execute("PRAGMA table_info(jobs)")
        columns = [col[1] for col in cur.fetchall()]
        if 'expiry_date' not in columns:
            cur.execute("ALTER TABLE jobs ADD COLUMN expiry_date TEXT")
        self.conn.commit()

    def seen(self, job):
        jid = str(job.get('id') or job.get('link'))
        cur = self.conn.cursor()
        cur.execute('SELECT 1 FROM jobs WHERE id=?', (jid,))
        return cur.fetchone() is not None

    def mark_seen(self, job):
        jid = str(job.get('id') or job.get('link'))
        expiry_date = job.get('expiry_date')  # New field
        cur = self.conn.cursor()
        cur.execute('''
            INSERT OR IGNORE INTO jobs 
            (id, title, company, location, link, expiry_date) 
            VALUES (?,?,?,?,?,?)
        ''', (jid, job.get('title'), job.get('company'), job.get('location'), job.get('link'), expiry_date))
        self.conn.commit()
