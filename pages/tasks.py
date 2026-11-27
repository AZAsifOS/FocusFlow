import customtkinter as ctk
from tkinter import messagebox
from datetime import date, datetime
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

class TasksPage(ctk.CTkFrame):
    def __init__(self, parent, db, navigate=None):
        super().__init__(parent, fg_color=BG)
        self.db = db
        page_header(self, "Task Manager", "Capture tasks, set priorities and keep moving forward.")
        form = card(self)
        form.pack(fill="x", padx=30, pady=(0, 14))
        self.title = entry(form, "Task title")
        self.title.pack(side="left", fill="x", expand=True, padx=(15, 7), pady=14)
        self.due = entry(form, "Due date: YYYY-MM-DD", width=170)
        self.due.pack(side="left", padx=7, pady=14)
        self.priority = ctk.CTkOptionMenu(form, values=["Low", "Medium", "High"], width=110,
                                          fg_color=theme.PANEL2, button_color=theme.PURPLE)
        self.priority.pack(side="left", padx=7, pady=14)
        primary_button(form, "＋ Add Task", self.add_task, 115).pack(side="left", padx=(7, 15), pady=14)
        self.search = entry(self, "Search tasks...")
        self.search.pack(fill="x", padx=30, pady=(0, 10))
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        self.notice = ctk.CTkLabel(self, text="", text_color="#C17A12" if theme.THEME == "light" else "#F6B85D",
                                   font=ctk.CTkFont(size=11, weight="bold"))
        self.notice.pack(anchor="w", padx=32, pady=(0, 4))
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))
        self.refresh()

    def add_task(self):
        title = self.title.get().strip()
        if not title:
            messagebox.showwarning("Missing title", "Please enter a task title.")
            return
        due = self.due.get().strip()
        if due and len(due) != 10:
            messagebox.showwarning("Date format", "Use YYYY-MM-DD for the due date.")
            return
        self.db.add_task(title, "", due, self.priority.get())
        self.title.delete(0, "end"); self.due.delete(0, "end")
        self.refresh()

    def refresh(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        all_tasks = self.db.get_tasks()
        today = date.today().isoformat()
        overdue = [t for t in all_tasks if not t["completed"] and t["due_date"] and t["due_date"] < today]
        due_today = [t for t in all_tasks if not t["completed"] and t["due_date"] == today]
        if hasattr(self, "notice"):
            parts = []
            if overdue: parts.append(f"{len(overdue)} overdue")
            if due_today: parts.append(f"{len(due_today)} due today")
            self.notice.configure(text=("Reminder: " + " · ".join(parts)) if parts else "You're on track — no overdue tasks.")
        for task in self.db.get_tasks(self.search.get() if hasattr(self, "search") else ""):
            row = ctk.CTkFrame(self.list_frame, fg_color=PANEL, corner_radius=12)
            row.pack(fill="x", padx=5, pady=5)
            checked = ctk.BooleanVar(value=bool(task["completed"]))
            ctk.CTkCheckBox(row, text="", variable=checked, width=25, checkbox_width=20,
                            checkbox_height=20, command=lambda t=task, v=checked: self.toggle(t["id"], v.get())).pack(side="left", padx=(13, 4), pady=13)
            label = ctk.CTkLabel(row, text=task["title"], text_color=MUTED if task["completed"] else TEXT,
                                 font=ctk.CTkFont(size=13, overstrike=bool(task["completed"])))
            label.pack(side="left", padx=8, pady=13)
            due_text = f"Due {task['due_date']}" if task["due_date"] else "No due date"
            ctk.CTkLabel(row, text=f"{task['priority']}  ·  {due_text}", text_color=MUTED,
                         font=ctk.CTkFont(size=10)).pack(side="right", padx=12)
            ctk.CTkButton(row, text="Delete", width=65, height=28, fg_color=("#FBE8ED" if theme.THEME == "light" else "#48283B"),
                          hover_color=("#F4D1DA" if theme.THEME == "light" else "#71354D"), command=lambda i=task["id"]: self.delete(i)).pack(side="right", padx=8)

    def toggle(self, task_id, value):
        self.db.toggle_task(task_id, value); self.refresh()

    def delete(self, task_id):
        if messagebox.askyesno("Delete task", "Delete this task?"):
            self.db.delete_task(task_id); self.refresh()
