import customtkinter as ctk
from utils.helpers import *
from database import get_connection


class ServicesPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.selected_id = None
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="🛠  Services Catalog",
                     font=("Segoe UI", 18, "bold"), text_color=WHITE).pack(side="left", padx=20, pady=12)

        body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=3)
        body.rowconfigure(0, weight=1)

        self._build_list(body)
        self._build_form(body)
        self.load_services()

    def _build_list(self, parent):
        left = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=12)

        bar = ctk.CTkFrame(left, fg_color="#F5F5F5", corner_radius=0, height=48)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        ctk.CTkLabel(bar, text="Services List", font=("Segoe UI", 13, "bold"),
                     text_color=MAROON).pack(side="left", padx=12, pady=10)
        ctk.CTkButton(bar, text="+ New Service", fg_color=MAROON, hover_color=MAROON_DARK,
                      text_color=WHITE, font=("Segoe UI", 11, "bold"), width=120,
                      command=self.new_service).pack(side="right", padx=8, pady=8)

        hdr = ctk.CTkFrame(left, fg_color="#F0F0F0", corner_radius=0, height=30)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        for txt, w in [("Service Name", 200), ("Default Rate", 120), ("Unit", 100)]:
            ctk.CTkLabel(hdr, text=txt, font=("Segoe UI", 10, "bold"),
                         text_color=TEXT_DARK, width=w, anchor="w").pack(side="left", padx=6)

        self.list_frame = ctk.CTkScrollableFrame(left, fg_color=WHITE, corner_radius=0)
        self.list_frame.pack(fill="both", expand=True)

    def _build_form(self, parent):
        right = ctk.CTkScrollableFrame(parent, fg_color=WHITE, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=12)

        fh = ctk.CTkFrame(right, fg_color="#F5F5F5", corner_radius=0, height=44)
        fh.pack(fill="x")
        fh.pack_propagate(False)
        self.form_title = ctk.CTkLabel(fh, text="Add New Service",
                                        font=("Segoe UI", 14, "bold"), text_color=MAROON)
        self.form_title.pack(side="left", padx=16, pady=10)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(form, text="Service Name *", font=("Segoe UI", 12, "bold"),
                     text_color=MAROON, anchor="w").pack(fill="x", pady=(10, 2))
        self.name_entry = ctk.CTkEntry(form, placeholder_text="e.g. Cinematic Videography (4K)",
                                        fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 12), text_color=TEXT_DARK, height=36)
        self.name_entry.pack(fill="x")

        ctk.CTkLabel(form, text="Default Rate (₹)", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))
        self.rate_entry = ctk.CTkEntry(form, placeholder_text="e.g. 25000",
                                        fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 12), text_color=TEXT_DARK, height=36)
        self.rate_entry.pack(fill="x")

        ctk.CTkLabel(form, text="Unit", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))
        self.unit_var = ctk.StringVar(value="Event")
        ctk.CTkOptionMenu(form, values=["Event", "Session", "Album", "Day", "Piece", "Project", "Unit", "Hour"],
                          variable=self.unit_var, fg_color=WHITE, button_color=MAROON,
                          button_hover_color=MAROON_DARK, text_color=TEXT_DARK,
                          font=("Segoe UI", 12), width=200).pack(anchor="w", pady=(0, 10))

        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=8)

        ctk.CTkButton(btn_frame, text="💾 Save Service", fg_color=MAROON, hover_color=MAROON_DARK,
                      text_color=WHITE, font=("Segoe UI", 12, "bold"), width=150, height=40,
                      command=self.save_service).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_frame, text="🗑 Delete", fg_color="#D32F2F", hover_color="#B71C1C",
                      text_color=WHITE, font=("Segoe UI", 12), width=100, height=40,
                      command=self.delete_service).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_frame, text="✕ Clear", fg_color="#CCCCCC", hover_color="#AAAAAA",
                      text_color=TEXT_DARK, font=("Segoe UI", 12), width=90, height=40,
                      command=self.new_service).pack(side="left")

    def load_services(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        conn = get_connection()
        rows = conn.execute("SELECT * FROM services_catalog ORDER BY name").fetchall()
        conn.close()
        for row in rows:
            self._add_row(row)

    def _add_row(self, row):
        is_sel = (self.selected_id == row["id"])
        bg = "#FFF3E0" if is_sel else WHITE
        rf = ctk.CTkFrame(self.list_frame, fg_color=bg, corner_radius=0, height=36, cursor="hand2")
        rf.pack(fill="x")
        rf.pack_propagate(False)
        ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x", side="bottom")
        ctk.CTkLabel(rf, text=row["name"], font=("Segoe UI", 11),
                     text_color=MAROON if is_sel else TEXT_DARK,
                     width=200, anchor="w").pack(side="left", padx=6)
        ctk.CTkLabel(rf, text=format_currency(row["default_rate"]), font=("Segoe UI", 11),
                     text_color=TEXT_MED, width=120, anchor="w").pack(side="left", padx=4)
        ctk.CTkLabel(rf, text=row["unit"], font=("Segoe UI", 11),
                     text_color=TEXT_LIGHT, width=100, anchor="w").pack(side="left", padx=4)
        rf.bind("<Button-1>", lambda e, rid=row["id"]: self.select_service(rid))
        for child in rf.winfo_children():
            child.bind("<Button-1>", lambda e, rid=row["id"]: self.select_service(rid))

    def select_service(self, sid):
        self.selected_id = sid
        conn = get_connection()
        row = conn.execute("SELECT * FROM services_catalog WHERE id = ?", (sid,)).fetchone()
        conn.close()
        self.form_title.configure(text="Edit Service")
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, row["name"])
        self.rate_entry.delete(0, "end")
        self.rate_entry.insert(0, str(int(row["default_rate"])))
        self.unit_var.set(row["unit"])
        self.load_services()

    def new_service(self):
        self.selected_id = None
        self.form_title.configure(text="Add New Service")
        self.name_entry.delete(0, "end")
        self.rate_entry.delete(0, "end")
        self.unit_var.set("Event")
        self.load_services()

    def save_service(self):
        name = self.name_entry.get().strip()
        if not name:
            show_message(self, "Error", "Service name is required.", "error")
            return
        try:
            rate = float(self.rate_entry.get() or 0)
        except:
            rate = 0
        unit = self.unit_var.get()
        conn = get_connection()
        try:
            if self.selected_id:
                conn.execute("UPDATE services_catalog SET name=?, default_rate=?, unit=? WHERE id=?",
                             (name, rate, unit, self.selected_id))
            else:
                conn.execute("INSERT INTO services_catalog (name, default_rate, unit) VALUES (?, ?, ?)",
                             (name, rate, unit))
            conn.commit()
            show_message(self, "Success", "Service saved successfully!", "success")
            self.new_service()
        except Exception as e:
            if "UNIQUE" in str(e):
                show_message(self, "Error", "A service with this name already exists.", "error")
            else:
                show_message(self, "Error", str(e), "error")
        finally:
            conn.close()

    def delete_service(self):
        if not self.selected_id:
            show_message(self, "Info", "Please select a service to delete.", "info")
            return
        if ask_confirm(self, "Delete Service", "Delete this service from catalog?"):
            conn = get_connection()
            conn.execute("DELETE FROM services_catalog WHERE id = ?", (self.selected_id,))
            conn.commit()
            conn.close()
            self.new_service()

    def refresh(self):
        self.load_services()
