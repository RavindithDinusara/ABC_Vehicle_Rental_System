import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date
from database.json_database import JSONDatabase
from tk_helpers import (
    HoverButton, PlaceholderEntry, ScrollableFrame,
    blue_button, light_button, plain_field, section_title,
    table_header, clear_children,
    BG_WHITE, BG_MAIN, BG_HEADER_ROW, BG_ROW_SELECTED,
    FG_DARK, FG_MEDIUM, FG_LIGHT, FG_MUTED, STATUS_AVAILABLE,
    STATUS_RENTED, FONT_TITLE, FONT_SUBTITLE, FONT_BODY,
    FONT_BOLD, FONT_SMALL_BOLD, BG_HOVER,
)


class Rental:
    """Rental records and business rules."""

    def __init__(self, database=None, vehicle=None, customer=None):
        self.db = database or JSONDatabase()
        self.vehicle = vehicle
        self.customer = customer
        self.rentals = self.db.load_rentals()

    def get_all(self):
        return self.rentals

    def get_active_rentals(self):
        results = []
        for r in self.rentals:
            if r.get("status") == "Rented":
                results.append(r)
        return results

    def get_completed_rentals(self):
        results = []
        for r in self.rentals:
            if r.get("status") == "Returned":
                results.append(r)
        return results

    def create_rental(self, customer_id, registration, rental_date, expected_return_date):
        if not self.customer or not self.vehicle:
            raise RuntimeError("Required objects are not connected.")
        customer = self.customer.find_by_id(customer_id)
        if not customer:
            raise ValueError("Customer not found.")
        vehicle = self.vehicle.find_by_registration(registration)
        if not vehicle:
            raise ValueError("Vehicle not found.")
        if vehicle.get("status") != "Available":
            raise ValueError("Vehicle is not available.")
        try:
            start = datetime.strptime(rental_date, "%Y-%m-%d").date()
            end = datetime.strptime(expected_return_date, "%Y-%m-%d").date()
        except ValueError as e:
            raise ValueError("Dates must use YYYY-MM-DD format.") from e
        if end < start:
            raise ValueError("Return date cannot be before rental date.")

        daily_rate = float(vehicle["daily_rate"])
        days = max(1, (end - start).days)
        fee = daily_rate * days

        rental = {
            "rental_id": f"R{len(self.rentals) + 1:05d}",
            "customer_id": customer["customer_id"],
            "customer_name": customer["customer_name"],
            "registration_number": vehicle["registration_number"],
            "vehicle_model": vehicle["vehicle_model"],
            "daily_rate": daily_rate,
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "actual_return_date": None,
            "rental_days": days,
            "rental_fee": fee,
            "late_days": 0,
            "late_fee": 0.0,
            "total_fee": fee,
            "status": "Rented",
        }
        vehicle.update({
            "status": "Rented",
            "rented_by": customer["customer_id"],
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "estimated_rental_fee": fee,
        })
        self.rentals.append(rental)
        self.vehicle.save()
        self.db.save_rentals(self.rentals)
        return rental


class RentalPage:
    """Tkinter page for creating rentals."""

    def __init__(self, parent, customer, vehicle, rental):
        self.parent = parent
        self.customer = customer
        self.vehicle = vehicle
        self.rental = rental
        self.selected_customer = None
        self.selected_vehicle = None
        self._build()
        self._load_active()

    def _build(self):
        # Two-panel selection area
        selection = tk.Frame(self.parent, bg=BG_MAIN)
        selection.pack(fill="x", pady=(0, 12))

        self._build_customer_panel(selection)
        self._build_vehicle_panel(selection)
        self._build_schedule()
        self._build_records()

    def _build_customer_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_WHITE)
        panel.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tk.Label(panel, text="1. Select Customer", font=FONT_SUBTITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", padx=14, pady=(12, 8))

        self.customer_search = PlaceholderEntry(
            panel, font=FONT_BODY,
            placeholder="Search customer ID or name...")
        self.customer_search.pack(fill="x", padx=14, ipady=5)
        self.customer_search.bind("<KeyRelease>", self._on_customer_search)

        self.customer_results = ScrollableFrame(panel, bg=BG_WHITE, height=85)
        self.customer_results.pack(fill="x", padx=14, pady=8)

        self.customer_details = tk.Label(
            panel, text="No customer selected.", font=FONT_BODY,
            fg=FG_LIGHT, bg=BG_WHITE, justify="left", anchor="w")
        self.customer_details.pack(fill="x", padx=14, pady=(0, 12))

    def _build_vehicle_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_WHITE)
        panel.pack(side="left", fill="both", expand=True, padx=(6, 0))
        tk.Label(panel, text="2. Select Available Vehicle", font=FONT_SUBTITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", padx=14, pady=(12, 8))

        self.vehicle_search = PlaceholderEntry(
            panel, font=FONT_BODY,
            placeholder="Search registration or model...")
        self.vehicle_search.pack(fill="x", padx=14, ipady=5)
        self.vehicle_search.bind("<KeyRelease>", self._on_vehicle_search)

        self.vehicle_results = ScrollableFrame(panel, bg=BG_WHITE, height=85)
        self.vehicle_results.pack(fill="x", padx=14, pady=8)

        self.vehicle_details = tk.Label(
            panel, text="No vehicle selected.", font=FONT_BODY,
            fg=FG_LIGHT, bg=BG_WHITE, justify="left", anchor="w")
        self.vehicle_details.pack(fill="x", padx=14, pady=(0, 12))

    def _build_schedule(self):
        form = tk.Frame(self.parent, bg=BG_WHITE)
        form.pack(fill="x", pady=(0, 12))
        section_title(form, "3. Rental Schedule & Confirmation")

        fields = tk.Frame(form, bg=BG_WHITE)
        fields.pack(fill="x", padx=12, pady=(0, 8))
        self.rental_date = plain_field(fields, "Rental Date",
                                        date.today().isoformat())
        self.expected_return = plain_field(fields, "Expected Return Date",
                                            date.today().isoformat())

        actions = tk.Frame(form, bg=BG_WHITE)
        actions.pack(fill="x", padx=18, pady=(8, 14))
        blue_button(actions, "Confirm Rental", self.create_rental, 16).pack(side="left", ipady=6)
        light_button(actions, "Clear Selection", self.clear_selection, 15).pack(side="left", padx=10, ipady=6)

    def _build_records(self):
        records = tk.Frame(self.parent, bg=BG_WHITE)
        records.pack(fill="both", expand=True)

        top = tk.Frame(records, bg=BG_WHITE)
        top.pack(fill="x", padx=16, pady=(12, 6))
        tk.Label(top, text="Active Rental Records", font=FONT_TITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(side="left")
        self.rental_count = tk.Label(top, text="0 active rentals",
                                     font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE)
        self.rental_count.pack(side="right")

        headers = ["RENTAL ID", "CUSTOMER", "VEHICLE", "RENTAL DATE",
                   "EXPECTED RETURN", "RENTAL FEE", "STATUS"]
        table_header(records, headers)
        self.rows_frame = ScrollableFrame(records, bg=BG_WHITE, height=190)
        self.rows_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ---------- Search events ----------
    def _on_customer_search(self, event=None):
        self.selected_customer = None
        self.customer_details.configure(text="No customer selected.", fg=FG_LIGHT)
        clear_children(self.customer_results)
        keyword = self.customer_search.get().strip()
        if not keyword:
            return
        matches = self.customer.search(keyword)
        count = 0
        for c in matches:
            if count >= 20:
                break
            text = (f'{c.get("customer_id", "")}  |  '
                    f'{c.get("customer_name", "")}  |  '
                    f'{c.get("phone", "")}')
            HoverButton(self.customer_results, text=text,
                        anchor="w", justify="left",
                        bg=BG_WHITE, hover_color=BG_HOVER, fg=FG_MEDIUM,
                        font=FONT_BODY,
                        command=lambda item=c: self._select_customer(item)
                        ).pack(fill="x", pady=2, ipady=3)
            count += 1
        if not matches:
            tk.Label(self.customer_results, text="No matching customers found.",
                     fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY).pack(pady=8)

    def _on_vehicle_search(self, event=None):
        self.selected_vehicle = None
        self.vehicle_details.configure(text="No vehicle selected.", fg=FG_LIGHT)
        clear_children(self.vehicle_results)
        keyword = self.vehicle_search.get().strip()
        if not keyword:
            return
        matches = self.vehicle.search(keyword, available_only=True)
        count = 0
        for v in matches:
            if count >= 20:
                break
            text = (f'{v.get("registration_number", "")}  |  '
                    f'{v.get("vehicle_model", "")}  |  '
                    f'LKR {float(v.get("daily_rate", 0)):,.2f}/day')
            HoverButton(self.vehicle_results, text=text,
                        anchor="w", justify="left",
                        bg=BG_WHITE, hover_color=BG_HOVER, fg=FG_MEDIUM,
                        font=FONT_BODY,
                        command=lambda item=v: self._select_vehicle(item)
                        ).pack(fill="x", pady=2, ipady=3)
            count += 1
        if not matches:
            tk.Label(self.vehicle_results, text="No available vehicles found.",
                     fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY).pack(pady=8)

    def _select_customer(self, customer):
        self.selected_customer = customer
        self.customer_details.configure(
            text=(f'CUSTOMER: {customer.get("customer_name", "")}\n'
                  f'ID: {customer.get("customer_id", "")}\n'
                  f'PHONE: {customer.get("phone", "")}'),
            fg=STATUS_AVAILABLE)

    def _select_vehicle(self, vehicle):
        self.selected_vehicle = vehicle
        self.vehicle_details.configure(
            text=(f'VEHICLE: {vehicle.get("vehicle_model", "")}\n'
                  f'REGISTRATION: {vehicle.get("registration_number", "")}\n'
                  f'TYPE: {vehicle.get("vehicle_type", "")}\n'
                  f'RATE: LKR {float(vehicle.get("daily_rate", 0)):,.2f}/day'),
            fg=STATUS_AVAILABLE)

    def clear_selection(self):
        self.selected_customer = None
        self.selected_vehicle = None
        self.customer_search.delete(0, "end")
        self.vehicle_search.delete(0, "end")
        clear_children(self.customer_results)
        clear_children(self.vehicle_results)
        self.customer_details.configure(text="No customer selected.", fg=FG_LIGHT)
        self.vehicle_details.configure(text="No vehicle selected.", fg=FG_LIGHT)

    def create_rental(self):
        if not self.selected_customer:
            messagebox.showwarning("Customer Required", "Select a customer first.")
            return
        if not self.selected_vehicle:
            messagebox.showwarning("Vehicle Required", "Select a vehicle first.")
            return
        if not messagebox.askyesno(
            "Confirm Vehicle Rent",
            f"Rent '{self.selected_vehicle['vehicle_model']}' to "
            f"{self.selected_customer['customer_name']}?"):
            return
        try:
            rental = self.rental.create_rental(
                self.selected_customer["customer_id"],
                self.selected_vehicle["registration_number"],
                self.rental_date.get().strip(),
                self.expected_return.get().strip(),
            )
            messagebox.showinfo(
                "Rental Successful",
                f'Vehicle: {rental["vehicle_model"]}\n'
                f'Customer: {rental["customer_name"]}\n'
                f'Days: {rental["rental_days"]}\n'
                f'Fee: LKR {rental["rental_fee"]:,.2f}')
            self.clear_selection()
            self._load_active()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Rental Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

    def _load_active(self):
        clear_children(self.rows_frame)
        rentals = self.rental.get_active_rentals()
        self.rental_count.configure(text=f"{len(rentals)} active rentals")
        if not rentals:
            tk.Label(self.rows_frame, text="No active rentals.",
                     fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY).pack(pady=20)
            return
        for r in rentals:
            row = tk.Frame(self.rows_frame, bg=BG_WHITE)
            row.pack(fill="x", padx=3, pady=2)
            values = [
                r.get("rental_id", "-"),
                r.get("customer_name", "-"),
                r.get("registration_number", "-"),
                r.get("rental_date", "-"),
                r.get("expected_return_date", "-"),
                f'{float(r.get("rental_fee", 0)):,.2f}',
                r.get("status", "-"),
            ]
            for i, val in enumerate(values):
                fg = STATUS_RENTED if i == 6 else FG_MEDIUM
                tk.Label(row, text=str(val), font=FONT_BODY,
                         fg=fg, bg=BG_WHITE, anchor="w").pack(
                    side="left", fill="x", expand=True, padx=7, pady=8)