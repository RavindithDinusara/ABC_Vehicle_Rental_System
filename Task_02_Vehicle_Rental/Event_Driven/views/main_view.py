
import customtkinter as ctk


class MainView(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("ABC Vehicle Rental Management System")

        # Centre the application window
        window_width = 1450
        window_height = 900

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Adapt window dimensions if screen is smaller
        window_width = min(window_width, screen_width - 40)
        window_height = min(window_height, screen_height - 80)

        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2

        self.geometry(
            f"{window_width}x{window_height}+{x_position}+{y_position}"
        )

        self.minsize(
            min(1100, screen_width - 40),
            min(680, screen_height - 80)
        )

        self.configure(fg_color="#F4F6FA")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#17243A"
        )
        self.sidebar.grid(
            row=0, column=0,
            sticky="nsew"
        )
        self.sidebar.grid_propagate(False)

        # Main content
        self.content = ctk.CTkFrame(
            self,
            fg_color="#F4F6FA",
            corner_radius=0
        )
        self.content.grid(
            row=0, column=1,
            sticky="nsew"
        )
        self.content.grid_rowconfigure(1, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.pages = {}
        self.navigation_buttons = {}

        self.create_sidebar()
        self.create_content_area()

    def create_sidebar(self):

        logo = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )
        logo.pack(
            fill="x",
            padx=22,
            pady=(25, 30)
        )

        ctk.CTkLabel(
            logo,
            text="ABC",
            font=("Arial", 32, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo,
            text="VEHICLE RENTALS",
            font=("Arial", 12, "bold"),
            text_color="#A9B9CE"
        ).pack(anchor="w")

        navigation = [
            ("Dashboard", "dashboard"),
            ("Customers", "customers"),
            ("Vehicles", "vehicles"),
            ("Rentals", "rentals"),
            ("Returns", "returns"),
            ("Income & Reports", "income"),
            ("Settings", "settings")
        ]

        for label, page in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {label}",
                height=43,
                anchor="w",
                corner_radius=9,
                font=("Arial", 14),
                fg_color="transparent",
                hover_color="#293C58",
                text_color="#D8E1EF",
                command=lambda p=page: self.show_page(p)
            )

            button.pack(
                fill="x",
                padx=14,
                pady=4
            )

            self.navigation_buttons[page] = button

        ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        ).pack(
            fill="both",
            expand=True
        )

        ctk.CTkLabel(
            self.sidebar,
            text="ABC Vehicle Rentals\nManagement System\nVersion 2.0",
            font=("Arial", 10),
            text_color="#8092AA",
            justify="left"
        ).pack(
            anchor="w",
            padx=22,
            pady=18
        )

    def create_content_area(self):

        # Header
        self.header = ctk.CTkFrame(
            self.content,
            height=72,
            fg_color="#FFFFFF",
            corner_radius=0
        )

        self.header.grid(
            row=0, column=0,
            sticky="ew"
        )
        self.header.grid_propagate(False)

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Dashboard",
            font=("Arial", 22, "bold"),
            text_color="#17243A"
        )

        self.page_title.pack(
            side="left",
            padx=28,
            pady=15
        )

        # Scrollable page container
        self.page_container = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#AAB7C8",
            scrollbar_button_hover_color="#64748B"
        )

        self.page_container.grid(
            row=1, column=0,
            sticky="nsew",
            padx=20,
            pady=15
        )

    def show_page(self, page_name):

        for widget in self.page_container.winfo_children():
            widget.destroy()

        titles = {
            "dashboard": "Dashboard",
            "customers": "Customer Management",
            "vehicles": "Vehicle Management",
            "rentals": "Rental Management",
            "returns": "Vehicle Returns",
            "income": "Income & Financial Reports",
            "settings": "System Settings"
        }

        self.page_title.configure(
            text=titles.get(page_name, "Dashboard")
        )

        for name, button in self.navigation_buttons.items():

            if name == page_name:
                button.configure(
                    fg_color="#2864D7",
                    text_color="#FFFFFF"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color="#D8E1EF"
                )

        page = self.pages.get(page_name)

        if page:
            page(self.page_container)
        else:
            ctk.CTkLabel(
                self.page_container,
                text=f"{titles.get(page_name)} page is being prepared.",
                font=("Arial", 18),
                text_color="#64748B"
            ).pack(pady=50)