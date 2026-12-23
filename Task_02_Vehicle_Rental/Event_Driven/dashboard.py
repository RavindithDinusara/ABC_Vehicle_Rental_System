import tkinter as tk
from datetime import datetime
from collections import defaultdict
from tk_helpers import *

class DashboardPage:
    # Display summary cards and a monthly income chart.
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

        for vehicle in vehicles:
            if vehicle.get("status") == "Available":
                available += 1
        active = 0

        for rental in rentals:
            if rental.get("status") == "Rented":
                active += 1

        self._build_cards(len(customers),len(vehicles),available,active)
        self._build_chart(rentals)

    def _build_cards(self, customer_count, vehicle_count,available, active):
        build_dashboard_cards(self.parent,customer_count,vehicle_count,available,active)

    def _build_chart(self, rentals):
        months, monthly_income = self._monthly_buckets(rentals)
        self.chart_canvas = build_dashboard_chart(self.parent,months,monthly_income)

    def _monthly_buckets(self, rentals):
        # Group completed rentals by month and return the last 12 months.
        monthly = defaultdict(float)

        for rental in rentals:
            if rental.get("status") != "Returned":
                continue
            returned = rental.get("actual_return_date")

            if not returned:
                continue
            try:
                parsed = datetime.strptime(str(returned).strip(), "%Y-%m-%d")

            except ValueError:
                continue

            fee = float(rental.get("rental_fee", 0) or 0)
            late = float(rental.get("late_fee", 0) or 0)
            monthly[(parsed.year, parsed.month)] += fee + late

        now = datetime.now()
        months = []

        for offset in range(11, -1, -1):
            month = now.month - offset
            year = now.year

            while month <= 0:
                month += 12
                year -= 1
            months.append((year, month))

        return months, monthly