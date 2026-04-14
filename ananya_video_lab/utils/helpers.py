import tkinter as tk
import customtkinter as ctk
from datetime import datetime

# Color palette
MARROON = "#B71C1C"
MARROON_DARK = "#7F0000"
MARROON_LIGHT = "#E53935"
GOLD = "#D4AF37"
GOLD_LIGHT = "#F5E17A"
WHITE = "#FFFFFF"
BG = "#F8F8F8"
SIDEBAR_BG = "#1A1A1A"
SIDEBAR_HOVER = "#2D2D2D"
TEXT_DARK = "#1C1C1C"
TEXT_MED = "#555555"
TEXT_LIGHT = "#888888"
CARD_BG = "#FFFFFF"
BORDER = "#E0E0E0"
SUCCESS = "#2E7D32"
WARN = "#E65100"
INFO = "#1565C0"

def format_currency(amount):
    try:
        return f"\u20b9{float(amount):,.0f}"
    except:
        return "\u20b90"

def today_str():
    return datetime.now().strftime("%Y-%m-%d")

def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def format_date_display(date_str):
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d %b %Y")
    except:
        return date_str

def show_message(parent, title, message, msg_type="info"):
    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.geometry("420x200")
    dialog.resizable(False, False)
    dialog.grab_set()
    dialog.focus_set()
    center_window(dialog, 420, 200)

    color_map = {"info": INFO, "success": SUCCESS, "error": MAROON, "warning": WARN}
    color = color_map.get(msg_type, INFO)

    frame = ctk.CTkFrame(dialog, fg_color=WHITE, corner_radius=0)
    frame.pack(fill="both", expand=True)

    ctk.CTkLabel(frame, text=title, font=("Segoe UI", 14, "bold"), text_color=color).pack(pady=(20, 8))
    ctk.CTkLabel(frame, text=message, font=("Segoe UI", 12), text_color=TEXT_DARK, wraplength=360).pack(pady=(0, 20))
    ctk.CTkButton(frame, text="OK", fg_color=MAROON, hover_color=MAROON_DARK,
                  text_color=WHITE, width=100, command=dialog.destroy).pack(pady=(0, 20))

def ask_confirm(parent, title, message):
    result = [False]
    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.geometry("420x200")
    dialog.resizable(False, False)
    dialog.grab_set()
    dialog.focus_set()
    center_window(dialog, 420, 200)

    frame = ctk.CTkFrame(dialog, fg_color=WHITE, corner_radius=0)
    frame.pack(fill="both", expand=True)

    ctk.CTkLabel(frame, text=title, font=("Segoe UI", 14, "bold"), text_color=MAROON).pack(pady=(20, 8))
    ctk.CTkLabel(frame, text=message, font=("Segoe UI", 12), text_color=TEXT_DARK, wraplength=360).pack(pady=(0, 20))

    btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
    btn_frame.pack()

    def yes():
        result[0] = True
        dialog.destroy()

    ctk.CTkButton(btn_frame, text="Yes, Confirm", fg_color=MAROON, hover_color=MAROON_DARK,
                  text_color=WHITE, width=130, command=yes).pack(side="left", padx=8)
    ctk.CTkButton(btn_frame, text="Cancel", fg_color="#CCCCCC", hover_color="#AAAAAA",
                  text_color=TEXT_DARK, width=100, command=dialog.destroy).pack(side="left", padx=8)

    dialog.wait_window()
    return result[0]

def center_window(win, w, h):
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

def make_label(parent, text, font_size=12, bold=False, color=None, **kwargs):
    weight = "bold" if bold else "normal"
    c = color or TEXT_DARK
    return ctk.CTkLabel(parent, text=text, font=("Segoe UI", font_size, weight), text_color=c, **kwargs)

def make_entry(parent, width=220, placeholder="", **kwargs):
    return ctk.CTkEntry(parent, width=width, placeholder_text=placeholder,
                        fg_color=WHITE, border_color=BORDER, text_color=TEXT_DARK,
                        font=("Segoe UI", 12), **kwargs)

def make_button(parent, text, command, color=None, width=120, **kwargs):
    c = color or MAROON
    hover = MAROON_DARK if c == MAROON else c
    return ctk.CTkButton(parent, text=text, command=command,
                         fg_color=c, hover_color=hover,
                         text_color=WHITE, font=("Segoe UI", 12, "bold"),
                         width=width, **kwargs)

def section_header(parent, text):
    f = ctk.CTkFrame(parent, fg_color=MAROON, corner_radius=6, height=36)
    f.pack(fill="x", pady=(12, 6))
    f.pack_propagate(False)
    ctk.CTkLabel(f, text=text, font=("Segoe UI", 13, "bold"), text_color=WHITE).pack(side="left", padx=14, pady=6)
    return f
