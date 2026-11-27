import customtkinter as ctk
from datetime import date
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, db, navigate):
        super().__init__(parent, fg_color=BG)
        self.db = db
        page_header(self, "Good to see you ✦", "A little progress each day adds up to big results.")
        total, done, pending, focus = db.summary()
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=25, pady=(0, 18))
        items = [("Total tasks", total, PURPLE), ("Completed", done, GREEN),
                 ("Pending", pending, "#C17A12" if theme.THEME == "light" else "#F6B85D"), ("Focus today", f"{focus} min", CYAN)]
        for title, value, color in items:
            box = card(stats)
            box.pack(side="left", fill="both", expand=True, padx=6)
            ctk.CTkLabel(box, text=title, text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=15, pady=(14, 3))
            ctk.CTkLabel(box, text=str(value), text_color=color, font=ctk.CTkFont(size=25, weight="bold")).pack(anchor="w", padx=15, pady=(0, 14))
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=31, pady=5)
        left = card(body, "Today's focus")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ctk.CTkLabel(left, text=date.today().strftime("%A, %d %B %Y"), text_color=MUTED,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=18, pady=(4, 12))
        tasks = db.get_tasks()
        today_tasks = [t for t in tasks if not t["completed"]][:6]
        if not today_tasks:
            ctk.CTkLabel(left, text="You're all caught up!\nAdd a task to start planning your day.",
                         text_color=MUTED, font=ctk.CTkFont(size=13), justify="left").pack(anchor="w", padx=18, pady=10)
        for task in today_tasks:
            row = ctk.CTkFrame(left, fg_color=PANEL2, corner_radius=9)
            row.pack(fill="x", padx=14, pady=4)
            ctk.CTkLabel(row, text="○", text_color=PURPLE, font=ctk.CTkFont(size=17)).pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(row, text=task["title"], text_color=TEXT, font=ctk.CTkFont(size=12)).pack(side="left", padx=3)
        right = card(body, "Quick actions")
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        ctk.CTkLabel(right, text="Make your next step count.", text_color=MUTED,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=17, pady=(5, 15))
        for label, page in [("+  Create a task", "Tasks"), ("▤  Write a note", "Notes"),
                            ("◷  Start focus session", "Focus Timer"), ("▥  View statistics", "Statistics")]:
            ctk.CTkButton(right, text=label, anchor="w", height=42, corner_radius=10,
                          fg_color=theme.BORDER, hover_color=theme.BORDER, text_color=TEXT,
                          command=lambda p=page: navigate(p)).pack(fill="x", padx=15, pady=5)
