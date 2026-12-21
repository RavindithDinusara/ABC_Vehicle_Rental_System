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

from tk_helpers import (
    HoverButton, ScrollableFrame, setup_styles,
    BG_MAIN, BG_WHITE, BG_SIDEBAR, BG_SIDEBAR_HOVER, BG_SIDEBAR_ACTIVE,
    FG_DARK, FG_WHITE, FG_SIDEBAR, FG_SIDEBAR_SUB, FG_SIDEBAR_MUTED, FG_LIGHT,
    FONT_BRAND, FONT_BRAND_SUB, FONT_HEADER, FONT_BODY, FONT_SUBTITLE, FONT_SMALL,
)


class Window(tk.Tk):
    """Main application window with sidebar navigation."""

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
        sidebar = tk.Frame(self, width=220, bg=BG_SIDEBAR)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Brand
        tk.Label(sidebar, text="ABC", font=FONT_BRAND,
                 fg=FG_WHITE, bg=BG_SIDEBAR).pack(anchor="w", padx=20, pady=(22, 0))
        tk.Label(sidebar, text="VEHICLE RENTALS", font=FONT_BRAND_SUB,
                 fg=FG_SIDEBAR_SUB, bg=BG_SIDEBAR).pack(anchor="w", padx=20)

        # Nav items
        nav_items = [
            ("Dashboard", "dashboard"),
            ("Customers", "customers"),
            ("Vehicles", "vehicles"),
            ("Rentals", "rentals"),
            ("Returns", "returns"),
            ("Income & Reports", "income"),
            ("Settings", "settings"),
        ]
        for label, page in nav_items:
            btn = HoverButton(sidebar, text=f"   {label}",
                              anchor="w", justify="left",
                              font=FONT_BODY,
                              bg=BG_SIDEBAR, hover_color=BG_SIDEBAR_HOVER,
                              fg=FG_SIDEBAR,
                              command=lambda p=page: self.show_page(p))
            btn.pack(fill="x", padx=12, pady=3, ipady=7)
            self.nav_buttons[page] = btn

        # Footer
        tk.Label(sidebar, text="ABC Vehicle Rentals\nManagement System",
                 font=FONT_SMALL, fg=FG_SIDEBAR_MUTED, bg=BG_SIDEBAR,
                 justify="left").pack(side="bottom", anchor="w", padx=20, pady=16)

    def _build_content(self):
        content = tk.Frame(self, bg=BG_MAIN)
        content.pack(side="left", fill="both", expand=True)

        # Header bar
        header = tk.Frame(content, bg=BG_WHITE, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_title = tk.Label(header, text="Dashboard", font=FONT_HEADER,
                                   fg=FG_DARK, bg=BG_WHITE)
        self.page_title.pack(side="left", padx=24, pady=13)

        # Scrollable page container
        self.page_container = ScrollableFrame(content, bg=BG_MAIN)
        self.page_container.pack(fill="both", expand=True, padx=18, pady=12)

    def show_page(self, page_name):
        """Event handler for nav buttons: swap the page content."""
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
            tk.Label(self.page_container,
                     text=f"{titles.get(page_name)} page is being prepared.",
                     font=FONT_SUBTITLE, fg=FG_LIGHT, bg=BG_MAIN).pack(pady=40)