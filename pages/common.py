import customtkinter as ctk

THEME = "dark"
PALETTES = {
 "dark": {"BG":"#0B1020","PANEL":"#141F35","PANEL2":"#1A2741","TEXT":"#F4F6FF","MUTED":"#8D9AB4","PURPLE":"#8B7CFF","CYAN":"#43D9D2","GREEN":"#45C486","RED":"#FF7188","BORDER":"#202D49","INPUT":"#0F192C"},
 "light": {"BG":"#F3F6FC","PANEL":"#FFFFFF","PANEL2":"#E8EEF8","TEXT":"#17233B","MUTED":"#64748B","PURPLE":"#6556D9","CYAN":"#078F9B","GREEN":"#168653","RED":"#D94B65","BORDER":"#D7DFEC","INPUT":"#F7F9FD"}
}

def set_theme(mode):
 global THEME
 THEME = "light" if mode == "light" else "dark"
 for key,value in PALETTES[THEME].items(): globals()[key]=value
set_theme("dark")

def page_header(parent,title,subtitle):
 top=ctk.CTkFrame(parent,fg_color="transparent"); top.pack(fill="x",padx=30,pady=(27,18))
 ctk.CTkLabel(top,text=title,font=ctk.CTkFont(size=27,weight="bold"),text_color=TEXT).pack(anchor="w")
 ctk.CTkLabel(top,text=subtitle,font=ctk.CTkFont(size=12),text_color=MUTED).pack(anchor="w",pady=(4,0))
 return top

def card(parent,title=None):
 frame=ctk.CTkFrame(parent,fg_color=PANEL,corner_radius=16,border_width=1,border_color=BORDER)
 if title: ctk.CTkLabel(frame,text=title,font=ctk.CTkFont(size=14,weight="bold"),text_color=TEXT).pack(anchor="w",padx=17,pady=(15,8))
 return frame

def primary_button(parent,text,command,width=130):
 return ctk.CTkButton(parent,text=text,command=command,width=width,height=38,corner_radius=10,fg_color=PURPLE,hover_color="#796CF5",font=ctk.CTkFont(size=12,weight="bold"))

def entry(parent,placeholder="",**kwargs):
 return ctk.CTkEntry(parent,placeholder_text=placeholder,height=38,corner_radius=9,fg_color=INPUT,border_color=BORDER,text_color=TEXT,**kwargs)
