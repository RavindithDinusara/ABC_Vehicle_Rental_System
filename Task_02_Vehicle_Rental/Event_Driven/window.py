import sys
import tkinter as tk
# Windows DPI fix - must run before tk.Tk() is created
if sys.platform == "win32":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            windll.user32.SetProcessDPIAware()
        except Exception:
            pass

from tk_helpers import *

class Window(tk.Tk):
    # Main application window with sidebar navigation
    def __init__(self):
        super().__init__()
        self.title("ABC Vehicle Rental Management System")

        # Center the window
        ww, wh = 1450, 900
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        ww = min(ww, sw - 40)
        wh = min(wh, sh - 80)
        x = (sw - ww) // 2
        y = (sh - wh) // 2
        self.geometry(f"{ww}x{wh}+{x}+{y}")
        self.minsize(min(1100, sw - 40), min(680, sh - 80))
        self.configure(bg=BG_MAIN)

        # Configure shared ttk styles once
        setup_styles()

        # Pages registered by main() via callables
        self.pages = {}
        self.nav_buttons = {}
        self._build_sidebar()
        self._build_content()

    def _build_sidebar(self):
        self.nav_buttons = build_main_sidebar(self, self.show_page)

    def _build_content(self):
        self.page_title, self.page_container = build_main_content(self)

    def show_page(self, page_name):
        # Event handler for navigation buttons: swap the page content
        for widget in self.page_container.winfo_children():
            widget.destroy()

        titles = {
            "dashboard": "Dashboard",
            "customers": "Customer Management",
            "vehicles": "Vehicle Management",
            "rentals": "Rental Management",
            "returns": "Vehicle Returns",
            "income": "Income & Financial Reports",
            "settings": "System Settings",
        }
        self.page_title.configure(text=titles.get(page_name, "Dashboard"))

        # Highlight active button
        for name, btn in self.nav_buttons.items():
            if name == page_name:
                btn.configure(bg=BG_SIDEBAR_ACTIVE, fg=FG_WHITE)
            else:
                btn.configure(bg=BG_SIDEBAR, fg=FG_SIDEBAR)
        builder = self.pages.get(page_name)
        if builder:
            builder(self.page_container)
        else:
            tk.Label(self.page_container,text=f"{titles.get(page_name)} page is being prepared.",font=FONT_SUBTITLE,fg=FG_LIGHT,bg=BG_MAIN).pack(pady=40)