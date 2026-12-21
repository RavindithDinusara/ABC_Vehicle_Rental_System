import tkinter as tk
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tk_helpers import (
    BG_MAIN, BG_WHITE, FG_DARK, FG_MEDIUM, FG_LIGHT,
    FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_SMALL, FONT_CARD_VALUE,
)


class DashboardPage:
    """Dashboard showing summary cards and a monthly income chart."""

    def __init__(self, parent, customer, vehicle, rental):
        self.parent = parent
        self.customer = customer
        self.vehicle = vehicle
        self.rental = rental
        self.chart_canvas = None
        self._build()

    def _build(self):
        customers = self.customer.get_all()
        vehicles = self.vehicle.get_all()
        rentals = self.rental.get_all()
        available = 0
        for v in vehicles:
            if v.get("status") == "Available":
                available += 1
        active = 0
        for r in rentals:
            if r.get("status") == "Rented":
                active += 1

        self._build_cards(len(customers), len(vehicles), available, active)
        self._build_chart(rentals)

    def _build_cards(self, customer_count, vehicle_count, available, active):
        cards_frame = tk.Frame(self.parent, bg=BG_MAIN)
        cards_frame.pack(fill="x", pady=(0, 18))

        card_data = [
            ("Total Customers", customer_count, "#2563EB", "CUSTOMERS"),
            ("Total Vehicles", vehicle_count, "#7C3AED", "VEHICLES"),
            ("Available Vehicles", available, "#059669", "AVAILABLE"),
            ("Active Rentals", active, "#D97706", "ON RENT"),
        ]
        for title, value, accent, label in card_data:
            card = tk.Frame(cards_frame, bg=BG_WHITE, height=110)
            card.pack(side="left", fill="x", expand=True, padx=6)
            card.pack_propagate(False)
            tk.Frame(card, width=4, bg=accent).pack(side="left", fill="y")

            body = tk.Frame(card, bg=BG_WHITE)
            body.pack(side="left", fill="both", expand=True, pady=14)
            tk.Label(body, text=title, font=FONT_BODY, fg=FG_LIGHT,
                     bg=BG_WHITE).pack(anchor="w")
            tk.Label(body, text=str(value), font=FONT_CARD_VALUE,
                     fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", pady=4)
            tk.Label(body, text=label, font=FONT_SMALL, fg=accent,
                     bg=BG_WHITE).pack(anchor="w")

    def _build_chart(self, rentals):
        chart_frame = tk.Frame(self.parent, bg=BG_WHITE)
        chart_frame.pack(fill="both", expand=True, pady=(0, 12))

        tk.Label(chart_frame, text="Monthly Income Analysis",
                 font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE).pack(
            anchor="w", padx=18, pady=(16, 2))
        tk.Label(chart_frame,
                 text="Total rental fees and late fees from completed rentals",
                 font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE).pack(
            anchor="w", padx=18, pady=(0, 6))

        months, monthly_income = self._monthly_buckets(rentals)
        dates = [datetime(y, m, 1) for y, m in months]
        values = [monthly_income.get((y, m), 0) for y, m in months]

        figure = Figure(figsize=(10, 3.6), dpi=100, facecolor="white")
        axis = figure.add_subplot(111)
        axis.bar(dates, values, width=20, color="#2563EB",
                 edgecolor="#1D4ED8", linewidth=0.7)
        axis.set_title("Monthly Rental Income", fontsize=12,
                       fontweight="bold", color=FG_DARK, pad=12)
        axis.set_xlabel("Month", fontsize=9, color=FG_MEDIUM)
        axis.set_ylabel("Income (LKR)", fontsize=9, color=FG_MEDIUM)
        axis.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        axis.tick_params(axis="x", labelrotation=35, labelsize=8)
        axis.tick_params(axis="y", labelsize=8)
        axis.grid(axis="y", linestyle="--", alpha=0.3)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda v, p: f"{v:,.0f}"))
        figure.tight_layout(pad=2)

        canvas = FigureCanvasTkAgg(figure, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True,
                                     padx=12, pady=(0, 12))
        self.chart_canvas = canvas

    def _monthly_buckets(self, rentals):
        """Group completed rentals by (year, month); return last 12 months."""
        monthly = defaultdict(float)
        for r in rentals:
            if r.get("status") != "Returned":
                continue
            ret = r.get("actual_return_date")
            if not ret:
                continue
            try:
                parsed = datetime.strptime(str(ret).strip(), "%Y-%m-%d")
            except ValueError:
                continue
            fee = float(r.get("rental_fee", 0) or 0)
            late = float(r.get("late_fee", 0) or 0)
            monthly[(parsed.year, parsed.month)] += fee + late

        now = datetime.now()
        months = []
        for offset in range(11, -1, -1):
            m = now.month - offset
            y = now.year
            while m <= 0:
                m += 12
                y -= 1
            months.append((y, m))
        return months, monthly