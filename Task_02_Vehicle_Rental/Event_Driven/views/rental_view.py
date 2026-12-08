
import customtkinter as ctk
from tkinter import messagebox
from datetime import date


class RentalView:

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

        self.selected_customer = None
        self.selected_vehicle = None

        self.create_interface()
        self.load_active_rentals()

    def create_interface(self):

        self.parent.grid_columnconfigure(0, weight=1)

        # Page heading
        heading = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        heading.grid(
            row=0, column=0,
            sticky="ew", pady=(0, 12)
        )

        ctk.CTkLabel(
            heading,
            text="Vehicle Rental Operations",
            font=("Arial", 23, "bold"),
            text_color="#17243A"
        ).pack(anchor="w")

        ctk.CTkLabel(
            heading,
            text="Select a customer, choose an available vehicle and confirm the rental.",
            font=("Arial", 12),
            text_color="#64748B"
        ).pack(anchor="w", pady=(4, 0))

        # Customer and vehicle selection
        selection = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        selection.grid(
            row=1, column=0,
            sticky="ew", pady=(0, 12)
        )
        selection.grid_columnconfigure((0, 1), weight=1)

        self.create_customer_panel(selection)
        self.create_vehicle_panel(selection)

        # Rental schedule - directly after selection
        self.create_rental_form()

        # Active rental records - at the bottom
        self.create_records_section()

    def create_customer_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        panel.grid(
            row=0, column=0,
            sticky="nsew", padx=(0, 7)
        )

        ctk.CTkLabel(
            panel,
            text="1. Select Customer",
            font=("Arial", 16, "bold"),
            text_color="#17243A"
        ).pack(
            anchor="w", padx=16, pady=(13, 9)
        )

        self.customer_search = ctk.CTkEntry(
            panel,
            height=36,
            placeholder_text="Search customer ID or name..."
        )
        self.customer_search.pack(
            fill="x", padx=16
        )
        self.customer_search.bind(
            "<KeyRelease>", self.search_customers
        )

        self.customer_results = ctk.CTkScrollableFrame(
            panel,
            height=90,
            fg_color="#F8FAFC"
        )
        self.customer_results.pack(
            fill="x", padx=16, pady=8
        )

        self.customer_details = ctk.CTkLabel(
            panel,
            text="No customer selected.",
            font=("Arial", 11),
            text_color="#64748B",
            justify="left",
            anchor="w"
        )
        self.customer_details.pack(
            fill="x", padx=16, pady=(0, 13)
        )

    def create_vehicle_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        panel.grid(
            row=0, column=1,
            sticky="nsew", padx=(7, 0)
        )

        ctk.CTkLabel(
            panel,
            text="2. Select Available Vehicle",
            font=("Arial", 16, "bold"),
            text_color="#17243A"
        ).pack(
            anchor="w", padx=16, pady=(13, 9)
        )

        self.vehicle_search = ctk.CTkEntry(
            panel,
            height=36,
            placeholder_text="Search registration or model..."
        )
        self.vehicle_search.pack(
            fill="x", padx=16
        )
        self.vehicle_search.bind(
            "<KeyRelease>", self.search_vehicles
        )

        self.vehicle_results = ctk.CTkScrollableFrame(
            panel,
            height=90,
            fg_color="#F8FAFC"
        )
        self.vehicle_results.pack(
            fill="x", padx=16, pady=8
        )

        self.vehicle_details = ctk.CTkLabel(
            panel,
            text="No vehicle selected.",
            font=("Arial", 11),
            text_color="#64748B",
            justify="left",
            anchor="w"
        )
        self.vehicle_details.pack(
            fill="x", padx=16, pady=(0, 13)
        )

    def search_customers(self, event=None):

        self.selected_customer = None
        self.customer_details.configure(
            text="No customer selected.",
            text_color="#64748B"
        )

        self.clear_results(self.customer_results)

        keyword = self.customer_search.get().strip()

        if not keyword:
            return

        matches = self.customer_controller.search_customers(keyword)

        for customer in matches[:20]:

            text = (
                f'{customer.get("customer_id", "")}  |  '
                f'{customer.get("customer_name", "")}  |  '
                f'{customer.get("phone", "")}'
            )

            ctk.CTkButton(
                self.customer_results,
                text=text,
                height=30,
                anchor="w",
                fg_color="#FFFFFF",
                hover_color="#DBEAFE",
                text_color="#334155",
                command=lambda item=customer: self.select_customer(item)
            ).pack(fill="x", pady=2)

        if not matches:
            ctk.CTkLabel(
                self.customer_results,
                text="No matching customers found.",
                text_color="#94A3B8"
            ).pack(pady=8)

    def search_vehicles(self, event=None):

        self.selected_vehicle = None
        self.vehicle_details.configure(
            text="No vehicle selected.",
            text_color="#64748B"
        )

        self.clear_results(self.vehicle_results)

        keyword = self.vehicle_search.get().strip()

        if not keyword:
            return

        matches = self.vehicle_controller.search_vehicles(
            keyword,
            available_only=True
        )

        for vehicle in matches[:20]:

            text = (
                f'{vehicle.get("registration_number", "")}  |  '
                f'{vehicle.get("vehicle_model", "")}  |  '
                f'LKR {float(vehicle.get("daily_rate", 0)):,.2f}/day'
            )

            ctk.CTkButton(
                self.vehicle_results,
                text=text,
                height=30,
                anchor="w",
                fg_color="#FFFFFF",
                hover_color="#DCFCE7",
                text_color="#334155",
                command=lambda item=vehicle: self.select_vehicle(item)
            ).pack(fill="x", pady=2)

        if not matches:
            ctk.CTkLabel(
                self.vehicle_results,
                text="No available vehicles found.",
                text_color="#94A3B8"
            ).pack(pady=8)

    def select_customer(self, customer):

        self.selected_customer = customer

        self.customer_details.configure(
            text=(
                f'CUSTOMER: {customer.get("customer_name", "")}\n'
                f'CUSTOMER ID: {customer.get("customer_id", "")}\n'
                f'PHONE: {customer.get("phone", "")}'
            ),
            text_color="#059669"
        )

    def select_vehicle(self, vehicle):

        self.selected_vehicle = vehicle

        self.vehicle_details.configure(
            text=(
                f'VEHICLE: {vehicle.get("vehicle_model", "")}\n'
                f'REGISTRATION: {vehicle.get("registration_number", "")}\n'
                f'TYPE: {vehicle.get("vehicle_type", "")}\n'
                f'DAILY PRICE: LKR {float(vehicle.get("daily_rate", 0)):,.2f}'
            ),
            text_color="#059669"
        )

    def clear_results(self, container):

        for widget in container.winfo_children():
            widget.destroy()

    # Rental schedule
    def create_rental_form(self):

        form = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        form.grid(
            row=2, column=0,
            sticky="ew", pady=(0, 12)
        )

        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form,
            text="3. Rental Schedule & Confirmation",
            font=("Arial", 16, "bold"),
            text_color="#17243A"
        ).grid(
            row=0, column=0,
            sticky="w", padx=18, pady=(14, 10)
        )

        fields = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        fields.grid(
            row=1, column=0,
            sticky="ew", padx=12
        )
        fields.grid_columnconfigure((0, 1), weight=1)

        self.rental_date = self.create_date_field(
            fields,
            "Rental Date",
            date.today().isoformat(),
            0
        )

        self.expected_return_date = self.create_date_field(
            fields,
            "Expected Return Date",
            date.today().isoformat(),
            1
        )

        actions = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        actions.grid(
            row=2, column=0,
            sticky="ew", padx=18, pady=(12, 15)
        )

        ctk.CTkButton(
            actions,
            text="Confirm Rental",
            height=40,
            width=160,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.create_rental
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Clear Selection",
            height=40,
            width=145,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            command=self.clear_selection
        ).pack(side="left", padx=10)

    def create_date_field(self, parent, label, default, column):

        container = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        container.grid(
            row=0, column=column,
            sticky="ew", padx=7
        )

        ctk.CTkLabel(
            container,
            text=label,
            font=("Arial", 11, "bold"),
            text_color="#475569"
        ).pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(
            container,
            height=38
        )
        entry.pack(fill="x")
        entry.insert(0, default)

        return entry

    def create_rental(self):

        if not self.selected_customer:
            messagebox.showwarning(
                "Customer Required",
                "Search and select a customer first."
            )
            return

        if not self.selected_vehicle:
            messagebox.showwarning(
                "Vehicle Required",
                "Search and select an available vehicle first."
            )
            return

        try:

            rental = self.rental_controller.create_rental(
                self.selected_customer["customer_id"],
                self.selected_vehicle["registration_number"],
                self.rental_date.get().strip(),
                self.expected_return_date.get().strip()
            )

            messagebox.showinfo(
                "Rental Successful",
                f'Vehicle: {rental["vehicle_model"]}\n'
                f'Customer: {rental["customer_name"]}\n'
                f'Rental days: {rental["rental_days"]}\n'
                f'Daily rate: LKR {rental["daily_rate"]:,.2f}\n'
                f'Estimated rental fee: LKR {rental["rental_fee"]:,.2f}'
            )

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

        self.customer_details.configure(
            text="No customer selected.",
            text_color="#64748B"
        )

        self.vehicle_details.configure(
            text="No vehicle selected.",
            text_color="#64748B"
        )

    # Active rentals table at the bottom
    def create_records_section(self):

        records = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        records.grid(
            row=3, column=0,
            sticky="ew"
        )
        records.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(
            records,
            fg_color="transparent"
        )
        top.pack(
            fill="x", padx=18, pady=(14, 8)
        )

        ctk.CTkLabel(
            top,
            text="Active Rental Records",
            font=("Arial", 17, "bold"),
            text_color="#17243A"
        ).pack(side="left")

        self.rental_count = ctk.CTkLabel(
            top,
            text="0 active rentals",
            font=("Arial", 11),
            text_color="#64748B"
        )
        self.rental_count.pack(side="right")

        table_container = ctk.CTkFrame(
            records,
            fg_color="#FFFFFF"
        )
        table_container.pack(
            fill="x", expand=True, padx=12, pady=(0, 12)
        )

        columns = (
            "rental_id",
            "customer",
            "vehicle",
            "rental_date",
            "expected_return",
            "rental_fee",
            "status"
        )

        self.records_table = ctk.CTkScrollableFrame(
            table_container,
            height=190,
            fg_color="#FFFFFF"
        )
        self.records_table.pack(fill="both", expand=True)

        self.records_table.grid_columnconfigure(
            tuple(range(len(columns))),
            weight=1
        )

        headers = [
            "RENTAL ID",
            "CUSTOMER",
            "VEHICLE",
            "RENTAL DATE",
            "EXPECTED RETURN",
            "RENTAL FEE (LKR)",
            "STATUS"
        ]

        for column, title in enumerate(headers):

            ctk.CTkLabel(
                self.records_table,
                text=title,
                font=("Arial", 10, "bold"),
                text_color="#475569",
                fg_color="#F1F5F9",
                corner_radius=5,
                anchor="w"
            ).grid(
                row=0, column=column,
                sticky="ew", padx=3, pady=5, ipady=9
            )

    def load_active_rentals(self):

        for widget in self.records_table.winfo_children():

            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

        rentals = self.rental_controller.get_active_rentals()

        self.rental_count.configure(
            text=f"{len(rentals)} active rentals"
        )

        if not rentals:

            ctk.CTkLabel(
                self.records_table,
                text="No active rentals available.",
                text_color="#94A3B8"
            ).grid(
                row=1, column=0,
                columnspan=7, pady=25
            )

            return

        for row_index, rental in enumerate(rentals, start=1):

            values = [
                rental.get("rental_id", "-"),
                rental.get("customer_name", "-"),
                rental.get("registration_number", "-"),
                rental.get("rental_date", "-"),
                rental.get("expected_return_date", "-"),
                f'{float(rental.get("rental_fee", 0)):,.2f}',
                rental.get("status", "-")
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    self.records_table,
                    text=str(value),
                    font=("Arial", 10),
                    text_color=(
                        "#D97706" if column == 6 else "#334155"
                    ),
                    anchor="w"
                ).grid(
                    row=row_index, column=column,
                    sticky="ew", padx=7, pady=10
                )

    def build_schedule_section(self):
        # Retained for compatibility with the existing main.py.
        # The schedule is already created in create_interface().
        pass
