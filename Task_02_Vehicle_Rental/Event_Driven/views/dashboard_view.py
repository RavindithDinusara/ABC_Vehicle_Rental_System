
import customtkinter as ctk
from datetime import datetime
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DashboardView:

    def __init__(
        self,
        parent,
        customer_controller,
        vehicle_controller,
        rental_controller
    ):
        self.parent = parent
        self.customer_controller = customer_controller
        self.vehicle_controller = vehicle_controller
        self.rental_controller = rental_controller

        self.chart_canvas = None
        self.build_dashboard()

    def build_dashboard(self):
        customers = self.customer_controller.get_all_customers()
        vehicles = self.vehicle_controller.get_all_vehicles()
        rentals = self.rental_controller.get_all_rentals()

        available = sum(
            1 for vehicle in vehicles
            if vehicle.get("status") == "Available"
        )

        active_rentals = sum(
            1 for rental in rentals
            if rental.get("status") == "Rented"
        )

        self.create_welcome_section()

        self.create_stat_cards(
            len(customers),
            len(vehicles),
            available,
            active_rentals
        )

        self.create_monthly_income_chart(rentals)

    def create_welcome_section(self):
        welcome = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        welcome.pack(fill="x", pady=(0, 22))

        ctk.CTkLabel(
            welcome,
            text="Welcome to ABC Vehicle Rentals",
            font=("Arial", 25, "bold"),
            text_color="#17243A"
        ).pack(anchor="w", padx=24, pady=(22, 5))

        ctk.CTkLabel(
            welcome,
            text="Manage customers, vehicles, rentals and returns from one place.",
            font=("Arial", 13),
            text_color="#64748B"
        ).pack(anchor="w", padx=24, pady=(0, 22))

    def create_stat_cards(
        self,
        customer_count,
        vehicle_count,
        available_count,
        active_count
    ):
        cards = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=(0, 22))

        cards.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
            uniform="dashboard_cards"
        )

        card_data = [
            ("Total Customers", customer_count, "#2563EB", "CUSTOMERS"),
            ("Total Vehicles", vehicle_count, "#7C3AED", "VEHICLES"),
            ("Available Vehicles", available_count, "#059669", "AVAILABLE"),
            ("Active Rentals", active_count, "#D97706", "ON RENT")
        ]

        for column, (title, value, accent, label) in enumerate(card_data):
            self.create_stat_card(
                cards,
                column,
                title,
                value,
                accent,
                label
            )

    def create_stat_card(
        self,
        parent,
        column,
        title,
        value,
        accent,
        label
    ):
        card = ctk.CTkFrame(
            parent,
            fg_color="#FFFFFF",
            corner_radius=14,
            height=145
        )
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=7
        )
        card.pack_propagate(False)

        ctk.CTkFrame(
            card,
            width=5,
            fg_color=accent,
            corner_radius=5
        ).pack(side="left", fill="y", padx=(0, 15))

        details = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        details.pack(
            side="left",
            fill="both",
            expand=True,
            pady=17
        )

        ctk.CTkLabel(
            details,
            text=title,
            font=("Arial", 12),
            text_color="#64748B"
        ).pack(anchor="w")

        ctk.CTkLabel(
            details,
            text=str(value),
            font=("Arial", 30, "bold"),
            text_color="#17243A"
        ).pack(anchor="w", pady=5)

        ctk.CTkLabel(
            details,
            text=label,
            font=("Arial", 9, "bold"),
            text_color=accent
        ).pack(anchor="w")

    def calculate_monthly_income(self, rentals):
        monthly_income = defaultdict(float)

        for rental in rentals:

            if rental.get("status") != "Returned":
                continue

            return_date = rental.get("actual_return_date")

            if not return_date:
                continue

            try:
                parsed_date = datetime.strptime(
                    str(return_date).strip(),
                    "%Y-%m-%d"
                )
            except ValueError:
                continue

            rental_fee = float(rental.get("rental_fee", 0) or 0)
            late_fee = float(rental.get("late_fee", 0) or 0)

            month_key = (
                parsed_date.year,
                parsed_date.month
            )

            monthly_income[month_key] += rental_fee + late_fee

        # Include the latest 12 months, even if some months have no income.
        current_date = datetime.now()
        months = []

        for offset in range(11, -1, -1):
            month_number = current_date.month - offset
            year = current_date.year

            while month_number <= 0:
                month_number += 12
                year -= 1

            months.append((year, month_number))

        return months, monthly_income

    def create_monthly_income_chart(self, rentals):

        chart_frame = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        chart_frame.pack(
            fill="x",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            chart_frame,
            text="Monthly Income Analysis",
            font=("Arial", 18, "bold"),
            text_color="#17243A"
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 2)
        )

        ctk.CTkLabel(
            chart_frame,
            text="Total rental fees and late fees from completed rentals",
            font=("Arial", 11),
            text_color="#64748B"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        months, monthly_income = self.calculate_monthly_income(rentals)

        dates = [
            datetime(year, month, 1)
            for year, month in months
        ]

        income_values = [
            monthly_income.get((year, month), 0)
            for year, month in months
        ]

        figure = Figure(
            figsize=(10, 4),
            dpi=100,
            facecolor="white"
        )

        axis = figure.add_subplot(111)

        axis.bar(
            dates,
            income_values,
            width=20,
            color="#2563EB",
            edgecolor="#1D4ED8",
            linewidth=0.7
        )

        axis.set_title(
            "Monthly Rental Income",
            fontsize=13,
            fontweight="bold",
            color="#17243A",
            pad=15
        )

        axis.set_xlabel(
            "Month",
            fontsize=10,
            color="#475569"
        )

        axis.set_ylabel(
            "Income (LKR)",
            fontsize=10,
            color="#475569"
        )

        axis.xaxis.set_major_locator(
            mdates.MonthLocator(interval=1)
        )

        axis.xaxis.set_major_formatter(
            mdates.DateFormatter("%b %Y")
        )

        axis.tick_params(
            axis="x",
            labelrotation=35,
            labelsize=8
        )

        axis.tick_params(
            axis="y",
            labelsize=9
        )

        axis.grid(
            axis="y",
            linestyle="--",
            alpha=0.3
        )

        axis.set_axisbelow(True)

        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        axis.yaxis.set_major_formatter(
            plt.FuncFormatter(
                lambda value, position: f"{value:,.0f}"
            )
        )

        figure.tight_layout(pad=2)

        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.chart_canvas = canvas
