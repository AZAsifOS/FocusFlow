import sqlite3
from pathlib import Path
from datetime import date, datetime

DB_PATH = Path(__file__).resolve().parent / "focusflow.db"

class Database:
    def __init__(self, path=DB_PATH):
        self.path = Path(path)
        self._create_tables()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_tables(self):
        with self.connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                description TEXT DEFAULT '', due_date TEXT DEFAULT '',
                priority TEXT DEFAULT 'Medium', completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL, completed_at TEXT DEFAULT '')""")
            task_columns = {row['name'] for row in con.execute('PRAGMA table_info(tasks)')}
            if 'completed_at' not in task_columns:
                con.execute("ALTER TABLE tasks ADD COLUMN completed_at TEXT DEFAULT ''")
            con.execute("""CREATE TABLE IF NOT EXISTS notes(
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                content TEXT DEFAULT '', updated_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS focus_sessions(
                id INTEGER PRIMARY KEY AUTOINCREMENT, minutes INTEGER NOT NULL,
                session_date TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS calendar_events(
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                event_date TEXT NOT NULL, event_time TEXT DEFAULT '', notes TEXT DEFAULT '')""")
            con.execute("""CREATE TABLE IF NOT EXISTS app_settings(
                setting_key TEXT PRIMARY KEY, setting_value TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS timer_state(
                id INTEGER PRIMARY KEY CHECK(id=1), mode TEXT NOT NULL,
                remaining INTEGER NOT NULL, running INTEGER NOT NULL,
                end_at TEXT DEFAULT '')""")

    def add_task(self, title, description="", due_date="", priority="Medium"):
        with self.connect() as con:
            con.execute("INSERT INTO tasks(title,description,due_date,priority,created_at) VALUES(?,?,?,?,?)",
                        (title, description, due_date, priority, date.today().isoformat()))

    def get_tasks(self, search=""):
        with self.connect() as con:
            return con.execute("SELECT * FROM tasks WHERE title LIKE ? OR description LIKE ? ORDER BY completed, id DESC",
                               (f"%{search}%", f"%{search}%")).fetchall()

    def update_task(self, task_id, title, description, due_date, priority):
        with self.connect() as con:
            con.execute("UPDATE tasks SET title=?,description=?,due_date=?,priority=? WHERE id=?",
                        (title, description, due_date, priority, task_id))

    def toggle_task(self, task_id, completed):
        stamp = datetime.now().isoformat(timespec="seconds") if completed else ""
        with self.connect() as con:
            con.execute("UPDATE tasks SET completed=?, completed_at=? WHERE id=?", (int(completed), stamp, task_id))

    def delete_task(self, task_id):
        with self.connect() as con:
            con.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    def add_note(self, title, content):
        with self.connect() as con:
            con.execute("INSERT INTO notes(title,content,updated_at) VALUES(?,?,?)", (title, content, date.today().isoformat()))

    def update_note(self, note_id, title, content):
        with self.connect() as con:
            con.execute("UPDATE notes SET title=?,content=?,updated_at=? WHERE id=?", (title, content, date.today().isoformat(), note_id))

    def get_notes(self, search=""):
        with self.connect() as con:
            return con.execute("SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY id DESC", (f"%{search}%", f"%{search}%")).fetchall()

    def delete_note(self, note_id):
        with self.connect() as con:
            con.execute("DELETE FROM notes WHERE id=?", (note_id,))

    def add_focus_session(self, minutes):
        with self.connect() as con:
            con.execute("INSERT INTO focus_sessions(minutes,session_date) VALUES(?,?)", (minutes, date.today().isoformat()))

    def get_setting(self, key, default=""):
        with self.connect() as con:
            row = con.execute("SELECT setting_value FROM app_settings WHERE setting_key=?", (key,)).fetchone()
            return row[0] if row else default

    def set_setting(self, key, value):
        with self.connect() as con:
            con.execute("INSERT OR REPLACE INTO app_settings(setting_key,setting_value) VALUES(?,?)", (key, str(value)))

    def save_timer_state(self, mode, remaining, running=False, end_at=""):
        with self.connect() as con:
            con.execute("INSERT OR REPLACE INTO timer_state(id,mode,remaining,running,end_at) VALUES(1,?,?,?,?)",
                        (mode, int(remaining), int(running), end_at))

    def get_timer_state(self):
        with self.connect() as con:
            return con.execute("SELECT * FROM timer_state WHERE id=1").fetchone()

    def clear_timer_state(self):
        with self.connect() as con:
            con.execute("DELETE FROM timer_state WHERE id=1")

    def add_event(self, title, event_date, event_time="", notes=""):
        with self.connect() as con:
            con.execute("INSERT INTO calendar_events(title,event_date,event_time,notes) VALUES(?,?,?,?)", (title,event_date,event_time,notes))

    def update_event(self, event_id, title, event_date, event_time="", notes=""):
        with self.connect() as con:
            con.execute("UPDATE calendar_events SET title=?,event_date=?,event_time=?,notes=? WHERE id=?", (title,event_date,event_time,notes,event_id))

    def delete_event(self, event_id):
        with self.connect() as con:
            con.execute("DELETE FROM calendar_events WHERE id=?", (event_id,))

    def events_by_date(self, day):
        with self.connect() as con:
            return con.execute("SELECT * FROM calendar_events WHERE event_date=? ORDER BY event_time,id", (day,)).fetchall()

    def summary(self):
        with self.connect() as con:
            total = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
            done = con.execute("SELECT COUNT(*) FROM tasks WHERE completed=1").fetchone()[0]
            focus = con.execute("SELECT COALESCE(SUM(minutes),0) FROM focus_sessions WHERE session_date=?", (date.today().isoformat(),)).fetchone()[0]
            return total, done, total-done, focus

    def weekly_focus(self):
        with self.connect() as con:
            return con.execute("SELECT session_date,SUM(minutes) AS minutes FROM focus_sessions WHERE session_date>=date('now','-6 days') GROUP BY session_date ORDER BY session_date").fetchall()

    def monthly_analytics(self, year, month):
        start = f"{year:04d}-{month:02d}-01"
        with self.connect() as con:
            month_key = f"{year:04d}-{month:02d}"
            tasks = con.execute("SELECT COUNT(*) total FROM tasks WHERE substr(created_at,1,7)=?", (month_key,)).fetchone()
            # Count tasks actually completed during this month, regardless of creation date.
            done = con.execute("SELECT COUNT(*) FROM tasks WHERE completed=1 AND substr(completed_at,1,7)=?", (month_key,)).fetchone()[0]
            focus = con.execute("SELECT COALESCE(SUM(minutes),0) FROM focus_sessions WHERE substr(session_date,1,7)=?", (f"{year:04d}-{month:02d}",)).fetchone()[0]
            days = con.execute("SELECT session_date,SUM(minutes) minutes FROM focus_sessions WHERE substr(session_date,1,7)=? GROUP BY session_date ORDER BY session_date", (f"{year:04d}-{month:02d}",)).fetchall()
            return int(tasks['total'] or 0), int(done or 0), int(focus), days

    def tasks_by_date(self, day):
        with self.connect() as con:
            return con.execute("SELECT * FROM tasks WHERE due_date=? ORDER BY completed,id", (day,)).fetchall()

    def backup_to(self, destination):
        destination = Path(destination).resolve()
        if destination == self.path.resolve():
            raise ValueError("Backup destination cannot be the active database file.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as source, sqlite3.connect(destination) as target:
            source.backup(target)
        return destination

    def restore_from(self, source_path):
        source_path = Path(source_path)
        if not source_path.is_file():
            raise FileNotFoundError(source_path)
        if source_path.resolve() == self.path.resolve():
            raise ValueError("Choose a separate backup file, not the active database.")
        # Validate the selected file before replacing the live database.
        with sqlite3.connect(source_path) as source:
            result = source.execute("PRAGMA quick_check").fetchone()[0]
            if result != "ok":
                raise sqlite3.DatabaseError("Selected backup is not a valid SQLite database.")
            with self.connect() as target:
                source.backup(target)
        self._create_tables()
