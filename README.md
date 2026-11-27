# FocusFlow — Personal Productivity Desktop App

FocusFlow is a Python desktop productivity app built with CustomTkinter and SQLite. Your tasks, notes, calendar events, timer state, and focus sessions are stored locally on your computer.

## Features
- Dashboard with task and focus summaries
- Task manager with priorities, due dates, search, and in-app due/overdue status
- Windows desktop reminders for due-today and overdue tasks (powered by Plyer; notification support depends on Windows notification settings)
- Notes manager with local SQLite storage
- Pomodoro timer (25/5/15 minutes) that saves its state and resumes after restarting the app
- Monthly calendar with task agenda and full event add/edit/delete management
- Statistics with task completion pie chart, weekly focus chart, and selectable monthly productivity analysis
- Dark and light theme switching
- Local SQLite database; no account or cloud service required

## Setup
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open the VS Code terminal and run:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   python main.py
   ```

## Windows notifications
Allow notifications for desktop apps in Windows Settings. FocusFlow checks for due-today and overdue tasks while it is running. If the Plyer notification backend is unavailable, the in-app reminder remains available in the Tasks page.

## Data and backup
The database is stored in `focusflow.db` beside `main.py`. Keep this file safe: it contains your tasks, notes, events, timer state, and focus history. To back it up, close FocusFlow and copy `focusflow.db` to a safe folder. To restore, close the app and replace the database file with your backup.

## Project structure
```text
FocusFlow/
├── main.py
├── database.py
├── requirements.txt
├── pages/
│   ├── common.py
│   ├── dashboard.py
│   ├── tasks.py
│   ├── notes.py
│   ├── timer.py
│   ├── calendar_page.py
│   └── statistics.py
├── README.md
├── LICENSE
└── .gitignore
```


### Database backup and restore
Use **Backup Database** in the sidebar to save a SQLite backup file. Use **Restore Database** to select a previous backup. Restoring replaces the current local database, so create a backup first if you want to keep the current data.

### Monthly completed tasks
The monthly completed count records tasks completed during the selected month (based on the completion date), including tasks created in earlier months. Tasks completed before this update have no historical completion timestamp and therefore cannot be assigned reliably to an earlier month.
