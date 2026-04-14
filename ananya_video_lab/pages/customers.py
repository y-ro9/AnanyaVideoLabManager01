import customtkinter as ctk
from utils.helpers import *
from database import get_connection


class CustomersPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.selected_id = None
        self._build()

    def _build(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="👥  Customer Management",
                     font=("Segoe UI", 18, "bold"), text_color=WHITE).pack(side="left", padx=20, pady=12)

        # Body: split left list / right form
        body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        body.pack(fill="both", expand=True, padx=0, pady=0)
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=3)
        body.rowconfigure(0, weight=1)

        self._build_list(body)
        self._build_form(body)
        self.load_customers()

    def _build_list(self, parent):
        left = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=0,
                             border_width=0)
        left.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=12)

        # Search bar
        sf = ctk.CTkFrame(left, fg_color="#F5F5F5", corner_radius=0, height=48)
        sf.pack(fill="x")
        sf.pack_propagate(False)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.load_customers())
        search_entry = ctk.CTkEntry(sf, textvariable=self.search_var,
                                     placeholder_text="🔍 Search by name or phone...",
                                     fg_color=WHITE, border_color=BORDER,
                                     font=("Segoe UI", 12), width=300)
        search_entry.pack(side="left", padx=12, pady=10, fill="x", expand=True)

        ctk.CTkButton(sf, text="+ New", fg_color=MAROON, hover_color=MAROON_DARK,
                      text_color=WHITE, font=("Segoe UI", 12, "bold"),
                      width=80, command=self.new_customer).pack(side="right", padx=8, pady=8)

        # List header
        lh = ctk.CTkFrame(left, fg_color="#F0F0F0", corner_radius=0, height=32)
        lh.pack(fill="x")
        lh.pack_propagate(False)
        for txt, w in [("Name", 160), ("Phone", 120), ("Balance", 90)]:
            ctk.CTkLabel(lh, text=txt, font=("Segoe UI", 11, "bold"),
                         text_color=TEXT_DARK, width=w, anchor="w").pack(side="left", padx=8)

        # Scrollable list
        self.list_frame = ctk.CTkScrollableFrame(left, fg_color=WHITE, corner_radius=0)
        self.list_frame.pack(fill="both", expand=True)

    def _build_form(self, parent):
        right = ctk.CTkScrollableFrame(parent, fg_color=WHITE, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=12)

        # Form header
        fh = ctk.CTkFrame(right, fg_color="#F5F5F5", corner_radius=0, height=44)
        fh.pack(fill="x")
        fh.pack_propagate(False)
        self.form_title = ctk.CTkLabel(fh, text="Add New Customer",
                                        font=("Segoe UI", 14, "bold"), text_color=MAROON)
        self.form_title.pack(side="left", padx=16, pady=10)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=10)

        self.fields = {}
        field_defs = [
            ("full_name", "Full Name *", True),
            ("primary_phone", "Primary Phone * (Unique)", True),
            ("alternate_phone", "Alternate Phone", False),
            ("email", "Email Address", False),
            ("address", "Address", False),
        ]
        for key, label, required in field_defs:
            ctk.CTkLabel(form, text=label, font=("Segoe UI", 12, "bold"),
                         text_color=MAROON if required else TEXT_DARK,
                         anchor="w").pack(fill="x", pady=(10, 2))
            if key == "address":
                entry = ctk.CTkTextbox(form, height=60, fg_color=WHITE,
                                        border_color=BORDER, border_width=1,
                                        font=("Segoe UI", 12), text_color=TEXT_DARK)
            else:
                entry = ctk.CTkEntry(form, placeholder_text=f"Enter {label.replace(' *','').replace(' (Unique)','')}",
                                      fg_color=WHITE, border_color=BORDER,
                                      font=("Segoe UI", 12), text_color=TEXT_DARK, height=36)
            entry.pack(fill="x")
            self.fields[key] = entry

        ctk.CTkLabel(form, text="Notes", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))
        self.notes_box = ctk.CTkTextbox(form, height=80, fg_color=WHITE,
                                         border_color=BORDER, border_width=1,
                                         font=("Segoe UI", 12), text_color=TEXT_DARK)
        self.notes_box.pack(fill="x")

        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=16)

        self.save_btn = ctk.CTkButton(btn_frame, text="💾 Save Customer",
                                       fg_color=MAROON, hover_color=MAROON_DARK,
                                       text_color=WHITE, font=("Segoe UI", 13, "bold"),
                                       width=160, height=40, command=self.save_customer)
        self.save_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(btn_frame, text="🗑 Delete", fg_color="#D32F2F", hover_color="#B71C1C",
                      text_color=WHITE, font=("Segoe UI", 12), width=100, height=40,
                      command=self.delete_customer).pack(side="left", padx=(0, 8))

        ctk.CTkButton(btn_frame, text="✕ Clear", fg_color="#CCCCCC", hover_color="#AAAAAA",
                      text_color=TEXT_DARK, font=("Segoe UI", 12), width=90, height=40,
                      command=self.new_customer).pack(side="left")

        # Bookings info for selected customer
        self.bookings_info = ctk.CTkLabel(form, text="", font=("Segoe UI", 11),
                                           text_color=INFO, anchor="w", wraplength=400)
        self.bookings_info.pack(fill="x", pady=(0, 10))

    def load_customers(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        q = self.search_var.get().strip()
        conn = get_connection()
        if q:
            rows = conn.execute("""
                SELECT c.id, c.full_name, c.primary_phone,
                       COALESCE(SUM(b.balance),0) as total_balance
                FROM customers c LEFT JOIN bookings b ON b.customer_id = c.id
                WHERE c.full_name LIKE ? OR c.primary_phone LIKE ?
                GROUP BY c.id ORDER BY c.full_name
            """, (f"%{q}%", f"%{q}%")).fetchall()
        else:
            rows = conn.execute("""
                SELECT c.id, c.full_name, c.primary_phone,
                       COALESCE(SUM(b.balance),0) as total_balance
                FROM customers c LEFT JOIN bookings b ON b.customer_id = c.id
                GROUP BY c.id ORDER BY c.full_name
            """).fetchall()
        conn.close()

        for row in rows:
            self._add_list_row(row)

    def _add_list_row(self, row):
        is_sel = (self.selected_id == row["id"])
        bg = "#FFF3E0" if is_sel else WHITE
        rf = ctk.CTkFrame(self.list_frame, fg_color=bg, corner_radius=0, height=38, cursor="hand2")
        rf.pack(fill="x")
        rf.pack_propagate(False)
        ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x", side="bottom")

        ctk.CTkLabel(rf, text=row["full_name"], font=("Segoe UI", 12),
                     text_color=MAROON if is_sel else TEXT_DARK,
                     width=160, anchor="w").pack(side="left", padx=8)
        ctk.CTkLabel(rf, text=row["primary_phone"], font=("Segoe UI", 11),
                     text_color=TEXT_MED, width=120, anchor="w").pack(side="left", padx=4)
        bal_color = WARN if row["total_balance"] > 0 else SUCCESS
        ctk.CTkLabel(rf, text=format_currency(row["total_balance"]), font=("Segoe UI", 11, "bold"),
                     text_color=bal_color, width=90, anchor="w").pack(side="left", padx=4)

        rf.bind("<Button-1>", lambda e, rid=row["id"]: self.select_customer(rid))
        for child in rf.winfo_children():
            child.bind("<Button-1>", lambda e, rid=row["id"]: self.select_customer(rid))

    def select_customer(self, cid):
        self.selected_id = cid
        conn = get_connection()
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (cid,)).fetchone()
        bookings = conn.execute(
            "SELECT COUNT(*) as cnt, COALESCE(SUM(balance),0) as bal FROM bookings WHERE customer_id = ?",
            (cid,)).fetchone()
        conn.close()

        self.form_title.configure(text="Edit Customer")
        self._set_field("full_name", row["full_name"])
        self._set_field("primary_phone", row["primary_phone"])
        self._set_field("alternate_phone", row["alternate_phone"] or "")
        self._set_field("email", row["email"] or "")
        self._set_field("address", row["address"] or "")
        self.notes_box.delete("1.0", "end")
        self.notes_box.insert("1.0", row["notes"] or "")

        info = f"📋 {bookings['cnt']} booking(s) | Pending: {format_currency(bookings['bal'])}"
        self.bookings_info.configure(text=info)
        self.load_customers()

    def _set_field(self, key, val):
        w = self.fields[key]
        if isinstance(w, ctk.CTkTextbox):
            w.delete("1.0", "end")
            w.insert("1.0", val)
        else:
            w.delete(0, "end")
            w.insert(0, val)

    def _get_field(self, key):
        w = self.fields[key]
        if isinstance(w, ctk.CTkTextbox):
            return w.get("1.0", "end").strip()
        return w.get().strip()

    def new_customer(self):
        self.selected_id = None
        self.form_title.configure(text="Add New Customer")
        for key in self.fields:
            self._set_field(key, "")
        self.notes_box.delete("1.0", "end")
        self.bookings_info.configure(text="")
        self.load_customers()

    def save_customer(self):
        name = self._get_field("full_name")
        phone = self._get_field("primary_phone")
        if not name or not phone:
            show_message(self, "Validation Error", "Full Name and Primary Phone are required.", "error")
            return

        alt_phone = self._get_field("alternate_phone")
        email = self._get_field("email")
        address = self._get_field("address")
        notes = self.notes_box.get("1.0", "end").strip()

        conn = get_connection()
        try:
            if self.selected_id:
                conn.execute("""UPDATE customers SET full_name=?, primary_phone=?, alternate_phone=?,
                    email=?, address=?, notes=? WHERE id=?""",
                    (name, phone, alt_phone, email, address, notes, self.selected_id))
                conn.commit()
                show_message(self, "Success", "Customer updated successfully!", "success")
            else:
                conn.execute("""INSERT INTO customers (full_name, primary_phone, alternate_phone, email, address, notes)
                    VALUES (?, ?, ?, ?, ?, ?)""", (name, phone, alt_phone, email, address, notes))
                conn.commit()
                show_message(self, "Success", "Customer added successfully!", "success")
                self.new_customer()
        except Exception as e:
            if "UNIQUE" in str(e):
                show_message(self, "Error", "This phone number is already registered!", "error")
            else:
                show_message(self, "Error", str(e), "error")
        finally:
            conn.close()
        self.load_customers()

    def delete_customer(self):
        if not self.selected_id:
            show_message(self, "Info", "Please select a customer to delete.", "info")
            return
        if ask_confirm(self, "Delete Customer", "This will delete the customer and ALL their bookings. Are you sure?"):
            conn = get_connection()
            conn.execute("DELETE FROM customers WHERE id = ?", (self.selected_id,))
            conn.commit()
            conn.close()
            self.new_customer()
            show_message(self, "Deleted", "Customer deleted successfully.", "success")

    def refresh(self):
        self.load_customers()
