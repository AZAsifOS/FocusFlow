import importlib
import customtkinter as ctk
from datetime import date
from tkinter import messagebox, filedialog
from database import Database
from pages import common as theme
from pages.dashboard import DashboardPage
from pages.tasks import TasksPage
from pages.notes import NotesPage
from pages.timer import TimerPage
from pages.calendar_page import CalendarPage
from pages.statistics import StatisticsPage

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class FocusFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("FocusFlow | Personal Productivity")
        self.geometry("1180x760"); self.minsize(950,620)
        self.db=Database(); self.current_page=None; self.nav_buttons={}; self.current_page_name="Dashboard"
        saved_theme=self.db.get_setting("theme","dark")
        theme.set_theme(saved_theme); ctk.set_appearance_mode(saved_theme)
        self._build_shell()
        self.after(1800,self.check_task_notifications)

    def _build_shell(self):
        for child in self.winfo_children(): child.destroy()
        light=theme.THEME=="light"
        bg=theme.BG; panel=theme.PANEL; text=theme.TEXT; muted=theme.MUTED
        self.configure(fg_color=bg)
        self.grid_columnconfigure(1,weight=1); self.grid_rowconfigure(0,weight=1)
        self.sidebar=ctk.CTkFrame(self,width=225,corner_radius=0,fg_color=panel)
        self.sidebar.grid(row=0,column=0,sticky="nsew"); self.sidebar.grid_propagate(False)
        brand=ctk.CTkFrame(self.sidebar,fg_color="transparent"); brand.pack(fill="x",padx=20,pady=(28,30))
        ctk.CTkLabel(brand,text="◈",font=ctk.CTkFont(size=30,weight="bold"),text_color=theme.PURPLE).pack(side="left")
        title_box=ctk.CTkFrame(brand,fg_color="transparent"); title_box.pack(side="left",padx=9)
        ctk.CTkLabel(title_box,text="FocusFlow",font=ctk.CTkFont(size=21,weight="bold"),text_color=text).pack(anchor="w")
        ctk.CTkLabel(title_box,text="PERSONAL PRODUCTIVITY",font=ctk.CTkFont(size=8,weight="bold"),text_color=muted).pack(anchor="w")
        ctk.CTkLabel(self.sidebar,text="WORKSPACE",font=ctk.CTkFont(size=10,weight="bold"),text_color=muted).pack(anchor="w",padx=22,pady=(0,10))
        for icon,name in [("⌂","Dashboard"),("✓","Tasks"),("▤","Notes"),("◷","Focus Timer"),("▦","Calendar"),("▥","Statistics")]:
            btn=ctk.CTkButton(self.sidebar,text=f"  {icon}     {name}",anchor="w",height=43,corner_radius=10,
                fg_color="transparent",hover_color=theme.PANEL2,text_color=text,font=ctk.CTkFont(size=13,weight="bold"),
                command=lambda n=name:self.show_page(n))
            btn.pack(fill="x",padx=13,pady=3); self.nav_buttons[name]=btn
        ctk.CTkButton(self.sidebar,text="⇧  Backup Database", height=34, corner_radius=10,
            fg_color=theme.PANEL2, hover_color=theme.BORDER, text_color=text,
            command=self.backup_database).pack(side="bottom",fill="x",padx=14,pady=(0,7))
        ctk.CTkButton(self.sidebar,text="⇩  Restore Database", height=34, corner_radius=10,
            fg_color=theme.PANEL2, hover_color=theme.BORDER, text_color=text,
            command=self.restore_database).pack(side="bottom",fill="x",padx=14,pady=(0,7))
        ctk.CTkButton(self.sidebar,text="☼  Switch to light mode" if not light else "☾  Switch to dark mode",
            height=36,corner_radius=10,fg_color=theme.PANEL2,hover_color=theme.BORDER,text_color=text,
            command=self.toggle_theme).pack(side="bottom",fill="x",padx=14,pady=(0,12))
        bottom=ctk.CTkFrame(self.sidebar,fg_color=theme.PANEL2,corner_radius=13); bottom.pack(side="bottom",fill="x",padx=14,pady=12)
        ctk.CTkLabel(bottom,text="Small steps. Big progress.",font=ctk.CTkFont(size=12,weight="bold"),text_color=text).pack(anchor="w",padx=13,pady=(12,3))
        ctk.CTkLabel(bottom,text="Your work is saved on this device.",font=ctk.CTkFont(size=10),text_color=muted).pack(anchor="w",padx=13,pady=(0,12))
        self.content=ctk.CTkFrame(self,fg_color=bg,corner_radius=0); self.content.grid(row=0,column=1,sticky="nsew")
        self.show_page(self.current_page_name)

    def toggle_theme(self):
        # Preserve an active Pomodoro countdown while the page widgets are rebuilt.
        if self.current_page_name == "Focus Timer" and self.current_page is not None:
            try: self.current_page.prepare_for_rebuild()
            except Exception: pass
        new_mode="light" if theme.THEME=="dark" else "dark"
        theme.set_theme(new_mode); ctk.set_appearance_mode(new_mode); self.db.set_setting("theme",new_mode)
        # Reload page modules so each page picks up the new palette.
        for module_name in ["pages.dashboard","pages.tasks","pages.notes","pages.timer","pages.calendar_page","pages.statistics"]:
            importlib.reload(importlib.import_module(module_name))
        global DashboardPage,TasksPage,NotesPage,TimerPage,CalendarPage,StatisticsPage
        from pages.dashboard import DashboardPage
        from pages.tasks import TasksPage
        from pages.notes import NotesPage
        from pages.timer import TimerPage
        from pages.calendar_page import CalendarPage
        from pages.statistics import StatisticsPage
        self.current_page = None
        self.nav_buttons = {}
        self._build_shell()

    def backup_database(self):
        path = filedialog.asksaveasfilename(title="Save FocusFlow Backup", defaultextension=".db",
            filetypes=[("SQLite database", "*.db"), ("All files", "*.*")], initialfile="focusflow-backup.db")
        if not path:
            return
        try:
            self.db.backup_to(path)
            messagebox.showinfo("Backup complete", f"Database backup saved successfully:\n{path}")
        except Exception as exc:
            messagebox.showerror("Backup failed", str(exc))

    def restore_database(self):
        path = filedialog.askopenfilename(title="Choose FocusFlow Backup",
            filetypes=[("SQLite database", "*.db"), ("All files", "*.*")])
        if not path:
            return
        if not messagebox.askyesno("Confirm restore", "Restore this backup? Current app data will be replaced."):
            return
        try:
            self.db.restore_from(path)
            self.show_page(self.current_page_name)
            messagebox.showinfo("Restore complete", "Database restored successfully.")
        except Exception as exc:
            messagebox.showerror("Restore failed", str(exc))

    def show_page(self,name):
        if self.current_page: self.current_page.destroy()
        self.current_page_name=name
        for nav_name,btn in self.nav_buttons.items():
            btn.configure(fg_color=theme.PURPLE if nav_name==name else "transparent",
                          text_color="#FFFFFF" if nav_name==name else theme.TEXT)
        pages={"Dashboard":DashboardPage,"Tasks":TasksPage,"Notes":NotesPage,"Focus Timer":TimerPage,"Calendar":CalendarPage,"Statistics":StatisticsPage}
        self.current_page=pages[name](self.content,self.db,self.show_page); self.current_page.pack(fill="both",expand=True)

    def check_task_notifications(self):
        today=date.today().isoformat()
        tasks=self.db.get_tasks()
        overdue=[t for t in tasks if not t["completed"] and t["due_date"] and t["due_date"]<today]
        due=[t for t in tasks if not t["completed"] and t["due_date"]==today]
        groups=[("Overdue tasks",overdue),("Tasks due today",due)]
        for label,items in groups:
            # Persist the last-notified date so restarting the app won't duplicate today's alert.
            setting_key = "notification_last_" + ("overdue" if label.startswith("Overdue") else "due_today")
            if items and self.db.get_setting(setting_key, "") != today:
                title=f"{len(items)} {label.lower()}"
                details="\n".join(t["title"] for t in items[:3])
                try:
                    from plyer import notification
                    notification.notify(title="FocusFlow reminder",message=title+"\n"+details,app_name="FocusFlow",timeout=10)
                    self.db.set_setting(setting_key, today)
                except Exception:
                    # Do not mark as notified if the OS notification could not be sent.
                    pass
        self.after(60000,self.check_task_notifications)

if __name__=="__main__":
    app=FocusFlowApp(); app.mainloop()
