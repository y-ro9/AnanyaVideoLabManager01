import customtkinter as ctk
from utils.helpers import *
from database import get_connection
from datetime import datetime
import os


class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color=MAROON, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="📊  Reports & Analytics",
                     font=("Segoe UI", 18, "bold"), text_color=WHITE).pack(side="left", padx=20, pady=12)

        # Controls
        ctrl = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=0, height=54)
        ctrl.pack(fill="x")
        ctrl.pack_propagate(False)

        ctk.CTkLabel(ctrl, text="Report Type:", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=12, pady=12)
        self.report_var = ctk.StringVar(value="Monthly Summary")
        ctk.CTkOptionMenu(ctrl, values=["Monthly Summary", "Pending Balances", "Event-wise", "All Bookings"],
                          variable=self.report_var, fg_color=WHITE, button_color=MAROON,
                          button_hover_color=MAROON_DARK, text_color=TEXT_DARK,
                          font=("Segoe UI", 12), width=200).pack(side="left", padx=4)

        ctk.CTkLabel(ctrl, text="Month:", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT_DARK).pack(side="left", padx=(16, 4))
        self.month_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m"))
        ctk.CTkEntry(ctrl, textvariable=self.month_var,
                     fg_color=WHITE, border_color=BORDER, font=("Segoe UI", 12),
                     text_color=TEXT_DARK, width=120).pack(side="left", padx=4)

        ctk.CTkButton(ctrl, text="🔍 Generate", fg_color=MAROON, hover_color=MAROON_DARK,
                      text_color=WHITE, font=("Segoe UI", 12, "bold"), width=120,
                      command=self.generate_report).pack(side="left", padx=12)
        ctk.CTkButton(ctrl, text="📥 Export Excel", fg_color=SUCCESS, hover_color="#1B5E20",
                      text_color=WHITE, font=("Segoe UI", 12, "bold"), width=140,
                      command=self.export_excel).pack(side="left", padx=4)

        # Results area
        self.results_frame = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.results_frame.pack(fill="both", expand=True, padx=12, pady=12)

        self.generate_report()

    def generate_report(self):
        for w in self.results_frame.winfo_children():
            w.destroy()

        rtype = self.report_var.get()
        month = self.month_var.get().strip()

        if rtype == "Monthly Summary":
            self._monthly_summary(month)
        elif rtype == "Pending Balances":
            self._pending_balances()
        elif rtype == "Event-wise":
            self._event_wise()
        elif rtype == "All Bookings":
            self._all_bookings()

    def _monthly_summary(self, month):
        section_header(self.results_frame, f"📅  Monthly Summary — {month}")

        conn = get_connection()
        bookings = conn.execute("""
            SELECT b.booking_id, c.full_name, b.booking_date, b.total_amount,
                   b.advance_paid, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            WHERE b.booking_date LIKE ?
            ORDER BY b.booking_date
        """, (f"{month}%",)).fetchall()

        totals = conn.execute("""
            SELECT COUNT(*) as cnt, COALESCE(SUM(total_amount),0) as total,
                   COALESCE(SUM(advance_paid),0) as adv, COALESCE(SUM(balance),0) as bal
            FROM bookings WHERE booking_date LIKE ?
        """, (f"{month}%",)).fetchone()
        conn.close()

        # Summary cards
        cards_f = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        cards_f.pack(fill="x", pady=8)
        cards_f.columnconfigure((0, 1, 2, 3), weight=1, uniform="c")
        for i, (lbl, val, col) in enumerate([
            ("Total Bookings", str(totals["cnt"]), INFO),
            ("Total Revenue", format_currency(totals["total"]), MAROON),
            ("Advance Collected", format_currency(totals["adv"]), SUCCESS),
            ("Pending Balance", format_currency(totals["bal"]), WARN),
        ]):
            c = ctk.CTkFrame(cards_f, fg_color=WHITE, corner_radius=8,
                              border_width=2, border_color=col)
            c.grid(row=0, column=i, padx=6, pady=4, sticky="nsew")
            ctk.CTkLabel(c, text=lbl, font=("Segoe UI", 11), text_color=TEXT_MED).pack(pady=(12, 4))
            ctk.CTkLabel(c, text=val, font=("Segoe UI", 20, "bold"), text_color=col).pack(pady=(0, 12))

        self._render_table(self.results_frame, bookings,
                           ["Booking ID", "Customer", "Date", "Total", "Advance", "Balance", "Status"],
                           ["booking_id", "full_name", "booking_date", "total_amount",
                            "advance_paid", "balance", "status"])

    def _pending_balances(self):
        section_header(self.results_frame, "⏳  Pending Balances")
        conn = get_connection()
        rows = conn.execute("""
            SELECT b.booking_id, c.full_name, c.primary_phone, b.booking_date,
                   b.total_amount, b.advance_paid, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            WHERE b.balance > 0 AND b.status != 'Cancelled'
            ORDER BY b.balance DESC
        """).fetchall()
        conn.close()
        self._render_table(self.results_frame, rows,
                           ["Booking ID", "Customer", "Phone", "Date", "Total", "Advance", "Balance", "Status"],
                           ["booking_id", "full_name", "primary_phone", "booking_date",
                            "total_amount", "advance_paid", "balance", "status"])

    def _event_wise(self):
        section_header(self.results_frame, "🎉  Event-wise Summary")
        conn = get_connection()
        rows = conn.execute("""
            SELECT se.event_type, COUNT(*) as count,
                   COALESCE(SUM(bs.subtotal),0) as revenue
            FROM sub_events se
            LEFT JOIN booking_services bs ON bs.sub_event_id = se.id
            GROUP BY se.event_type
            ORDER BY revenue DESC
        """).fetchall()
        conn.close()

        frame = ctk.CTkFrame(self.results_frame, fg_color=WHITE, corner_radius=8,
                              border_width=1, border_color=BORDER)
        frame.pack(fill="x", pady=8)
        hdr = ctk.CTkFrame(frame, fg_color=MAROON, corner_radius=0, height=34)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        for txt, w in [("Event Type", 200), ("No. of Events", 150), ("Total Revenue", 200)]:
            ctk.CTkLabel(hdr, text=txt, font=("Segoe UI", 11, "bold"),
                         text_color=WHITE, width=w, anchor="w").pack(side="left", padx=8)
        for row in rows:
            rf = ctk.CTkFrame(frame, fg_color="transparent", height=36)
            rf.pack(fill="x")
            rf.pack_propagate(False)
            ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x", side="bottom")
            ctk.CTkLabel(rf, text=row["event_type"], font=("Segoe UI", 12),
                         text_color=TEXT_DARK, width=200, anchor="w").pack(side="left", padx=8)
            ctk.CTkLabel(rf, text=str(row["count"]), font=("Segoe UI", 12),
                         text_color=INFO, width=150, anchor="w").pack(side="left", padx=8)
            ctk.CTkLabel(rf, text=format_currency(row["revenue"]), font=("Segoe UI", 12, "bold"),
                         text_color=MAROON, width=200, anchor="w").pack(side="left", padx=8)

    def _all_bookings(self):
        section_header(self.results_frame, "📋  All Bookings")
        conn = get_connection()
        rows = conn.execute("""
            SELECT b.booking_id, c.full_name, c.primary_phone, b.booking_date,
                   b.total_amount, b.advance_paid, b.balance, b.status
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            ORDER BY b.id DESC
        """).fetchall()
        conn.close()
        self._render_table(self.results_frame, rows,
                           ["Booking ID", "Customer", "Phone", "Date", "Total", "Advance", "Balance", "Status"],
                           ["booking_id", "full_name", "primary_phone", "booking_date",
                            "total_amount", "advance_paid", "balance", "status"])

    def _render_table(self, parent, rows, headers, keys):
        frame = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=8,
                              border_width=1, border_color=BORDER)
        frame.pack(fill="x", pady=8)

        if not rows:
            ctk.CTkLabel(frame, text="No data found.", font=("Segoe UI", 12),
                         text_color=TEXT_LIGHT).pack(pady=20)
            return

        col_w = 140
        hdr = ctk.CTkFrame(frame, fg_color=MAROON, corner_radius=0, height=34)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        for h in headers:
            ctk.CTkLabel(hdr, text=h, font=("Segoe UI", 11, "bold"),
                         text_color=WHITE, width=col_w, anchor="w").pack(side="left", padx=6)

        for i, row in enumerate(rows):
            bg = "#FAFAFA" if i % 2 == 0 else WHITE
            rf = ctk.CTkFrame(frame, fg_color=bg, height=34)
            rf.pack(fill="x")
            rf.pack_propagate(False)
            ctk.CTkFrame(rf, fg_color=BORDER, height=1).pack(fill="x", side="bottom")
            for k in keys:
                val = row[k]
                if k in ("total_amount", "advance_paid", "balance"):
                    val = format_currency(val)
                elif k == "booking_date":
                    val = format_date_display(val)
                col = WARN if k == "balance" and row["balance"] > 0 else TEXT_DARK
                ctk.CTkLabel(rf, text=str(val), font=("Segoe UI", 11),
                             text_color=col, width=col_w, anchor="w").pack(side="left", padx=6, pady=4)

    def export_excel(self):
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            show_message(self, "Error", "openpyxl not installed. Run: pip install openpyxl", "error")
            return

        conn = get_connection()
        rows = conn.execute("""
            SELECT b.booking_id, c.full_name, c.primary_phone, b.booking_date,
                   b.total_amount, b.advance_paid, b.balance, b.status, b.remarks
            FROM bookings b JOIN customers c ON b.customer_id = c.id
            ORDER BY b.id DESC
        """).fetchall()
        conn.close()

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Bookings"

        hdr_fill = PatternFill("solid", fgColor="B71C1C")
        hdr_font = Font(bold=True, color="FFFFFF", name="Calibri")

        headers = ["Booking ID", "Customer", "Phone", "Date", "Total (₹)",
                   "Advance (₹)", "Balance (₹)", "Status", "Remarks"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = hdr_font
            cell.fill = hdr_fill
            cell.alignment = Alignment(horizontal="center")

        for row in rows:
            ws.append([row["booking_id"], row["full_name"], row["primary_phone"],
                       row["booking_date"], row["total_amount"], row["advance_paid"],
                       row["balance"], row["status"], row["remarks"] or ""])

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports")
        os.makedirs(out_dir, exist_ok=True)
        fname = f"Bookings_Export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        fpath = os.path.join(out_dir, fname)
        wb.save(fpath)

        import subprocess, platform
        try:
            if platform.system() == "Windows":
                os.startfile(fpath)
        except:
            pass

        show_message(self, "Exported", f"Excel file saved:\n{fname}", "success")

    def refresh(self):
        self.generate_report()
