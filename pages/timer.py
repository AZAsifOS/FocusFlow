import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

MODES = {"Focus · 25 min": 25, "Short break · 5 min": 5, "Long break · 15 min": 15}

class TimerPage(ctk.CTkFrame):
    def __init__(self, parent, db, navigate=None):
        super().__init__(parent, fg_color=BG)
        self.db = db
        self.remaining = 25 * 60
        self.running = False
        self.after_id = None
        self.end_at = None
        self.finished_on_restore = False
        saved = db.get_timer_state()
        if saved:
            self.mode_value = saved["mode"] if saved["mode"] in MODES else list(MODES)[0]
            self.remaining = int(saved["remaining"])
            if saved["running"] and saved["end_at"]:
                try:
                    self.remaining = max(0, int((datetime.fromisoformat(saved["end_at"]) - datetime.now()).total_seconds()))
                    self.running = self.remaining > 0
                    self.end_at = datetime.now() + timedelta(seconds=self.remaining) if self.running else None
                    self.finished_on_restore = bool(saved["running"]) and self.remaining <= 0 and self.mode_value.startswith("Focus")
                except ValueError:
                    self.running = False
        else:
            self.mode_value = list(MODES)[0]
        page_header(self, "Focus Timer", "Your timer is saved automatically, even if you close the app.")
        center = ctk.CTkFrame(self, fg_color="transparent"); center.pack(expand=True)
        box = card(center, "POMODORO SESSION"); box.pack(padx=35, pady=15)
        self.mode = ctk.CTkOptionMenu(box, values=list(MODES), command=self.change_mode,
                                      fg_color=theme.PANEL2, button_color=theme.PURPLE, width=190)
        self.mode.set(self.mode_value); self.mode.pack(pady=(20, 5))
        self.clock = ctk.CTkLabel(box, text="", font=ctk.CTkFont(size=66, weight="bold"), text_color=TEXT)
        self.clock.pack(padx=60, pady=12)
        self.status = ctk.CTkLabel(box, text="Restored from your last session." if saved else "Ready when you are.", text_color=MUTED)
        self.status.pack(pady=(0, 15))
        buttons = ctk.CTkFrame(box, fg_color="transparent"); buttons.pack(pady=(0, 22))
        primary_button(buttons, "Start / Resume", self.start, 120).pack(side="left", padx=5)
        ctk.CTkButton(buttons, text="Pause", width=90, height=38, corner_radius=10, fg_color=theme.PANEL2, hover_color=theme.BORDER, command=self.pause).pack(side="left", padx=5)
        ctk.CTkButton(buttons, text="Reset", width=90, height=38, corner_radius=10, fg_color=theme.PANEL2, hover_color=theme.BORDER, command=self.reset).pack(side="left", padx=5)
        ctk.CTkLabel(self, text="Completed focus sessions are recorded in your local statistics.", text_color=MUTED, font=ctk.CTkFont(size=11)).pack(pady=(0, 25))
        self.update_clock()
        if self.finished_on_restore:
            self.db.add_focus_session(MODES[self.mode_value])
        if self.running:
            self.status.configure(text="Timer resumed automatically.", text_color=CYAN)
            self.tick()
        else:
            self.persist()

    def persist(self):
        self.db.save_timer_state(self.mode.get(), self.remaining, self.running, self.end_at.isoformat(timespec="seconds") if self.running and self.end_at else "")

    def change_mode(self, value):
        self.running = False
        if self.after_id:
            self.after_cancel(self.after_id); self.after_id = None
        self.mode_value = value; self.remaining = MODES[value] * 60; self.end_at = None
        self.update_clock(); self.persist()
        self.status.configure(text="Mode changed. Ready when you are.", text_color=MUTED)

    def update_clock(self):
        self.clock.configure(text=f"{self.remaining//60:02d}:{self.remaining%60:02d}")

    def start(self):
        if not self.running:
            self.running = True
            self.end_at = datetime.now() + timedelta(seconds=self.remaining)
            self.status.configure(text="Stay focused. You've got this.", text_color=CYAN)
            self.persist(); self.tick()

    def tick(self):
        if not self.running: return
        self.remaining = max(0, int((self.end_at - datetime.now()).total_seconds()))
        self.update_clock(); self.persist()
        if self.remaining <= 0:
            self.running = False; self.end_at = None
            if self.mode.get().startswith("Focus"):
                self.db.add_focus_session(MODES[self.mode.get()])
            self.persist()
            self.status.configure(text="Session complete! Take a moment to reset.", text_color=GREEN)
            messagebox.showinfo("FocusFlow", "Session complete!")
            return
        self.after_id = self.after(500, self.tick)

    def pause(self):
        if self.running and self.end_at:
            self.remaining = max(0, int((self.end_at - datetime.now()).total_seconds()))
        self.running = False; self.end_at = None
        if self.after_id:
            try: self.after_cancel(self.after_id)
            except Exception: pass
            self.after_id = None
        self.update_clock(); self.persist()
        self.status.configure(text="Paused — progress saved.", text_color=MUTED)

    def reset(self):
        self.running = False; self.end_at = None
        if self.after_id:
            try: self.after_cancel(self.after_id)
            except Exception: pass
            self.after_id = None
        self.remaining = MODES[self.mode.get()] * 60
        self.update_clock(); self.persist()
        self.status.configure(text="Timer reset.", text_color=MUTED)

    def prepare_for_rebuild(self):
        """Persist the exact running state and stop this widget's callback without pausing."""
        if self.running and self.end_at:
            self.remaining = max(0, int((self.end_at - datetime.now()).total_seconds()))
        if self.after_id:
            try:
                self.after_cancel(self.after_id)
            except Exception:
                pass
            self.after_id = None
        self.persist()
