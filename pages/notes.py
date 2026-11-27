import customtkinter as ctk
from tkinter import messagebox
from . import common as theme
BG=theme.BG; PANEL=theme.PANEL; PANEL2=theme.PANEL2; TEXT=theme.TEXT; MUTED=theme.MUTED; PURPLE=theme.PURPLE; CYAN=theme.CYAN; GREEN=theme.GREEN; RED=theme.RED
page_header=theme.page_header; card=theme.card; primary_button=theme.primary_button; entry=theme.entry

class NotesPage(ctk.CTkFrame):
    def __init__(self, parent, db, navigate=None):
        super().__init__(parent, fg_color=BG)
        self.db = db
        self.selected_id = None
        page_header(self, "Notes", "Keep ideas, reminders and thoughts in one place.")
        area = ctk.CTkFrame(self, fg_color="transparent")
        area.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        left = card(area, "Saved notes")
        left.configure(width=300); left.pack(side="left", fill="y", padx=(0, 12)); left.pack_propagate(False)
        self.note_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.note_list.pack(fill="both", expand=True, padx=8, pady=8)
        right = card(area, "Note editor")
        right.pack(side="left", fill="both", expand=True)
        self.note_title = entry(right, "Note title")
        self.note_title.pack(fill="x", padx=16, pady=(15, 8))
        self.content = ctk.CTkTextbox(right, corner_radius=10, fg_color=theme.INPUT,
                                      border_width=1, border_color=theme.BORDER, text_color=TEXT)
        self.content.pack(fill="both", expand=True, padx=16, pady=8)
        actions = ctk.CTkFrame(right, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(5, 15))
        primary_button(actions, "＋ New note", self.new_note, 105).pack(side="left")
        primary_button(actions, "Save note", self.save_note, 105).pack(side="left", padx=8)
        ctk.CTkButton(actions, text="Delete", width=80, height=38, fg_color=("#FBE8ED" if theme.THEME == "light" else "#48283B"),
                      hover_color=("#F4D1DA" if theme.THEME == "light" else "#71354D"), command=self.delete_note).pack(side="right")
        self.refresh()

    def refresh(self):
        for w in self.note_list.winfo_children(): w.destroy()
        for note in self.db.get_notes():
            ctk.CTkButton(self.note_list, text=note["title"], anchor="w", height=38,
                          fg_color=theme.BORDER, hover_color=theme.BORDER,
                          command=lambda n=note: self.load_note(n)).pack(fill="x", pady=4)
    def load_note(self, note):
        self.selected_id = note["id"]
        self.note_title.delete(0, "end"); self.note_title.insert(0, note["title"])
        self.content.delete("1.0", "end"); self.content.insert("1.0", note["content"])
    def new_note(self):
        self.selected_id = None
        self.note_title.delete(0, "end"); self.content.delete("1.0", "end")
    def save_note(self):
        title = self.note_title.get().strip()
        content = self.content.get("1.0", "end").strip()
        if not title:
            messagebox.showwarning("Missing title", "Please enter a note title."); return
        if self.selected_id:
            self.db.update_note(self.selected_id, title, content)
        else:
            self.db.add_note(title, content)
        self.refresh()
        messagebox.showinfo("Saved", "Your note has been saved on this device.")
    def delete_note(self):
        if self.selected_id and messagebox.askyesno("Delete note", "Delete this note?"):
            self.db.delete_note(self.selected_id); self.new_note(); self.refresh()
