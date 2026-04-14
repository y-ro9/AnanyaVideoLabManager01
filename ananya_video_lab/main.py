"""
Ananya Video Lab Manager
Professional Videography & Photography Studio Management Software
Ananya Video Mixing Lab — Munger, Bihar
Contact: 9204679011
"""

import sys
import os

# Ensure the app directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from utils.helpers import *
from database import init_db, insert_sample_data

# Initialize DB
init_db()
insert_sample_data()

from pages.dashboard import DashboardPage
from pages.customers import CustomersPage
from pages.bookings import BookingsPage
from pages.services import ServicesPage
from pages.reports import ReportsPage
from pages.settings import SettingsPage


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class AnanyaVideoLabApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ananya Video Lab Manager — Ananya Video Mixing Lab, Munger")
        self.geometry("1280x780")
        self.minsize(1100, 660)

        # Center window
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - 1280) // 2
        y = (sh - 780) // 2
        self.geometry(f"1280x780+{x}+{y}")

        self.configure(fg_color=BG)
        self.current_page = None
        self.pages = {}
        self.nav_buttons = {}

        self._build_layout()
        self.navigate("dashboard")

    def _build_layout(self):
        # Main container
        self.main_container = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.main_container.pack(fill="both", expand=True)
        self.main_container.columnconfigure(1, weight=1)
        self.main_container.rowconfigure(0, weight=1)

        # Sidebar
        self._build_sidebar()

        # Content area
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color=BG, corner_radius=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self.main_container, fg_color=SIDEBAR_BG,
                                corner_radius=0, width=220)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.pack_propagate(False)
        sidebar.grid_propagate(False)

        # Logo area
        logo_frame = ctk.CTkFrame(sidebar, fg_color=MAROON_DARK, corner_radius=0, height=100)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)

        ctk.CTkLabel(logo_frame, text="🎬", font=("Segoe UI", 32)).pack(pady=(16, 2))
        ctk.CTkLabel(logo_frame, text="ANANYA VIDEO LAB",
                     font=("Segoe UI", 11, "bold"), text_color=GOLD).pack()
        ctk.CTkLabel(logo_frame, text="Manager",
                     font=("Segoe UI", 9), text_color="#AAAAAA").pack(pady=(0, 12))

        # Divider
        ctk.CTkFrame(sidebar, fg_color=GOLD, height=2).pack(fill="x")

        # Navigation items
        nav_items = [
            ("dashboard", "🏠", "Dashboard"),
            ("customers", "👥", "Customers"),
            ("bookings", "📅", "Bookings"),
            ("services", "🛠", "Services"),
            ("reports", "📊", "Reports"),
            ("settings", "⚙", "Settings"),
        ]

        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", pady=8)

        for page_id, icon, label in nav_items:
            btn = self._make_nav_button(nav_frame, page_id, icon, label)
            self.nav_buttons[page_id] = btn

        # Bottom info
        ctk.CTkFrame(sidebar, fg_color="transparent").pack(fill="both", expand=True)

        bottom = ctk.CTkFrame(sidebar, fg_color="#111111", corner_radius=0, height=80)
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)
        ctk.CTkLabel(bottom, text="Munger, Bihar",
                     font=("Segoe UI", 10), text_color="#888888").pack(pady=(14, 2))
        ctk.CTkLabel(bottom, text="📞 9204679011",
                     font=("Segoe UI", 10, "bold"), text_color=GOLD).pack()
        ctk.CTkLabel(bottom, text="v1.0.0 • Offline",
                     font=("Segoe UI", 9), text_color="#555555").pack(pady=(2, 0))

    def _make_nav_button(self, parent, page_id, icon, label):
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent", height=46, cursor="hand2")
        btn_frame.pack(fill="x", pady=1)
        btn_frame.pack_propagate(False)

        indicator = ctk.CTkFrame(btn_frame, fg_color="transparent", width=4)
        indicator.pack(side="left", fill="y")

        icon_lbl = ctk.CTkLabel(btn_frame, text=icon, font=("Segoe UI", 16), width=36)
        icon_lbl.pack(side="left", padx=(6, 4), pady=10)

        text_lbl = ctk.CTkLabel(btn_frame, text=label,
                                 font=("Segoe UI", 13), text_color="#CCCCCC", anchor="w")
        text_lbl.pack(side="left", fill="x", expand=True)

        def on_click(pid=page_id):
            self.navigate(pid)

        def on_enter(e, f=btn_frame):
            if self.current_page != page_id:
                f.configure(fg_color=SIDEBAR_HOVER)

        def on_leave(e, f=btn_frame):
            if self.current_page != page_id:
                f.configure(fg_color="transparent")

        btn_frame.bind("<Button-1>", lambda e: on_click())
        btn_frame.bind("<Enter>", on_enter)
        btn_frame.bind("<Leave>", on_leave)
        for child in [icon_lbl, text_lbl]:
            child.bind("<Button-1>", lambda e: on_click())
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)

        return {"frame": btn_frame, "indicator": indicator,
                "icon": icon_lbl, "text": text_lbl}

    def navigate(self, page_id):
        # Deactivate previous
        if self.current_page and self.current_page in self.nav_buttons:
            prev = self.nav_buttons[self.current_page]
            prev["frame"].configure(fg_color="transparent")
            prev["indicator"].configure(fg_color="transparent")
            prev["text"].configure(text_color="#CCCCCC", font=("Segoe UI", 13))

        # Activate new
        self.current_page = page_id
        if page_id in self.nav_buttons:
            curr = self.nav_buttons[page_id]
            curr["frame"].configure(fg_color=MAROON)
            curr["indicator"].configure(fg_color=GOLD)
            curr["text"].configure(text_color=WHITE, font=("Segoe UI", 13, "bold"))

        # Show page
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        page_classes = {
            "dashboard": DashboardPage,
            "customers": CustomersPage,
            "bookings": BookingsPage,
            "services": ServicesPage,
            "reports": ReportsPage,
            "settings": SettingsPage,
        }

        if page_id in page_classes:
            page = page_classes[page_id](self.content_frame, self)
            page.pack(fill="both", expand=True)


def main():
    app = AnanyaVideoLabApp()
    app.mainloop()


if __name__ == "__main__":
    main()
