import sys
import tkinter as tk

# Windows DPI fix - must run before tk.Tk() is created to fetch correctly
if sys.platform == "win32":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            windll.user32.SetProcessDPIAware()
        except Exception:
            pass

from tk_helpers import HoverButton, ScrollableFrame


class Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ABC Vehicle Rental Management System")
        # Center the window and clamp to the current screen
        window_width = 1450
        window_height = 900
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(window_width, screen_width - 40)
        window_height = min(window_height, screen_height - 80)
        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2

        self.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.minsize(min(1100, screen_width - 40),min(680, screen_height - 80))
        self.configure(bg="#F4F6FA")

        # Two-column grid: sidebar (fixed) + content (flexible)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.sidebar = tk.Frame(self, width=220, bg="#17243A", bd=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.content = tk.Frame(self, bg="#F4F6FA", bd=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # Pages registered by main() nav buttons keyed by page id
        self.pages = {}
        self.navigation_buttons = {}
        self.create_sidebar()
        self.create_content_area()

    def create_sidebar(self):
        # Branding block at the top
        logo = tk.Frame(self.sidebar, bg="#17243A")
        logo.pack(fill="x", padx=20, pady=(22, 26))
        tk.Label(logo, text="ABC", font=("Segoe UI", 24, "bold"),
                 fg="#FFFFFF", bg="#17243A").pack(anchor="w")
        tk.Label(logo, text="VEHICLE RENTALS", font=("Segoe UI", 10, "bold"),
                 fg="#A9B9CE", bg="#17243A").pack(anchor="w")

        navigation = [
            ("Dashboard", "dashboard"),
            ("Customers", "customers"),
            ("Vehicles", "vehicles"),
            ("Rentals", "rentals"),
            ("Returns", "returns"),
            ("Income & Reports", "income"),
            ("Settings", "settings"),
        ]

        for label, page in navigation:
            button = HoverButton(
                self.sidebar,
                text=f"   {label}",
                anchor="w", justify="left",
                font=("Segoe UI", 11),
                bg="#17243A", hover_color="#293C58", fg="#D8E1EF",
                command=lambda p=page: self.show_page(p),
            )
            button.pack(fill="x", padx=12, pady=3, ipady=7)
            self.navigation_buttons[page] = button

        # Footer info pushed to the bottom
        tk.Frame(self.sidebar, bg="#17243A").pack(fill="both", expand=True)
        tk.Label(
            self.sidebar,
            text="ABC Vehicle Rentals\nManagement System",
            font=("Segoe UI", 8), fg="#8092AA", bg="#17243A",
            justify="left",).pack(anchor="w", padx=20, pady=16)

    def create_content_area(self):
        # Page header with the section title
        self.header = tk.Frame(self.content, height=60, bg="#FFFFFF", bd=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)
        self.page_title = tk.Label(
            self.header, text="Dashboard",
            font=("Segoe UI", 16, "bold"), fg="#17243A", bg="#FFFFFF")
        self.page_title.pack(side="left", padx=24, pady=13)

        # Scrollable page container
        self.page_container = ScrollableFrame(self.content, bg="#F4F6FA")
        self.page_container.grid(row=1, column=0, sticky="nsew",padx=18, pady=12)

    def show_page(self, page_name):
        # Tear down the previous page's widgets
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

        # Highlight the active nav button
        for name, button in self.navigation_buttons.items():
            if name == page_name:
                button.configure(bg="#2864D7", fg="#FFFFFF")
            else:
                button.configure(bg="#17243A", fg="#D8E1EF")

        # Build the page or show a placeholder
        page = self.pages.get(page_name)
        if page:
            page(self.page_container)
        else:
            tk.Label(
                self.page_container,
                text=f"{titles.get(page_name)} page is being prepared.",
                font=("Segoe UI", 14), fg="#64748B", bg="#F4F6FA",
            ).pack(pady=40)