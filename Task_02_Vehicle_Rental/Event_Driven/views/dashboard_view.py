import tkinter as tk
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardView:
    def __init__(self, parent, customer_controller,vehicle_controller, rental_controller):
        # Store controllers and initialize the dashboard chart reference.
        self.parent = parent
        self.customer_controller = customer_controller
        self.vehicle_controller = vehicle_controller
        self.rental_controller = rental_controller
        self.chart_canvas = None
        self.build_dashboard()

    def build_dashboard(self):
        # Retrieve application records from the controllers.
        customers = self.customer_controller.get_all_customers()
        vehicles = self.vehicle_controller.get_all_vehicles()
        rentals = self.rental_controller.get_all_rentals()

        # Calculate the vehicle availability and active rental totals.
        available = sum(1 for v in vehicles if v.get("status") == "Available")
        active_rentals = sum(1 for r in rentals if r.get("status") == "Rented")

        # Display summary cards and the monthly income chart.
        self.create_stat_cards(len(customers), len(vehicles),available, active_rentals)
        self.create_monthly_income_chart(rentals)

    def create_stat_cards(self, customer_count, vehicle_count,available_count, active_count):
        # Create a row of four equally sized dashboard summary cards.
        cards = tk.Frame(self.parent, bg="#F4F6FA")
        cards.pack(fill="x", pady=(0, 18))
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1,uniform="dashboard_cards")

        card_data = [
            ("Total Customers", customer_count, "#2563EB", "CUSTOMERS"),
            ("Total Vehicles", vehicle_count, "#7C3AED", "VEHICLES"),
            ("Available Vehicles", available_count, "#059669", "AVAILABLE"),
            ("Active Rentals", active_count, "#D97706", "ON RENT")]
        for column, (title, value, accent, label) in enumerate(card_data):
            self.create_stat_card(cards, column, title, value, accent, label)

    def create_stat_card(self, parent, column, title, value, accent, label):
        # Create an individual summary card with its accent colour.
        card = tk.Frame(parent, bg="#FFFFFF", bd=0, height=110)
        card.grid(row=0, column=column, sticky="nsew", padx=6)
        card.pack_propagate(False)
        tk.Frame(card, width=4, bg=accent, bd=0).pack(side="left", fill="y", padx=(0, 12))

        # Display the card title, numerical value, and category label.
        details = tk.Frame(card, bg="#FFFFFF")
        details.pack(side="left", fill="both", expand=True, pady=14)
        tk.Label(details, text=title, font=("Segoe UI", 9),
                 fg="#64748B", bg="#FFFFFF").pack(anchor="w")
        tk.Label(details, text=str(value), font=("Segoe UI", 22, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(anchor="w", pady=4)
        tk.Label(details, text=label, font=("Segoe UI", 8, "bold"),
                 fg=accent, bg="#FFFFFF").pack(anchor="w")

    def calculate_monthly_income(self, rentals):
        # Group completed rental income by year and month.
        monthly_income = defaultdict(float)
        for rental in rentals:
            if rental.get("status") != "Returned":
                continue

            # Skip records without an actual return date.
            return_date = rental.get("actual_return_date")
            if not return_date:
                continue

            # Convert the return date into a datetime object.
            try:
                parsed_date = datetime.strptime(
                    str(return_date).strip(), "%Y-%m-%d")
            except ValueError:
                continue

            # Add rental and late fees to the corresponding month.
            rental_fee = float(rental.get("rental_fee", 0) or 0)
            late_fee = float(rental.get("late_fee", 0) or 0)
            monthly_income[(parsed_date.year, parsed_date.month)] += (rental_fee + late_fee)

        # Generate the current month and previous eleven months.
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
        # Create the chart section and its heading.
        chart_frame = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        chart_frame.pack(fill="x", pady=(0, 12))
        tk.Label(chart_frame, text="Monthly Income Analysis",
                 font=("Segoe UI", 14, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(
            anchor="w", padx=18, pady=(16, 2))
        tk.Label(chart_frame,
                 text="Total rental fees and late fees from completed rentals",
                 font=("Segoe UI", 9), fg="#64748B",
                 bg="#FFFFFF").pack(anchor="w", padx=18, pady=(0, 6))

        # Retrieve monthly income values and prepare chart data.
        months, monthly_income = self.calculate_monthly_income(rentals)
        dates = [datetime(y, m, 1) for y, m in months]
        income_values = [monthly_income.get((y, m), 0) for y, m in months]

        # Create and configure the Matplotlib bar chart.
        figure = Figure(figsize=(10, 3.6), dpi=100, facecolor="white")
        axis = figure.add_subplot(111)
        axis.bar(dates, income_values, width=20,
                 color="#2563EB", edgecolor="#1D4ED8", linewidth=0.7)
        axis.set_title("Monthly Rental Income", fontsize=12,
                       fontweight="bold", color="#17243A", pad=12)
        axis.set_xlabel("Month", fontsize=9, color="#475569")
        axis.set_ylabel("Income (LKR)", fontsize=9, color="#475569")
        axis.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        axis.tick_params(axis="x", labelrotation=35, labelsize=8)
        axis.tick_params(axis="y", labelsize=8)
        axis.grid(axis="y", linestyle="--", alpha=0.3)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        # Format income values with thousand separators.
        axis.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, position: f"{value:,.0f}"))
        figure.tight_layout(pad=2)

        # Embed the Matplotlib chart inside the Tkinter interface.
        canvas = FigureCanvasTkAgg(figure, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True,padx=12, pady=(0, 12))
        self.chart_canvas = canvas