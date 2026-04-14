import customtkinter as ctk
from utils.helpers import *
from database import get_connection, generate_booking_id


class BookingFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, app, booking_id=None):
        super().__init__(parent)
        self.app = app
        self.booking_db_id = booking_id
        self.sub_event_frames = []
        self.title("New Booking" if not booking_id else "Edit Booking")
        w, h = 1100, 780
        self.geometry(f"{w}x{h}")
        self.resizable(True, True)
        center_window(self, w, h)
        self.grab_set()
        self.focus_set()
        self._build()
        if booking_id:
            self._load_booking(booking_id)

    def _build(self):
        # Top bar
        top = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=52)
        top.pack(fill="x")
        top.pack_propagate(False)
        self.title_lbl = ctk.CTkLabel(top, text="New Booking",
                                       font=("Segoe UI", 16, "bold"), text_color=WHITE)
        self.title_lbl.pack(side="left", padx=20, pady=12)
        ctk.CTkButton(top, text="💾 Save Booking", fg_color=GOLD, hover_color="#B8960C",
                      text_color=TEXT_DARK, font=("Segoe UI", 12, "bold"),
                      width=150, command=self.save_booking).pack(side="right", padx=12, pady=8)
        ctk.CTkButton(top, text="✕ Cancel", fg_color="#555", hover_color="#333",
                      text_color=WHITE, font=("Segoe UI", 12), width=90,
                      command=self.destroy).pack(side="right", padx=4, pady=8)

        # Main scroll
        self.main_scroll = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.main_scroll.pack(fill="both", expand=True)

        # Booking info section
        section_header(self.main_scroll, "📋  Booking Information")

        info_frame = ctk.CTkFrame(self.main_scroll, fg_color=WHITE, corner_radius=8,
                                   border_width=1, border_color=BORDER)
        info_frame.pack(fill="x", padx=16, pady=(0, 8))

        row1 = ctk.CTkFrame(info_frame, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=(12, 6))

        # Customer selection
        ctk.CTkLabel(row1, text="Customer *", font=("Segoe UI", 12, "bold"),
                     text_color=MAROON, width=120, anchor="w").pack(side="left")
        self.customer_var = ctk.StringVar()
        self.customer_options = self._get_customer_options()
        self.customer_menu = ctk.CTkOptionMenu(row1, values=self.customer_options,
                                                variable=self.customer_var,
                                                fg_color=WHITE, button_color=MAROON,
                                                button_hover_color=MAROON_DARK,
                                                text_color=TEXT_DARK, font=("Segoe UI", 12),
                                                width=260)
        self.customer_menu.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(row1, text="Booking Date *", font=("Segoe UI", 12, "bold"),
                     text_color=MAROON, width=120, anchor="w").pack(side="left")
        self.booking_date = ctk.CTkEntry(row1, placeholder_text="YYYY-MM-DD",
                                          fg_color=WHITE, border_color=BORDER,
                                          font=("Segoe UI", 12), text_color=TEXT_DARK, width=140)
        self.booking_date.pack(side="left", padx=(0, 20))
        self.booking_date.insert(0, today_str())

        ctk.CTkLabel(row1, text="Status", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, width=60, anchor="w").pack(side="left")
        self.status_var = ctk.StringVar(value="Confirmed")
        ctk.CTkOptionMenu(row1, values=["Confirmed", "Completed", "Cancelled", "On Hold"],
                          variable=self.status_var, fg_color=WHITE, button_color=MAROON,
                          button_hover_color=MAROON_DARK, text_color=TEXT_DARK,
                          font=("Segoe UI", 12), width=140).pack(side="left")

        row2 = ctk.CTkFrame(info_frame, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(row2, text="Booking ID", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, width=120, anchor="w").pack(side="left")
        self.booking_id_var = ctk.StringVar(value=generate_booking_id())
        self.bid_label = ctk.CTkLabel(row2, textvariable=self.booking_id_var,
                                       font=("Segoe UI", 13, "bold"), text_color=MAROON)
        self.bid_label.pack(side="left", padx=(0, 30))

        ctk.CTkLabel(row2, text="Advance Paid (₹)", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, width=130, anchor="w").pack(side="left")
        self.advance_entry = ctk.CTkEntry(row2, placeholder_text="0",
                                           fg_color=WHITE, border_color=BORDER,
                                           font=("Segoe UI", 12), text_color=TEXT_DARK, width=120)
        self.advance_entry.pack(side="left", padx=(0, 20))
        self.advance_entry.insert(0, "0")
        self.advance_entry.bind("<KeyRelease>", lambda e: self._update_totals())

        ctk.CTkLabel(row2, text="Remarks", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK, width=80, anchor="w").pack(side="left")
        self.remarks_entry = ctk.CTkEntry(row2, placeholder_text="Optional remarks",
                                           fg_color=WHITE, border_color=BORDER,
                                           font=("Segoe UI", 12), text_color=TEXT_DARK, width=260)
        self.remarks_entry.pack(side="left")

        # Totals bar
        totals_frame = ctk.CTkFrame(info_frame, fg_color="#FFF8E1", corner_radius=6,
                                     border_width=1, border_color=GOLD)
        totals_frame.pack(fill="x", padx=16, pady=(0, 12))
        tf = ctk.CTkFrame(totals_frame, fg_color="transparent")
        tf.pack(pady=8, padx=16, fill="x")

        ctk.CTkLabel(tf, text="Grand Total:", font=("Segoe UI", 13, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.total_lbl = ctk.CTkLabel(tf, text="₹0", font=("Segoe UI", 16, "bold"),
                                       text_color=MAROON)
        self.total_lbl.pack(side="left", padx=(0, 30))

        ctk.CTkLabel(tf, text="Advance:", font=("Segoe UI", 13, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.adv_lbl = ctk.CTkLabel(tf, text="₹0", font=("Segoe UI", 14, "bold"),
                                     text_color=SUCCESS)
        self.adv_lbl.pack(side="left", padx=(0, 30))

        ctk.CTkLabel(tf, text="Balance:", font=("Segoe UI", 13, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.bal_lbl = ctk.CTkLabel(tf, text="₹0", font=("Segoe UI", 16, "bold"),
                                     text_color=WARN)
        self.bal_lbl.pack(side="left")

        # Sub-events
        section_header(self.main_scroll, "🎉  Sub-Events & Services")
        self.events_container = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        self.events_container.pack(fill="x", padx=16, pady=(0, 8))

        add_btn = ctk.CTkButton(self.main_scroll, text="+ Add Sub-Event",
                                 fg_color=SUCCESS, hover_color="#1B5E20",
                                 text_color=WHITE, font=("Segoe UI", 12, "bold"),
                                 width=160, command=self.add_sub_event)
        add_btn.pack(padx=16, pady=8, anchor="w")

        self.add_sub_event()

    def _get_customer_options(self):
        conn = get_connection()
        rows = conn.execute("SELECT full_name, primary_phone FROM customers ORDER BY full_name").fetchall()
        conn.close()
        return [f"{r['full_name']} ({r['primary_phone']})" for r in rows] or ["No customers found"]

    def add_sub_event(self, data=None):
        idx = len(self.sub_event_frames)
        frame = SubEventFrame(self.events_container, self, idx, data)
        frame.pack(fill="x", pady=4)
        self.sub_event_frames.append(frame)
        self._update_totals()

    def remove_sub_event(self, frame):
        if len(self.sub_event_frames) <= 1:
            show_message(self, "Info", "At least one sub-event is required.", "info")
            return
        self.sub_event_frames.remove(frame)
        frame.destroy()
        self._update_totals()

    def _update_totals(self):
        total = sum(f.get_total() for f in self.sub_event_frames)
        try:
            adv = float(self.advance_entry.get() or 0)
        except:
            adv = 0
        bal = total - adv
        self.total_lbl.configure(text=format_currency(total))
        self.adv_lbl.configure(text=format_currency(adv))
        self.bal_lbl.configure(text=format_currency(max(0, bal)))

    def _load_booking(self, bid):
        conn = get_connection()
        b = conn.execute("""
            SELECT b.*, c.full_name, c.primary_phone FROM bookings b
            JOIN customers c ON b.customer_id = c.id WHERE b.id = ?
        """, (bid,)).fetchone()
        if not b:
            conn.close()
            return

        self.title_lbl.configure(text=f"Edit Booking — {b['booking_id']}")
        self.booking_id_var.set(b["booking_id"])

        # Set customer
        cust_str = f"{b['full_name']} ({b['primary_phone']})"
        if cust_str in self.customer_options:
            self.customer_var.set(cust_str)

        self.booking_date.delete(0, "end")
        self.booking_date.insert(0, b["booking_date"])
        self.status_var.set(b["status"])
        self.advance_entry.delete(0, "end")
        self.advance_entry.insert(0, str(int(b["advance_paid"])))
        self.remarks_entry.delete(0, "end")
        self.remarks_entry.insert(0, b["remarks"] or "")

        # Load sub-events
        sub_events = conn.execute(
            "SELECT * FROM sub_events WHERE booking_id = ? ORDER BY id", (bid,)).fetchall()

        # Clear default sub-event
        for f in self.sub_event_frames:
            f.destroy()
        self.sub_event_frames.clear()

        for se in sub_events:
            services = conn.execute(
                "SELECT * FROM booking_services WHERE sub_event_id = ? ORDER BY id", (se["id"],)).fetchall()
            self.add_sub_event({"event": se, "services": services})

        conn.close()
        self._update_totals()

    def save_booking(self):
        # Validate
        cust_str = self.customer_var.get()
        if not cust_str or cust_str == "No customers found":
            show_message(self, "Error", "Please select a customer.", "error")
            return
        bdate = self.booking_date.get().strip()
        if not bdate:
            show_message(self, "Error", "Please enter booking date.", "error")
            return

        # Get customer id
        phone = cust_str.split("(")[-1].rstrip(")")
        conn = get_connection()
        cust = conn.execute("SELECT id FROM customers WHERE primary_phone = ?", (phone,)).fetchone()
        if not cust:
            conn.close()
            show_message(self, "Error", "Customer not found.", "error")
            return

        total = sum(f.get_total() for f in self.sub_event_frames)
        try:
            adv = float(self.advance_entry.get() or 0)
        except:
            adv = 0
        bal = max(0, total - adv)
        bid_str = self.booking_id_var.get()
        status = self.status_var.get()
        remarks = self.remarks_entry.get().strip()

        try:
            if self.booking_db_id:
                conn.execute("""UPDATE bookings SET customer_id=?, booking_date=?, total_amount=?,
                    advance_paid=?, balance=?, status=?, remarks=? WHERE id=?""",
                    (cust["id"], bdate, total, adv, bal, status, remarks, self.booking_db_id))
                conn.execute("DELETE FROM sub_events WHERE booking_id = ?", (self.booking_db_id,))
                db_bid = self.booking_db_id
            else:
                cur = conn.execute("""INSERT INTO bookings (booking_id, customer_id, booking_date,
                    total_amount, advance_paid, balance, status, remarks)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (bid_str, cust["id"], bdate, total, adv, bal, status, remarks))
                db_bid = cur.lastrowid

            for f in self.sub_event_frames:
                se_data = f.get_data()
                cur2 = conn.execute("""INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (db_bid, se_data["event_type"], se_data["event_date"],
                     se_data["venue"], se_data["start_time"], se_data["end_time"]))
                se_id = cur2.lastrowid
                for svc in se_data["services"]:
                    conn.execute("""INSERT INTO booking_services
                        (sub_event_id, service_name, quantity, rate, subtotal,
                         is_karizma, karizma_pages, karizma_photos_per_page,
                         karizma_page_type, karizma_price_per_page)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (se_id, svc["name"], svc["qty"], svc["rate"], svc["subtotal"],
                         svc["is_karizma"], svc.get("k_pages"), svc.get("k_ppp"),
                         svc.get("k_ptype"), svc.get("k_ppp_price")))

            conn.commit()
            show_message(self, "Success", f"Booking {bid_str} saved successfully!", "success")
            self.destroy()
        except Exception as e:
            conn.rollback()
            show_message(self, "Error", str(e), "error")
        finally:
            conn.close()


class SubEventFrame(ctk.CTkFrame):
    def __init__(self, parent, form, idx, data=None):
        super().__init__(parent, fg_color=WHITE, corner_radius=8,
                         border_width=1, border_color=BORDER)
        self.form = form
        self.idx = idx
        self.service_rows = []
        self._build(data)

    def _build(self, data=None):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="#F5F5F5", corner_radius=0, height=40)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        self.event_num_lbl = ctk.CTkLabel(hdr, text=f"Sub-Event #{self.idx + 1}",
                                           font=("Segoe UI", 12, "bold"), text_color=MAROON)
        self.event_num_lbl.pack(side="left", padx=12, pady=8)

        ctk.CTkButton(hdr, text="🗑 Remove", fg_color="#D32F2F", hover_color="#B71C1C",
                      text_color=WHITE, font=("Segoe UI", 10), width=90, height=28,
                      command=lambda: self.form.remove_sub_event(self)).pack(side="right", padx=8, pady=6)

        # Event details row
        det = ctk.CTkFrame(self, fg_color="transparent")
        det.pack(fill="x", padx=12, pady=8)

        conn = get_connection()
        event_types = [r["name"] for r in conn.execute("SELECT name FROM event_types ORDER BY id").fetchall()]
        conn.close()

        ctk.CTkLabel(det, text="Event Type:", font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_DARK, width=90, anchor="w").pack(side="left")
        self.event_type_var = ctk.StringVar(value=event_types[0] if event_types else "Wedding Day")
        self.event_type_menu = ctk.CTkOptionMenu(det, values=event_types,
                                                  variable=self.event_type_var,
                                                  fg_color=WHITE, button_color=MAROON,
                                                  button_hover_color=MAROON_DARK,
                                                  text_color=TEXT_DARK, font=("Segoe UI", 11), width=160)
        self.event_type_menu.pack(side="left", padx=(0, 12))

        ctk.CTkButton(det, text="+Type", fg_color="#555", hover_color="#333",
                      text_color=WHITE, font=("Segoe UI", 9), width=56, height=28,
                      command=self._add_event_type).pack(side="left", padx=(0, 16))

        ctk.CTkLabel(det, text="Date:", font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_DARK, width=40, anchor="w").pack(side="left")
        self.event_date = ctk.CTkEntry(det, placeholder_text="YYYY-MM-DD",
                                        fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 11), text_color=TEXT_DARK, width=120)
        self.event_date.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(det, text="Venue:", font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_DARK, width=50, anchor="w").pack(side="left")
        self.venue = ctk.CTkEntry(det, placeholder_text="Venue name",
                                   fg_color=WHITE, border_color=BORDER,
                                   font=("Segoe UI", 11), text_color=TEXT_DARK, width=200)
        self.venue.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(det, text="Time:", font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_DARK, width=40, anchor="w").pack(side="left")
        self.start_time = ctk.CTkEntry(det, placeholder_text="HH:MM",
                                        fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 11), text_color=TEXT_DARK, width=70)
        self.start_time.pack(side="left", padx=(0, 4))
        ctk.CTkLabel(det, text="to", font=("Segoe UI", 11), text_color=TEXT_MED).pack(side="left", padx=2)
        self.end_time = ctk.CTkEntry(det, placeholder_text="HH:MM",
                                      fg_color=WHITE, border_color=BORDER,
                                      font=("Segoe UI", 11), text_color=TEXT_DARK, width=70)
        self.end_time.pack(side="left", padx=(4, 0))

        # Services table header
        svc_hdr = ctk.CTkFrame(self, fg_color="#F0F0F0", corner_radius=0, height=30)
        svc_hdr.pack(fill="x", padx=12)
        svc_hdr.pack_propagate(False)
        for txt, w in [("Service", 220), ("Qty", 60), ("Rate (₹)", 100), ("Subtotal", 110), ("Karizma?", 80), ("Action", 60)]:
            ctk.CTkLabel(svc_hdr, text=txt, font=("Segoe UI", 10, "bold"),
                         text_color=TEXT_DARK, width=w, anchor="w").pack(side="left", padx=4)

        # Services container
        self.svc_container = ctk.CTkFrame(self, fg_color="transparent")
        self.svc_container.pack(fill="x", padx=12, pady=4)

        # Subtotal row
        sub_row = ctk.CTkFrame(self, fg_color="#FFF3E0", corner_radius=0, height=30)
        sub_row.pack(fill="x", padx=12, pady=(0, 8))
        sub_row.pack_propagate(False)
        ctk.CTkLabel(sub_row, text="Sub-Event Total:", font=("Segoe UI", 11, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=12, pady=4)
        self.subtotal_lbl = ctk.CTkLabel(sub_row, text="₹0",
                                          font=("Segoe UI", 13, "bold"), text_color=MAROON)
        self.subtotal_lbl.pack(side="left", padx=8)

        ctk.CTkButton(self, text="+ Add Service", fg_color="#1565C0", hover_color="#0D47A1",
                      text_color=WHITE, font=("Segoe UI", 10, "bold"), width=120, height=28,
                      command=self.add_service_row).pack(padx=12, pady=(0, 10), anchor="w")

        # Load data if editing
        if data:
            ev = data["event"]
            self.event_type_var.set(ev["event_type"])
            if ev["event_date"]:
                self.event_date.insert(0, ev["event_date"])
            if ev["venue"]:
                self.venue.insert(0, ev["venue"])
            if ev["start_time"]:
                self.start_time.insert(0, ev["start_time"])
            if ev["end_time"]:
                self.end_time.insert(0, ev["end_time"])
            for svc in data["services"]:
                self.add_service_row(svc)
        else:
            self.add_service_row()

    def _add_event_type(self):
        dialog = ctk.CTkInputDialog(text="Enter new event type name:", title="Add Event Type")
        val = dialog.get_input()
        if val and val.strip():
            conn = get_connection()
            try:
                conn.execute("INSERT OR IGNORE INTO event_types (name) VALUES (?)", (val.strip(),))
                conn.commit()
            finally:
                conn.close()
            # Refresh menu
            conn = get_connection()
            types = [r["name"] for r in conn.execute("SELECT name FROM event_types ORDER BY id").fetchall()]
            conn.close()
            self.event_type_menu.configure(values=types)
            self.event_type_var.set(val.strip())

    def add_service_row(self, svc_data=None):
        row = ServiceRow(self.svc_container, self, svc_data)
        row.pack(fill="x", pady=2)
        self.service_rows.append(row)
        self._update_subtotal()

    def remove_service_row(self, row):
        self.service_rows.remove(row)
        row.destroy()
        self._update_subtotal()

    def _update_subtotal(self):
        total = self.get_total()
        self.subtotal_lbl.configure(text=format_currency(total))
        self.form._update_totals()

    def get_total(self):
        return sum(r.get_subtotal() for r in self.service_rows)

    def get_data(self):
        return {
            "event_type": self.event_type_var.get(),
            "event_date": self.event_date.get().strip(),
            "venue": self.venue.get().strip(),
            "start_time": self.start_time.get().strip(),
            "end_time": self.end_time.get().strip(),
            "services": [r.get_data() for r in self.service_rows],
        }


class ServiceRow(ctk.CTkFrame):
    def __init__(self, parent, sub_event_frame, data=None):
        super().__init__(parent, fg_color="transparent", height=32)
        self.sub_event_frame = sub_event_frame
        self.is_karizma = ctk.BooleanVar(value=False)
        self.karizma_frame = None
        self._build(data)

    def _build(self, data=None):
        conn = get_connection()
        services = [r["name"] for r in conn.execute("SELECT name FROM services_catalog ORDER BY name").fetchall()]
        rates_map = {r["name"]: r["default_rate"] for r in conn.execute("SELECT name, default_rate FROM services_catalog").fetchall()}
        conn.close()

        self.rates_map = rates_map

        # Service name
        self.svc_var = ctk.StringVar(value=services[0] if services else "")
        self.svc_menu = ctk.CTkOptionMenu(self, values=services, variable=self.svc_var,
                                           fg_color=WHITE, button_color="#555",
                                           button_hover_color="#333",
                                           text_color=TEXT_DARK, font=("Segoe UI", 11),
                                           width=220, command=self._on_service_change)
        self.svc_menu.pack(side="left", padx=(0, 4))

        # Qty
        self.qty_var = ctk.StringVar(value="1")
        self.qty_entry = ctk.CTkEntry(self, textvariable=self.qty_var,
                                       fg_color=WHITE, border_color=BORDER,
                                       font=("Segoe UI", 11), text_color=TEXT_DARK, width=60)
        self.qty_entry.pack(side="left", padx=4)
        self.qty_var.trace_add("write", lambda *a: self._calc())

        # Rate
        self.rate_var = ctk.StringVar(value="0")
        self.rate_entry = ctk.CTkEntry(self, textvariable=self.rate_var,
                                        fg_color=WHITE, border_color=BORDER,
                                        font=("Segoe UI", 11), text_color=TEXT_DARK, width=100)
        self.rate_entry.pack(side="left", padx=4)
        self.rate_var.trace_add("write", lambda *a: self._calc())

        # Subtotal
        self.subtotal_lbl = ctk.CTkLabel(self, text="₹0",
                                          font=("Segoe UI", 11, "bold"), text_color=SUCCESS, width=110)
        self.subtotal_lbl.pack(side="left", padx=4)

        # Karizma checkbox
        self.k_cb = ctk.CTkCheckBox(self, text="Karizma", variable=self.is_karizma,
                                     fg_color=MAROON, hover_color=MAROON_DARK,
                                     text_color=TEXT_DARK, font=("Segoe UI", 10),
                                     width=80, command=self._toggle_karizma)
        self.k_cb.pack(side="left", padx=4)

        # Remove btn
        ctk.CTkButton(self, text="✕", fg_color="#D32F2F", hover_color="#B71C1C",
                      text_color=WHITE, font=("Segoe UI", 10, "bold"), width=32, height=28,
                      command=lambda: self.sub_event_frame.remove_service_row(self)).pack(side="left", padx=4)

        # Load data
        if data:
            if data["service_name"] in services:
                self.svc_var.set(data["service_name"])
            self.qty_var.set(str(data["quantity"]))
            self.rate_var.set(str(int(data["rate"])))
            if data["is_karizma"]:
                self.is_karizma.set(True)
                self._toggle_karizma(data)
        else:
            self._on_service_change(self.svc_var.get())

    def _on_service_change(self, name):
        rate = self.rates_map.get(name, 0)
        self.rate_var.set(str(int(rate)))
        if name == "Karizma Album":
            self.is_karizma.set(True)
            self._toggle_karizma()
        else:
            self.is_karizma.set(False)
            if self.karizma_frame:
                self.karizma_frame.destroy()
                self.karizma_frame = None
        self._calc()

    def _toggle_karizma(self, data=None):
        if self.is_karizma.get():
            if self.karizma_frame:
                return
            self.karizma_frame = KarizmaFrame(self.sub_event_frame.svc_container, self, data)
            self.karizma_frame.pack(fill="x", pady=2, padx=20)
        else:
            if self.karizma_frame:
                self.karizma_frame.destroy()
                self.karizma_frame = None
        self._calc()

    def _calc(self):
        try:
            qty = float(self.qty_var.get() or 1)
            rate = float(self.rate_var.get() or 0)
            subtotal = qty * rate
        except:
            subtotal = 0
        self.subtotal_lbl.configure(text=format_currency(subtotal))
        self.sub_event_frame._update_subtotal()

    def get_subtotal(self):
        try:
            qty = float(self.qty_var.get() or 1)
            rate = float(self.rate_var.get() or 0)
            if self.is_karizma.get() and self.karizma_frame:
                return self.karizma_frame.get_total()
            return qty * rate
        except:
            return 0

    def get_data(self):
        k_data = {}
        if self.is_karizma.get() and self.karizma_frame:
            k_data = self.karizma_frame.get_data()
        return {
            "name": self.svc_var.get(),
            "qty": float(self.qty_var.get() or 1),
            "rate": float(self.rate_var.get() or 0),
            "subtotal": self.get_subtotal(),
            "is_karizma": 1 if self.is_karizma.get() else 0,
            "k_pages": k_data.get("pages"),
            "k_ppp": k_data.get("photos_per_page"),
            "k_ptype": k_data.get("page_type"),
            "k_ppp_price": k_data.get("price_per_page"),
        }


class KarizmaFrame(ctk.CTkFrame):
    def __init__(self, parent, service_row, data=None):
        super().__init__(parent, fg_color="#FFF8E1", corner_radius=6,
                         border_width=1, border_color=GOLD)
        self.service_row = service_row
        self._build(data)

    def _build(self, data=None):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=10, pady=6)

        ctk.CTkLabel(f, text="📖 Karizma Album Details:",
                     font=("Segoe UI", 11, "bold"), text_color=GOLD).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(f, text="Pages:", font=("Segoe UI", 10), text_color=TEXT_DARK).pack(side="left")
        self.pages_var = ctk.StringVar(value="32")
        ctk.CTkEntry(f, textvariable=self.pages_var, width=55,
                     fg_color=WHITE, border_color=BORDER, font=("Segoe UI", 10),
                     text_color=TEXT_DARK).pack(side="left", padx=(2, 8))
        self.pages_var.trace_add("write", lambda *a: self._calc())

        ctk.CTkLabel(f, text="Photos/Page:", font=("Segoe UI", 10), text_color=TEXT_DARK).pack(side="left")
        self.ppp_var = ctk.StringVar(value="8")
        ctk.CTkOptionMenu(f, values=["7", "8", "9", "10", "12"],
                          variable=self.ppp_var, fg_color=WHITE, button_color="#888",
                          text_color=TEXT_DARK, font=("Segoe UI", 10), width=70).pack(side="left", padx=(2, 8))

        ctk.CTkLabel(f, text="Page Type:", font=("Segoe UI", 10), text_color=TEXT_DARK).pack(side="left")
        self.ptype_var = ctk.StringVar(value="Acrylic")
        ctk.CTkOptionMenu(f, values=["Acrylic", "Emboss", "Glossy", "Matt", "Velvet", "Leather", "Canvas"],
                          variable=self.ptype_var, fg_color=WHITE, button_color="#888",
                          text_color=TEXT_DARK, font=("Segoe UI", 10), width=100).pack(side="left", padx=(2, 8))

        ctk.CTkLabel(f, text="Price/Page (₹):", font=("Segoe UI", 10), text_color=TEXT_DARK).pack(side="left")
        self.ppp_price_var = ctk.StringVar(value="500")
        ctk.CTkEntry(f, textvariable=self.ppp_price_var, width=70,
                     fg_color=WHITE, border_color=BORDER, font=("Segoe UI", 10),
                     text_color=TEXT_DARK).pack(side="left", padx=(2, 8))
        self.ppp_price_var.trace_add("write", lambda *a: self._calc())

        ctk.CTkLabel(f, text="Total:", font=("Segoe UI", 11, "bold"), text_color=TEXT_DARK).pack(side="left")
        self.total_lbl = ctk.CTkLabel(f, text="₹16,000",
                                       font=("Segoe UI", 13, "bold"), text_color=MAROON)
        self.total_lbl.pack(side="left", padx=6)

        if data and data.get("is_karizma"):
            if data.get("karizma_pages"):
                self.pages_var.set(str(data["karizma_pages"]))
            if data.get("karizma_photos_per_page"):
                self.ppp_var.set(str(data["karizma_photos_per_page"]))
            if data.get("karizma_page_type"):
                self.ptype_var.set(data["karizma_page_type"])
            if data.get("karizma_price_per_page"):
                self.ppp_price_var.set(str(int(data["karizma_price_per_page"])))

        self._calc()

    def _calc(self):
        total = self.get_total()
        self.total_lbl.configure(text=format_currency(total))
        self.service_row._calc()

    def get_total(self):
        try:
            pages = float(self.pages_var.get() or 0)
            price = float(self.ppp_price_var.get() or 0)
            return pages * price
        except:
            return 0

    def get_data(self):
        return {
            "pages": int(self.pages_var.get() or 0),
            "photos_per_page": int(self.ppp_var.get() or 8),
            "page_type": self.ptype_var.get(),
            "price_per_page": float(self.ppp_price_var.get() or 0),
        }
