import customtkinter as ctk
from utils.helpers import *
from database import get_connection, DB_PATH
import os
import shutil
from datetime import datetime


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="⚙  Settings & Data Management",
                     font=("Segoe UI", 18, "bold"), text_color=WHITE).pack(side="left", padx=20, pady=12)

        scroll = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        scroll.pack(fill="both", expand=True)

        # Business Settings
        section_header(scroll, "🏢  Business Information")
        biz_frame = ctk.CTkFrame(scroll, fg_color=WHITE, corner_radius=8,
                                  border_width=1, border_color=BORDER)
        biz_frame.pack(fill="x", padx=16, pady=(0, 12))

        form = ctk.CTkFrame(biz_frame, fg_color="transparent")
        form.pack(fill="x", padx=20, pady=16)
        form.columnconfigure(1, weight=1)

        self.settings_entries = {}
        fields = [
            ("business_name", "Business Name"),
            ("tagline", "Tagline"),
            ("address", "Address"),
            ("phone", "Phone Number"),
            ("email", "Email"),
        ]
        conn = get_connection()
        settings = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings").fetchall()}
        conn.close()

        for i, (key, label) in enumerate(fields):
            ctk.CTkLabel(form, text=label + ":", font=("Segoe UI", 12, "bold"),
                         text_color=TEXT_DARK, anchor="e", width=150).grid(row=i, column=0, padx=(0, 12), pady=6, sticky="e")
            entry = ctk.CTkEntry(form, fg_color=WHITE, border_color=BORDER,
                                  font=("Segoe UI", 12), text_color=TEXT_DARK, height=36)
            entry.grid(row=i, column=1, sticky="ew", pady=6)
            entry.insert(0, settings.get(key, ""))
            self.settings_entries[key] = entry

        # Logo
        logo_row = len(fields)
        ctk.CTkLabel(form, text="Logo Path:", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, anchor="e", width=150).grid(row=logo_row, column=0, padx=(0, 12), pady=6, sticky="e")
        logo_f = ctk.CTkFrame(form, fg_color="transparent")
        logo_f.grid(row=logo_row, column=1, sticky="ew", pady=6)
        self.logo_entry = ctk.CTkEntry(logo_f, fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 11), text_color=TEXT_MED, height=36)
        self.logo_entry.pack(side="left", fill="x", expand=True)
        self.logo_entry.insert(0, settings.get("logo_path", ""))
        ctk.CTkButton(logo_f, text="Browse", fg_color=INFO, hover_color="#0D47A1",
                      text_color=WHITE, font=("Segoe UI", 11), width=80,
                      command=self._browse_logo).pack(side="left", padx=(6, 0))

        ctk.CTkButton(biz_frame, text="💾 Save Settings", fg_color=MAROON, hover_color=MAROON_DARK,
                      text_color=WHITE, font=("Segoe UI", 13, "bold"), width=160, height=40,
                      command=self.save_settings).pack(pady=(0, 16))

        # Backup & Restore
        section_header(scroll, "💾  Backup & Restore Database")
        br_frame = ctk.CTkFrame(scroll, fg_color=WHITE, corner_radius=8,
                                 border_width=1, border_color=BORDER)
        br_frame.pack(fill="x", padx=16, pady=(0, 12))

        bf = ctk.CTkFrame(br_frame, fg_color="transparent")
        bf.pack(padx=20, pady=16, fill="x")

        ctk.CTkLabel(bf, text=f"Database Location: {DB_PATH}",
                     font=("Segoe UI", 11), text_color=TEXT_MED, wraplength=600,
                     anchor="w").pack(anchor="w", pady=(0, 12))

        btn_row = ctk.CTkFrame(bf, fg_color="transparent")
        btn_row.pack(fill="x")
        ctk.CTkButton(btn_row, text="📤 Backup Now", fg_color=SUCCESS, hover_color="#1B5E20",
                      text_color=WHITE, font=("Segoe UI", 12, "bold"), width=150, height=40,
                      command=self.backup_db).pack(side="left", padx=(0, 12))
        ctk.CTkButton(btn_row, text="📥 Restore Backup", fg_color=INFO, hover_color="#0D47A1",
                      text_color=WHITE, font=("Segoe UI", 12, "bold"), width=160, height=40,
                      command=self.restore_db).pack(side="left")

        # App Info
        section_header(scroll, "ℹ  Application Information")
        info_frame = ctk.CTkFrame(scroll, fg_color=WHITE, corner_radius=8,
                                   border_width=1, border_color=BORDER)
        info_frame.pack(fill="x", padx=16, pady=(0, 24))

        info_lines = [
            ("Software", "Ananya Video Lab Manager"),
            ("Version", "1.0.0"),
            ("Business", "Ananya Video Mixing Lab"),
            ("Location", "Munger, Bihar"),
            ("Contact", "9204679011"),
            ("Technology", "Python + CustomTkinter + SQLite"),
            ("Platform", "Windows Desktop Application"),
        ]
        for key, val in info_lines:
            row_f = ctk.CTkFrame(info_frame, fg_color="transparent", height=34)
            row_f.pack(fill="x", padx=20)
            row_f.pack_propagate(False)
            ctk.CTkLabel(row_f, text=key + ":", font=("Segoe UI", 12, "bold"),
                         text_color=MAROON, width=120, anchor="w").pack(side="left")
            ctk.CTkLabel(row_f, text=val, font=("Segoe UI", 12),
                         text_color=TEXT_DARK, anchor="w").pack(side="left")
        ctk.CTkFrame(info_frame, fg_color="transparent", height=10).pack()

    def _browse_logo(self):
        try:
            from tkinter import filedialog
            path = filedialog.askopenfilename(
                title="Select Logo Image",
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")])
            if path:
                self.logo_entry.delete(0, "end")
                self.logo_entry.insert(0, path)
        except Exception as e:
            show_message(self, "Error", str(e), "error")

    def save_settings(self):
        conn = get_connection()
        for key, entry in self.settings_entries.items():
            val = entry.get().strip()
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, val))
        logo_val = self.logo_entry.get().strip()
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", ("logo_path", logo_val))
        conn.commit()
        conn.close()
        show_message(self, "Saved", "Settings saved successfully!", "success")

    def backup_db(self):
        try:
            from tkinter import filedialog
            backup_dir = os.path.join(os.path.dirname(DB_PATH), "backups")
            os.makedirs(backup_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_name = f"data_backup_{ts}.db"
            dest = filedialog.asksaveasfilename(
                initialdir=backup_dir,
                initialfile=default_name,
                title="Save Backup",
                defaultextension=".db",
                filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")])
            if dest:
                shutil.copy2(DB_PATH, dest)
                show_message(self, "Backup Created",
                             f"Backup saved successfully!\n{dest}", "success")
        except Exception as e:
            show_message(self, "Error", str(e), "error")

    def restore_db(self):
        try:
            from tkinter import filedialog
            src = filedialog.askopenfilename(
                title="Select Backup File",
                filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")])
            if src and ask_confirm(self, "Restore Backup",
                                   "This will REPLACE current data with the backup!\nAre you sure?"):
                shutil.copy2(src, DB_PATH)
                show_message(self, "Restored",
                             "Database restored successfully!\nPlease restart the application.", "success")
        except Exception as e:
            show_message(self, "Error", str(e), "error")

    def refresh(self):
        pass
