import customtkinter as ctk
from tkinter import messagebox
from datetime import date
import calendar
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

class CalendarPage(ctk.CTkFrame):
    def __init__(self, parent, db, navigate=None):
        super().__init__(parent, fg_color=BG)
        self.db = db; self.today = date.today(); self.year = self.today.year; self.month = self.today.month
        self.selected_date = self.today
        page_header(self, "Calendar", "Manage tasks and personal events in one monthly calendar.")
        main = ctk.CTkFrame(self, fg_color="transparent"); main.pack(fill="both", expand=True, padx=28, pady=(0,24))
        main.grid_columnconfigure(0, weight=3); main.grid_columnconfigure(1, weight=2); main.grid_rowconfigure(0, weight=1)
        self.calendar_card = card(main); self.calendar_card.grid(row=0,column=0,sticky="nsew",padx=(0,10))
        self.agenda_card = card(main,"Selected day"); self.agenda_card.grid(row=0,column=1,sticky="nsew",padx=(10,0))
        header=ctk.CTkFrame(self.calendar_card,fg_color="transparent"); header.pack(fill="x",padx=16,pady=(15,8))
        ctk.CTkButton(header,text="‹",width=34,height=32,fg_color=PANEL2,command=self.previous_month).pack(side="left")
        self.month_label=ctk.CTkLabel(header,text="",font=ctk.CTkFont(size=17,weight="bold"),text_color=TEXT); self.month_label.pack(side="left",expand=True)
        ctk.CTkButton(header,text="›",width=34,height=32,fg_color=PANEL2,command=self.next_month).pack(side="right")
        self.grid_frame=ctk.CTkFrame(self.calendar_card,fg_color="transparent"); self.grid_frame.pack(fill="both",expand=True,padx=12,pady=(4,14))
        for col,name in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]):
            ctk.CTkLabel(self.grid_frame,text=name,text_color=MUTED,font=ctk.CTkFont(size=10,weight="bold")).grid(row=0,column=col,padx=3,pady=6,sticky="nsew")
            self.grid_frame.grid_columnconfigure(col,weight=1)
        for row in range(1,7): self.grid_frame.grid_rowconfigure(row,weight=1)
        self.agenda_body=ctk.CTkFrame(self.agenda_card,fg_color="transparent"); self.agenda_body.pack(fill="both",expand=True,padx=14,pady=8)
        self.render_month(); self.render_agenda()

    def previous_month(self):
        self.month-=1
        if self.month==0: self.month,self.year=12,self.year-1
        self.render_month()
    def next_month(self):
        self.month+=1
        if self.month==13: self.month,self.year=1,self.year+1
        self.render_month()
    def render_month(self):
        self.month_label.configure(text=f"{calendar.month_name[self.month]} {self.year}")
        for w in self.grid_frame.grid_slaves():
            if int(w.grid_info().get("row",0))>0: w.destroy()
        for r,week in enumerate(calendar.monthcalendar(self.year,self.month),start=1):
            for c,num in enumerate(week):
                if not num: continue
                d=date(self.year,self.month,num); key=d.isoformat()
                selected=d==self.selected_date; today=d==self.today
                has_items=bool(self.db.tasks_by_date(key) or self.db.events_by_date(key))
                btn=ctk.CTkButton(self.grid_frame,text=f"{num}{'  •' if has_items else ''}",height=54,corner_radius=9,
                    fg_color=theme.PURPLE if selected else (theme.PANEL2 if today else PANEL2),hover_color=theme.PURPLE,
                    text_color="#FFFFFF" if (selected or today) else TEXT,font=ctk.CTkFont(size=12,weight="bold"),command=lambda day=d:self.select_date(day))
                btn.grid(row=r,column=c,padx=3,pady=3,sticky="nsew")
    def select_date(self,day): self.selected_date=day; self.render_month(); self.render_agenda()

    def render_agenda(self):
        for w in self.agenda_body.winfo_children(): w.destroy()
        ctk.CTkLabel(self.agenda_body,text=self.selected_date.strftime("%A, %d %B %Y"),text_color=TEXT,font=ctk.CTkFont(size=15,weight="bold")).pack(anchor="w",pady=(3,8))
        primary_button(self.agenda_body,"＋ Add event",lambda:self.event_dialog(),115).pack(anchor="w",pady=(0,10))
        ctk.CTkLabel(self.agenda_body,text="TASKS",text_color=CYAN,font=ctk.CTkFont(size=10,weight="bold")).pack(anchor="w",pady=(2,4))
        tasks=self.db.tasks_by_date(self.selected_date.isoformat())
        if not tasks: ctk.CTkLabel(self.agenda_body,text="No tasks due.",text_color=MUTED).pack(anchor="w",pady=3)
        for t in tasks:
            row=ctk.CTkFrame(self.agenda_body,fg_color=PANEL2,corner_radius=8); row.pack(fill="x",pady=3)
            ctk.CTkLabel(row,text=("✓ " if t["completed"] else "○ ")+t["title"],text_color=GREEN if t["completed"] else TEXT).pack(side="left",padx=9,pady=8)
        ctk.CTkLabel(self.agenda_body,text="EVENTS",text_color=PURPLE,font=ctk.CTkFont(size=10,weight="bold")).pack(anchor="w",pady=(12,4))
        events=self.db.events_by_date(self.selected_date.isoformat())
        if not events: ctk.CTkLabel(self.agenda_body,text="No events planned.",text_color=MUTED).pack(anchor="w",pady=3)
        for event in events:
            row=ctk.CTkFrame(self.agenda_body,fg_color=PANEL2,corner_radius=8); row.pack(fill="x",pady=3)
            info=ctk.CTkFrame(row,fg_color="transparent"); info.pack(side="left",fill="x",expand=True,padx=8,pady=7)
            ctk.CTkLabel(info,text=event["title"],text_color=TEXT,font=ctk.CTkFont(size=11,weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info,text=(event["event_time"] or "Any time")+(" · "+event["notes"] if event["notes"] else ""),text_color=MUTED,font=ctk.CTkFont(size=9)).pack(anchor="w")
            ctk.CTkButton(row,text="Edit",width=42,height=25,command=lambda e=event:self.event_dialog(e)).pack(side="right",padx=3)
            ctk.CTkButton(row,text="×",width=28,height=25,fg_color=("#FBE8ED" if theme.THEME == "light" else "#48283B"),command=lambda i=event["id"]:self.delete_event(i)).pack(side="right",padx=(0,6))

    def event_dialog(self,event=None):
        win=ctk.CTkToplevel(self); win.title("Edit event" if event else "Add event"); win.geometry("390x370"); win.transient(self.winfo_toplevel()); win.grab_set()
        ctk.CTkLabel(win,text="Event details",font=ctk.CTkFont(size=20,weight="bold")).pack(pady=(18,12))
        title=entry(win,"Event title"); title.pack(fill="x",padx=22,pady=7)
        day=entry(win,"Date YYYY-MM-DD"); day.pack(fill="x",padx=22,pady=7); day.insert(0,event["event_date"] if event else self.selected_date.isoformat())
        tm=entry(win,"Time (optional, e.g. 14:30)"); tm.pack(fill="x",padx=22,pady=7)
        if event and event["event_time"]: tm.insert(0,event["event_time"])
        note=entry(win,"Notes (optional)"); note.pack(fill="x",padx=22,pady=7)
        if event and event["notes"]: note.insert(0,event["notes"])
        def save():
            name=title.get().strip(); ds=day.get().strip()
            try: date.fromisoformat(ds)
            except ValueError: messagebox.showwarning("Invalid date","Enter the date as YYYY-MM-DD.",parent=win); return
            if not name: messagebox.showwarning("Missing title","Enter an event title.",parent=win); return
            if event: self.db.update_event(event["id"],name,ds,tm.get().strip(),note.get().strip())
            else: self.db.add_event(name,ds,tm.get().strip(),note.get().strip())
            self.selected_date=date.fromisoformat(ds); self.year,self.month=self.selected_date.year,self.selected_date.month
            win.destroy(); self.render_month(); self.render_agenda()
        primary_button(win,"Save event",save,130).pack(pady=16)
    def delete_event(self,event_id):
        if messagebox.askyesno("Delete event","Delete this event?"):
            self.db.delete_event(event_id); self.render_month(); self.render_agenda()
