import customtkinter as ctk
from utils.helpers import *
from database import get_connection, generate_booking_id
from pages.booking_form import BookingFormDialog


class BookingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="📅  Booking & Event Management",
                     font=("Segoe UI", 18, "bold"), text_color=WHITE).pack(side="left", padx=20, pady=12)
        ctk.CTkButton(header, text="+ New Booking", fg_color=GOLD, hover_color="#B8960C",
                      text_color=TEXT_DARK, font=("Segoe UI", 12, "bold"),
                      width=140, command=self.new_booking).pack(side="right", padx=16, pady=10)

        # Filter bar
        fb = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=0, height=52,
                           border_width=0)
        fb.pack(fill="x")
        fb.pack_propagate(False)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.load_bookings())
        ctk.CTkEntry(fb, textvariable=self.search_var,
                     placeholder_text="🔍 Search by booking ID, customer name or phone...",
                     fg_color=WHITE, border_color=BORDER, font=("Segoe UI", 12),
                     width=380).pack(side="left", padx=12, pady=10)

        self.status_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(fb, values=["All", "Confirmed", "Completed", "Cancelled", "On Hold"],
                          variable=self.status_var, command=lambda *a: self.load_bookings(),
                          fg_color=WHITE, button_color=MAROON, button_hover_color=MAROON_DARK,
                          text_color=TEXT_DARK, font=("Segoe UI", 12), width=160).pack(side="left", padx=4)

        # Table
        table_frame = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=0)
        table_frame.pack(fill="both", expand=True, padx=12, pady=(8, 12))

        # Table header
        cols = [("Booking ID", 130), ("Customer", 180), ("Phone", 120),
                ("Date", 110), ("Total", 110), ("Advance", 100), ("Balance", 100), ("Status", 100), ("Actions", 150)]
        hdr = ctk.CTkFrame(table_frame, fg_color=MAROON, corner_radius=0, height=36)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        for col, w in cols:
            ctk.CTkLabel(hdr, text=col, font=("Segoe UI", 11, "bold"),
                         text_color=WHITE, width=w, anchor="w").pack(side="left", padx=6, pady=6)

        self.scroll_frame = ctk.CTkScrollableFrame(table_frame, fg_color=WHITE, corner_radius=0)
        self.scroll_frame.pack(fill="both", expand=True)

        self.load_bookings()

    def load_bookings(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        q = self.search_var.get().strip()
        status = self.status_var.get()
        conn = get_connection()

        query = """
            SELECT b.id, b.booking_id, c.full_name, c.primary_phone,
                   b.booking_date, b.total_amount, b.advance_paid, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            WHERE 1=1
        """
        params = []
        if q:
            query += " AND (b.booking_id LIKE ? OR c.full_name LIKE ? OR c.primary_phone LIKE ?)"
            params += [f"%{q}%", f"%{q}%", f"%{q}%"]
        if status != "All":
            query += " AND b.status = ?"
            params.append(status)
        query += " ORDER BY b.id DESC"

        rows = conn.execute(query, params).fetchall()
        conn.close()

        if not rows:
            ctk.CTkLabel(self.scroll_frame, text="No bookings found.",
                         font=("Segoe UI", 13), text_color=TEXT_LIGHT).pack(pady=40)
            return

        for i, row in enumerate(rows):
            bg = "#FAFAFA" if i % 2 == 0 else WHITE
            rf = ctk.CTkFrame(self.scroll_frame, fg_color=bg, corner_radius=0, height=42)
            rf.pack(fill="x")
            rf.pack_propagate(False)
            ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x", side="bottom")

            status_colors = {"Confirmed": INFO, "Completed": SUCCESS, "Cancelled": "#888",
                             "On Hold": WARN}
            sc = status_colors.get(row["status"], TEXT_MED)

            vals_cols = [
                (row["booking_id"], 130, MAROON),
                (row["full_name"], 180, TEXT_DARK),
                (row["primary_phone"], 120, TEXT_MED),
                (format_date_display(row["booking_date"]), 110, TEXT_MED),
                (format_currency(row["total_amount"]), 110, TEXT_DARK),
                (format_currency(row["advance_paid"]), 100, SUCCESS),
                (format_currency(row["balance"]), 100, WARN if row["balance"] > 0 else SUCCESS),
                (row["status"], 100, sc),
            ]
            for val, w, col in vals_cols:
                ctk.CTkLabel(rf, text=val, font=("Segoe UI", 11), text_color=col,
                             width=w, anchor="w").pack(side="left", padx=6, pady=5)

            # Action buttons
            ab = ctk.CTkFrame(rf, fg_color="transparent", width=150)
            ab.pack(side="left", padx=4)
            ctk.CTkButton(ab, text="✏ Edit", fg_color=INFO, hover_color="#0D47A1",
                          text_color=WHITE, font=("Segoe UI", 10, "bold"),
                          width=60, height=28,
                          command=lambda bid=row["id"]: self.edit_booking(bid)).pack(side="left", padx=2)
            ctk.CTkButton(ab, text="🧾 Receipt", fg_color=GOLD, hover_color="#B8960C",
                          text_color=TEXT_DARK, font=("Segoe UI", 10, "bold"),
                          width=76, height=28,
                          command=lambda bid=row["id"]: self.gen_receipt(bid)).pack(side="left", padx=2)

    def new_booking(self):
        dlg = BookingFormDialog(self, self.app, booking_id=None)
        self.wait_window(dlg)
        self.load_bookings()

    def edit_booking(self, bid):
        dlg = BookingFormDialog(self, self.app, booking_id=bid)
        self.wait_window(dlg)
        self.load_bookings()

    def gen_receipt(self, bid):
        from pages.receipt import generate_receipt
        generate_receipt(self, bid)

    def refresh(self):
        self.load_bookings()
