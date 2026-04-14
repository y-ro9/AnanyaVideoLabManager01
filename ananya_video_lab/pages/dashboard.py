import customtkinter as ctk
from utils.helpers import *
from database import get_connection
from datetime import datetime


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="🎬  Ananya Video Lab Manager",
                     font=("Segoe UI", 22, "bold"), text_color=WHITE).pack(side="left", padx=24, pady=16)
        now_label = ctk.CTkLabel(header, text=datetime.now().strftime("%A, %d %B %Y"),
                                  font=("Segoe UI", 12), text_color=GOLD)
        now_label.pack(side="right", padx=24)

        # Scrollable body
        scroll = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # Welcome
        welcome_frame = ctk.CTkFrame(scroll, fg_color=WHITE, corner_radius=10,
                                      border_width=1, border_color=BORDER)
        welcome_frame.pack(fill="x", padx=24, pady=(20, 10))
        ctk.CTkLabel(welcome_frame, text="Welcome to Ananya Video Mixing Lab",
                     font=("Segoe UI", 18, "bold"), text_color=MAROON).pack(anchor="w", padx=20, pady=(16, 2))
        ctk.CTkLabel(welcome_frame, text="Professional Videography, Photography & Event Services — Munger, Bihar",
                     font=("Segoe UI", 12), text_color=TEXT_MED).pack(anchor="w", padx=20, pady=(0, 16))

        # Stats cards
        stats_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_frame.pack(fill="x", padx=24, pady=10)
        stats_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="col")

        stats = self._get_stats()
        cards = [
            ("📅 Today's Bookings", str(stats["today_bookings"]), INFO),
            ("👥 Total Customers", str(stats["total_customers"]), SUCCESS),
            ("⏳ Pending Balance", format_currency(stats["pending_balance"]), WARN),
            ("📋 Total Bookings", str(stats["total_bookings"]), MAROON),
        ]
        for i, (title, value, color) in enumerate(cards):
            card = ctk.CTkFrame(stats_frame, fg_color=WHITE, corner_radius=10,
                                border_width=2, border_color=color)
            card.grid(row=0, column=i, padx=8, pady=4, sticky="nsew")
            ctk.CTkLabel(card, text=title, font=("Segoe UI", 11), text_color=TEXT_MED).pack(pady=(16, 4))
            ctk.CTkLabel(card, text=value, font=("Segoe UI", 24, "bold"), text_color=color).pack(pady=(0, 16))

        # Quick actions
        section_header(scroll, "⚡  Quick Actions").pack_configure(padx=24)
        qa_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        qa_frame.pack(fill="x", padx=24, pady=8)

        actions = [
            ("➕ New Customer", lambda: self.app.navigate("customers"), MAROON),
            ("📅 New Booking", lambda: self.app.navigate("bookings"), SUCCESS),
            ("🧾 Generate Receipt", lambda: self.app.navigate("bookings"), GOLD),
            ("📊 View Reports", lambda: self.app.navigate("reports"), INFO),
        ]
        for i, (label, cmd, color) in enumerate(actions):
            btn = ctk.CTkButton(qa_frame, text=label, command=cmd,
                                fg_color=color, hover_color=MAROON_DARK if color == MAROON else color,
                                text_color=WHITE if color != GOLD else TEXT_DARK,
                                font=("Segoe UI", 13, "bold"), width=180, height=48, corner_radius=8)
            btn.grid(row=0, column=i, padx=8, pady=4)

        # Today's bookings list
        section_header(scroll, "📅  Today's Bookings").pack_configure(padx=24)
        self._build_today_table(scroll, stats["today_list"])

        # Recent bookings
        section_header(scroll, "🕐  Recent Bookings (Last 10)").pack_configure(padx=24)
        self._build_recent_table(scroll, stats["recent_list"])

    def _get_stats(self):
        conn = get_connection()
        c = conn.cursor()
        today = today_str()

        today_bookings = c.execute(
            "SELECT COUNT(*) as cnt FROM bookings WHERE booking_date = ?", (today,)).fetchone()["cnt"]
        total_customers = c.execute("SELECT COUNT(*) as cnt FROM customers").fetchone()["cnt"]
        pending_balance = c.execute(
            "SELECT COALESCE(SUM(balance), 0) as s FROM bookings WHERE status != 'Completed'").fetchone()["s"]
        total_bookings = c.execute("SELECT COUNT(*) as cnt FROM bookings").fetchone()["cnt"]

        today_list = c.execute("""
            SELECT b.booking_id, c.full_name, c.primary_phone, b.total_amount, b.advance_paid, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            WHERE b.booking_date = ? ORDER BY b.id DESC
        """, (today,)).fetchall()

        recent_list = c.execute("""
            SELECT b.booking_id, c.full_name, b.booking_date, b.total_amount, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            ORDER BY b.id DESC LIMIT 10
        """).fetchall()

        conn.close()
        return {
            "today_bookings": today_bookings,
            "total_customers": total_customers,
            "pending_balance": pending_balance,
            "total_bookings": total_bookings,
            "today_list": today_list,
            "recent_list": recent_list,
        }

    def _build_today_table(self, parent, rows):
        frame = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=8,
                              border_width=1, border_color=BORDER)
        frame.pack(fill="x", padx=24, pady=(0, 10))

        if not rows:
            ctk.CTkLabel(frame, text="No bookings today", font=("Segoe UI", 12),
                         text_color=TEXT_LIGHT).pack(pady=20)
            return

        headers = ["Booking ID", "Customer", "Phone", "Total", "Advance", "Balance", "Status"]
        widths = [130, 180, 120, 100, 100, 100, 100]
        hdr = ctk.CTkFrame(frame, fg_color="#F0F0F0", corner_radius=0)
        hdr.pack(fill="x")
        for h, w in zip(headers, widths):
            ctk.CTkLabel(hdr, text=h, font=("Segoe UI", 11, "bold"),
                         text_color=TEXT_DARK, width=w, anchor="w").pack(side="left", padx=8, pady=6)

        for row in rows:
            rf = ctk.CTkFrame(frame, fg_color="transparent", corner_radius=0)
            rf.pack(fill="x")
            ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x")
            rr = ctk.CTkFrame(rf, fg_color="transparent")
            rr.pack(fill="x")
            vals = [row["booking_id"], row["full_name"], row["primary_phone"],
                    format_currency(row["total_amount"]), format_currency(row["advance_paid"]),
                    format_currency(row["balance"]), row["status"]]
            colors = [TEXT_DARK, TEXT_DARK, TEXT_MED, TEXT_DARK, SUCCESS,
                      WARN if row["balance"] > 0 else SUCCESS, INFO]
            for val, w, col in zip(vals, widths, colors):
                ctk.CTkLabel(rr, text=val, font=("Segoe UI", 11), text_color=col,
                             width=w, anchor="w").pack(side="left", padx=8, pady=5)

    def _build_recent_table(self, parent, rows):
        frame = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=8,
                              border_width=1, border_color=BORDER)
        frame.pack(fill="x", padx=24, pady=(0, 24))

        if not rows:
            ctk.CTkLabel(frame, text="No bookings found", font=("Segoe UI", 12),
                         text_color=TEXT_LIGHT).pack(pady=20)
            return

        headers = ["Booking ID", "Customer", "Booking Date", "Total Amount", "Balance", "Status"]
        widths = [130, 200, 130, 130, 120, 110]
        hdr = ctk.CTkFrame(frame, fg_color="#F0F0F0", corner_radius=0)
        hdr.pack(fill="x")
        for h, w in zip(headers, widths):
            ctk.CTkLabel(hdr, text=h, font=("Segoe UI", 11, "bold"),
                         text_color=TEXT_DARK, width=w, anchor="w").pack(side="left", padx=8, pady=6)

        for row in rows:
            rf = ctk.CTkFrame(frame, fg_color="transparent", corner_radius=0)
            rf.pack(fill="x")
            ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x")
            rr = ctk.CTkFrame(rf, fg_color="transparent")
            rr.pack(fill="x")
            vals = [row["booking_id"], row["full_name"], format_date_display(row["booking_date"]),
                    format_currency(row["total_amount"]), format_currency(row["balance"]), row["status"]]
            colors = [MAROON, TEXT_DARK, TEXT_MED, TEXT_DARK,
                      WARN if row["balance"] > 0 else SUCCESS, INFO]
            for val, w, col in zip(vals, widths, colors):
                ctk.CTkLabel(rr, text=val, font=("Segoe UI", 11), text_color=col,
                             width=w, anchor="w").pack(side="left", padx=8, pady=5)

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        self._build()
