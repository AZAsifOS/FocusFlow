import customtkinter as ctk
from datetime import date
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

class StatisticsPage(ctk.CTkFrame):
    def __init__(self,parent,db,navigate=None):
        super().__init__(parent,fg_color=BG); self.db=db; self.year=date.today().year; self.month=date.today().month
        page_header(self,"Your Statistics","Track task completion, weekly focus and month-by-month productivity.")
        total,done,pending,focus=db.summary()
        cards=ctk.CTkFrame(self,fg_color="transparent"); cards.pack(fill="x",padx=25,pady=5)
        for title,val,color in [("Tasks created",total,PURPLE),("Tasks completed",done,GREEN),("Still pending",pending,"#C17A12" if theme.THEME == "light" else "#F6B85D"),("Focus minutes today",focus,CYAN)]:
            box=card(cards); box.pack(side="left",fill="both",expand=True,padx=6)
            ctk.CTkLabel(box,text=title,text_color=MUTED,font=ctk.CTkFont(size=11)).pack(anchor="w",padx=15,pady=(13,3))
            ctk.CTkLabel(box,text=str(val),text_color=color,font=ctk.CTkFont(size=23,weight="bold")).pack(anchor="w",padx=15,pady=(0,13))
        month_panel=card(self,"Monthly productivity analysis"); month_panel.pack(fill="x",padx=31,pady=(12,5))
        controls=ctk.CTkFrame(month_panel,fg_color="transparent"); controls.pack(fill="x",padx=14,pady=(5,0))
        ctk.CTkButton(controls,text="‹",width=32,command=self.prev_month).pack(side="left")
        self.month_label=ctk.CTkLabel(controls,text="",text_color=TEXT,font=ctk.CTkFont(size=14,weight="bold")); self.month_label.pack(side="left",expand=True)
        ctk.CTkButton(controls,text="›",width=32,command=self.next_month).pack(side="right")
        self.month_stats=ctk.CTkLabel(month_panel,text="",text_color=MUTED,font=ctk.CTkFont(size=12)); self.month_stats.pack(padx=15,pady=10)
        self.month_chart_holder=ctk.CTkFrame(month_panel,fg_color="transparent",height=190); self.month_chart_holder.pack(fill="x",padx=10,pady=(0,10)); self.month_chart_holder.pack_propagate(False)
        chart_area=ctk.CTkFrame(self,fg_color="transparent"); chart_area.pack(fill="both",expand=True,padx=30,pady=10)
        chart_area.grid_columnconfigure((0,1),weight=1); chart_area.grid_rowconfigure(0,weight=1)
        self._task_chart(chart_area,done,pending); self._focus_chart(chart_area); self.render_month()
    def prev_month(self):
        self.month-=1
        if self.month==0:self.month,self.year=12,self.year-1
        self.render_month()
    def next_month(self):
        self.month+=1
        if self.month==13:self.month,self.year=1,self.year+1
        self.render_month()
    def render_month(self):
        import calendar
        total,done,minutes,rows=self.db.monthly_analytics(self.year,self.month)
        self.month_label.configure(text=f"{calendar.month_name[self.month]} {self.year}")
        self.month_stats.configure(text=f"Tasks created: {total}     ·     Completed: {done}     ·     Focus time: {minutes//60}h {minutes%60}m")
        for w in self.month_chart_holder.winfo_children():w.destroy()
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            fig=Figure(figsize=(8,2.0),dpi=85,facecolor=theme.PANEL); ax=fig.add_subplot(111); ax.set_facecolor(theme.PANEL)
            vals={r["session_date"]:r["minutes"] for r in rows}; days=calendar.monthrange(self.year,self.month)[1]
            labels=[str(d) for d in range(1,days+1)]; data=[vals.get(f"{self.year:04d}-{self.month:02d}-{d:02d}",0) for d in range(1,days+1)]
            ax.bar(labels,data,color=theme.CYAN,width=.72); ax.set_ylabel("Focus minutes",color=theme.MUTED,fontsize=8)
            ax.tick_params(colors=theme.MUTED,labelsize=7); ax.set_xlabel("Day of month",color=theme.MUTED,fontsize=8)
            for spine in ax.spines.values():spine.set_color(theme.BORDER)
            ax.grid(axis="y",alpha=.15); fig.tight_layout(pad=1.2)
            canvas=FigureCanvasTkAgg(fig,master=self.month_chart_holder); canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True)
        except Exception as exc:ctk.CTkLabel(self.month_chart_holder,text=f"Monthly chart unavailable: {exc}",text_color=MUTED).pack()
    def _task_chart(self,parent,done,pending):
        panel=card(parent,"Task completion"); panel.grid(row=0,column=0,sticky="nsew",padx=(0,8))
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            fig=Figure(figsize=(4,2.6),dpi=85,facecolor=theme.PANEL); ax=fig.add_subplot(111); ax.set_facecolor(theme.PANEL)
            vals=[done,pending] if done+pending else [1,1]; labels=["Completed","Pending"] if done+pending else ["No tasks","Add tasks"]
            ax.pie(vals,labels=labels,autopct="%1.0f%%" if done+pending else None,startangle=90,colors=[theme.GREEN,theme.PURPLE],textprops={"color":theme.TEXT,"fontsize":8})
            fig.tight_layout(); canvas=FigureCanvasTkAgg(fig,master=panel); canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True,padx=6,pady=4)
        except Exception as exc:ctk.CTkLabel(panel,text=f"Chart unavailable: {exc}",text_color=MUTED).pack()
    def _focus_chart(self,parent):
        panel=card(parent,"Focus time · Last 7 days"); panel.grid(row=0,column=1,sticky="nsew",padx=(8,0))
        rows=self.db.weekly_focus(); values={r["session_date"]:r["minutes"] for r in rows}
        from datetime import timedelta
        days=[date.today()-timedelta(days=6-i) for i in range(7)]
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            fig=Figure(figsize=(4,2.6),dpi=85,facecolor=theme.PANEL); ax=fig.add_subplot(111); ax.set_facecolor(theme.PANEL)
            ax.bar([d.strftime("%a") for d in days],[values.get(d.isoformat(),0) for d in days],color=theme.PURPLE,width=.58)
            ax.set_ylabel("Minutes",color=theme.MUTED,fontsize=8); ax.tick_params(colors=theme.MUTED,labelsize=8)
            for spine in ax.spines.values():spine.set_color(theme.BORDER)
            ax.grid(axis="y",alpha=.15); fig.tight_layout(); canvas=FigureCanvasTkAgg(fig,master=panel); canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True,padx=6,pady=4)
        except Exception as exc:ctk.CTkLabel(panel,text=f"Chart unavailable: {exc}",text_color=MUTED).pack()
