import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date
from database.json_database import JSONDatabase
from tk_helpers import HoverButton, PlaceholderEntry, ScrollableFrame

class Rental:
    #Rental records fuctions
    def __init__(self, database=None, vehicle=None, customer=None):
        self.db = database or JSONDatabase()
        self.vehicle = vehicle
        self.customer = customer
        self.rentals = self.db.load_rentals()

    def get_all(self):
        return self.rentals

    def get_active_rentals(self):
        return [r for r in self.rentals if r.get("status") == "Rented"]

    def get_completed_rentals(self):
        return [r for r in self.rentals if r.get("status") == "Returned"]

    def create_rental(self, customer_id, registration,rental_date, expected_return_date):
        if not self.customer or not self.vehicle:
            raise RuntimeError("Required objects are not connected.")

        # Resolve customer and vehicle by identifier
        customer = self.customer.find_by_id(customer_id)
        if not customer:
            raise ValueError("Customer not found.")

        vehicle = self.vehicle.find_by_registration(registration)
        if not vehicle:
            raise ValueError("Vehicle not found.")

        if vehicle.get("status") != "Available":
            raise ValueError("Vehicle is not available.")

        # Parse and validate the rental date range
        try:
            start = datetime.strptime(rental_date, "%Y-%m-%d").date()
            end = datetime.strptime(expected_return_date, "%Y-%m-%d").date()
        except ValueError as error:
            raise ValueError("Dates must use YYYY-MM-DD format.") from error

        if end < start:
            raise ValueError("Return date cannot be before rental date.")

        # Charge a minimum of one day
        daily_rate = float(vehicle["daily_rate"])
        rental_days = max(1, (end - start).days)
        rental_fee = daily_rate * rental_days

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
            "rental_days": rental_days,
            "rental_fee": rental_fee,
            "late_days": 0,
            "late_fee": 0.0,
            "total_fee": rental_fee,
            "status": "Rented",
        }

        # Mark the vehicle as rented
        vehicle.update({
            "status": "Rented",
            "rented_by": customer["customer_id"],
            "rental_date": rental_date,
            "expected_return_date": expected_return_date,
            "estimated_rental_fee": rental_fee,
        })
        self.rentals.append(rental)
        self.vehicle.save()
        self.db.save_rentals(self.rentals)
        return rental

class RentalPage:
    #Tkinter page
    def __init__(self, parent, customer, vehicle, rental):
        self.parent = parent
        self.customer = customer
        self.vehicle = vehicle
        self.rental = rental
        self.selected_customer = None
        self.selected_vehicle = None
        self.create_interface()
        self.load_active_rentals()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)

        selection = tk.Frame(self.parent, bg="#F4F6FA")
        selection.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        selection.grid_columnconfigure((0, 1), weight=1)

        self.create_customer_panel(selection)
        self.create_vehicle_panel(selection)
        self.create_rental_form()
        self.create_records_section()

    def create_customer_panel(self, parent):
        panel = tk.Frame(parent, bg="#FFFFFF", bd=0)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(panel, text="1. Select Customer",
                 font=("Segoe UI", 12, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(anchor="w", padx=14, pady=(12, 8))

        self.customer_search = PlaceholderEntry(
            panel, font=("Segoe UI", 9),placeholder="Search customer ID or name...")
        self.customer_search.pack(fill="x", padx=14, ipady=5)
        self.customer_search.bind("<KeyRelease>", self.search_customers)

        self.customer_results = ScrollableFrame(panel, bg="#F8FAFC", height=85)
        self.customer_results.pack(fill="x", padx=14, pady=8)

        self.customer_details = tk.Label(
            panel, text="No customer selected.", font=("Segoe UI", 9),
            fg="#64748B", bg="#FFFFFF", justify="left", anchor="w")
        self.customer_details.pack(fill="x", padx=14, pady=(0, 12))

    def create_vehicle_panel(self, parent):
        panel = tk.Frame(parent, bg="#FFFFFF", bd=0)
        panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(panel, text="2. Select Available Vehicle",
                 font=("Segoe UI", 12, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(anchor="w", padx=14, pady=(12, 8))

        self.vehicle_search = PlaceholderEntry(
            panel, font=("Segoe UI", 9),
            placeholder="Search registration or model...")
        self.vehicle_search.pack(fill="x", padx=14, ipady=5)
        self.vehicle_search.bind("<KeyRelease>", self.search_vehicles)

        self.vehicle_results = ScrollableFrame(panel, bg="#F8FAFC", height=85)
        self.vehicle_results.pack(fill="x", padx=14, pady=8)

        self.vehicle_details = tk.Label(
            panel, text="No vehicle selected.", font=("Segoe UI", 9),
            fg="#64748B", bg="#FFFFFF", justify="left", anchor="w")
        self.vehicle_details.pack(fill="x", padx=14, pady=(0, 12))

    def search_customers(self, event=None):
        self.selected_customer = None
        self.customer_details.configure(text="No customer selected.",fg="#64748B")
        self.clear_results(self.customer_results)
        keyword = self.customer_search.get().strip()
        if not keyword:
            return
        matches = self.customer.search(keyword)
        for customer in matches[:20]:
            text = (f'{customer.get("customer_id", "")}  |  '
                    f'{customer.get("customer_name", "")}  |  '
                    f'{customer.get("phone", "")}')
            HoverButton(
                self.customer_results, text=text, anchor="w", justify="left",
                bg="#FFFFFF", hover_color="#DBEAFE", fg="#334155",
                font=("Segoe UI", 9),
                command=lambda item=customer: self.select_customer(item),
            ).pack(fill="x", pady=2, ipady=3)
        if not matches:
            tk.Label(self.customer_results,
                     text="No matching customers found.",
                     fg="#94A3B8", bg="#F8FAFC",
                     font=("Segoe UI", 9)).pack(pady=8)

    def search_vehicles(self, event=None):
        self.selected_vehicle = None
        self.vehicle_details.configure(text="No vehicle selected.",fg="#64748B")
        self.clear_results(self.vehicle_results)
        keyword = self.vehicle_search.get().strip()
        if not keyword:
            return
        matches = self.vehicle.search(keyword, available_only=True)
        for vehicle in matches[:20]:
            text = (f'{vehicle.get("registration_number", "")}  |  '
                    f'{vehicle.get("vehicle_model", "")}  |  '
                    f'LKR {float(vehicle.get("daily_rate", 0)):,.2f}/day')
            HoverButton(
                self.vehicle_results, text=text, anchor="w", justify="left",
                bg="#FFFFFF", hover_color="#DCFCE7", fg="#334155",
                font=("Segoe UI", 9),
                command=lambda item=vehicle: self.select_vehicle(item),
            ).pack(fill="x", pady=2, ipady=3)
        if not matches:
            tk.Label(self.vehicle_results,
                     text="No available vehicles found.",
                     fg="#94A3B8", bg="#F8FAFC",
                     font=("Segoe UI", 9)).pack(pady=8)

    def select_customer(self, customer):
        self.selected_customer = customer
        self.customer_details.configure(
            text=(f'CUSTOMER: {customer.get("customer_name", "")}\n'
                  f'CUSTOMER ID: {customer.get("customer_id", "")}\n'
                  f'PHONE: {customer.get("phone", "")}'),fg="#059669")

    def select_vehicle(self, vehicle):
        self.selected_vehicle = vehicle
        self.vehicle_details.configure(
            text=(f'VEHICLE: {vehicle.get("vehicle_model", "")}\n'
                  f'REGISTRATION: {vehicle.get("registration_number", "")}\n'
                  f'TYPE: {vehicle.get("vehicle_type", "")}\n'
                  f'DAILY PRICE: LKR {float(vehicle.get("daily_rate", 0)):,.2f}'),fg="#059669")

    def clear_results(self, container):
        for widget in container.winfo_children():
            widget.destroy()

    def create_rental_form(self):
        form = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        form.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        form.grid_columnconfigure(0, weight=1)
        tk.Label(form, text="3. Rental Schedule & Confirmation",
                 font=("Segoe UI", 12, "bold"),
                 fg="#17243A", bg="#FFFFFF").grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 8))
        fields = tk.Frame(form, bg="#FFFFFF")
        fields.grid(row=1, column=0, sticky="ew", padx=12)
        fields.grid_columnconfigure((0, 1), weight=1)

        self.rental_date = self.create_date_field(
            fields, "Rental Date", date.today().isoformat(), 0)
        self.expected_return_date = self.create_date_field(
            fields, "Expected Return Date", date.today().isoformat(), 1)

        actions = tk.Frame(form, bg="#FFFFFF")
        actions.grid(row=2, column=0, sticky="ew", padx=16, pady=(10, 14))
        HoverButton(actions, text="Confirm Rental", width=16,
                    bg="#2563EB", hover_color="#1D4ED8", fg="white",
                    font=("Segoe UI", 9),
                    command=self.create_rental).pack(side="left", ipady=6)
        HoverButton(actions, text="Clear Selection", width=15,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.clear_selection).pack(side="left", padx=10, ipady=6)

    def create_date_field(self, parent, label, default, column):
        container = tk.Frame(parent, bg="#FFFFFF")
        container.grid(row=0, column=column, sticky="ew", padx=6)
        tk.Label(container, text=label, font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 4))
        entry = tk.Entry(container, font=("Segoe UI", 9),relief="solid", bd=1)
        entry.pack(fill="x", ipady=5)
        entry.insert(0, default)
        return entry

    def create_rental(self):
        if not self.selected_customer:
            messagebox.showwarning("Customer Required","select a customer first.")
            return
        if not self.selected_vehicle:
            messagebox.showwarning("Vehicle Required","select an available vehicle first.")
            return
        if not messagebox.askyesno(
            "Confirm Vehicle Rent",
            ("Are you sure want to Rent ?\n\n"
             f"Vehicle:{self.selected_vehicle.get('vehicle_model', '')}\n"
             f"Registration:{self.selected_vehicle.get('registration_number', '')}\n"
             f"Customer: {self.selected_customer.get('customer_name', '')}\n")):
            return
        try:
            rental = self.rental.create_rental(
                self.selected_customer["customer_id"],
                self.selected_vehicle["registration_number"],
                self.rental_date.get().strip(),
                self.expected_return_date.get().strip(),
            )
            messagebox.showinfo(
                "Rental Successful",
                f'Vehicle: {rental["vehicle_model"]}\n'
                f'Customer: {rental["customer_name"]}\n'
                f'Rental days: {rental["rental_days"]}\n'
                f'Daily rate: LKR {rental["daily_rate"]:,.2f}\n'
                f'Estimated rental fee: LKR {rental["rental_fee"]:,.2f}')
            self.clear_selection()
            self.load_active_rentals()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Rental Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def clear_selection(self):
        self.selected_customer = None
        self.selected_vehicle = None
        self.customer_search.delete(0, "end")
        self.vehicle_search.delete(0, "end")
        self.clear_results(self.customer_results)
        self.clear_results(self.vehicle_results)
        self.customer_details.configure(text="No customer selected.",fg="#64748B")
        self.vehicle_details.configure(text="No vehicle selected.",fg="#64748B")

    def create_records_section(self):
        records = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        records.grid(row=3, column=0, sticky="ew")
        records.grid_columnconfigure(0, weight=1)

        top = tk.Frame(records, bg="#FFFFFF")
        top.pack(fill="x", padx=16, pady=(12, 6))
        tk.Label(top, text="Active Rental Records",
                 font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(side="left")
        self.rental_count = tk.Label(top, text="0 active rentals",
                                     font=("Segoe UI", 9),
                                     fg="#64748B", bg="#FFFFFF")
        self.rental_count.pack(side="right")

        table_container = tk.Frame(records, bg="#FFFFFF")
        table_container.pack(fill="x", expand=True, padx=10, pady=(0, 10))
        columns = ("rental_id", "customer", "vehicle", "rental_date",
                   "expected_return", "rental_fee", "status")
        self.records_table = ScrollableFrame(table_container, bg="#FFFFFF",height=190)
        self.records_table.pack(fill="both", expand=True)
        self.records_table.grid_columnconfigure(tuple(range(len(columns))),weight=1)
        headers = ["RENTAL ID", "CUSTOMER", "VEHICLE", "RENTAL DATE",
                   "EXPECTED RETURN", "RENTAL FEE (LKR)", "STATUS"]
        for column, title in enumerate(headers):
            tk.Label(self.records_table, text=title,
                     font=("Segoe UI", 8, "bold"), fg="#475569",
                     bg="#F1F5F9", anchor="w").grid(
                row=0, column=column, sticky="ew", padx=3, pady=4, ipady=7)

    def load_active_rentals(self):
        for widget in self.records_table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

        rentals = self.rental.get_active_rentals()
        self.rental_count.configure(text=f"{len(rentals)} active rentals")

        if not rentals:
            tk.Label(self.records_table,
                     text="No active rentals available.",
                     fg="#94A3B8", bg="#FFFFFF",
                     font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=7, pady=20)
            return

        for row_index, rental in enumerate(rentals, start=1):
            values = [
                rental.get("rental_id", "-"),
                rental.get("customer_name", "-"),
                rental.get("registration_number", "-"),
                rental.get("rental_date", "-"),
                rental.get("expected_return_date", "-"),
                f'{float(rental.get("rental_fee", 0)):,.2f}',
                rental.get("status", "-"),
            ]
            for column, value in enumerate(values):
                tk.Label(self.records_table, text=str(value),
                         font=("Segoe UI", 9),
                         fg="#D97706" if column == 6 else "#334155",
                         bg="#FFFFFF", anchor="w").grid(
                    row=row_index, column=column,
                    sticky="ew", padx=7, pady=8)