from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox
from tk_helpers import HoverButton, PlaceholderEntry, ScrollableFrame, setup_styles

class Return:
    #Vehicle return functions
    def __init__(self, rental, vehicle, settings):
        self.rental = rental
        self.vehicle = vehicle
        self.settings = settings

    def get_active_rentals(self):
        return self.rental.get_active_rentals()

    def get_completed_rentals(self):
        return self.rental.get_completed_rentals()

    def process_return(self, registration, actual_return_date):
        registration = str(registration).strip().upper()

        # Locate the active rental matching this registration
        rental = next(
            (item for item in self.rental.rentals
             if item.get("registration_number", "").upper() == registration
             and item.get("status") == "Rented"),
            None,
        )
        if not rental:
            raise ValueError("No active rental found for this vehicle.")
        # Parse all three dates involved
        try:
            actual_date = datetime.strptime(actual_return_date, "%Y-%m-%d").date()
            rental_date = datetime.strptime(rental["rental_date"], "%Y-%m-%d").date()
            expected_date = datetime.strptime(rental["expected_return_date"], "%Y-%m-%d").date()
        except (ValueError, KeyError) as error:
            raise ValueError("Invalid rental or return date.") from error

        if actual_date < rental_date:
            raise ValueError("Return date cannot be before rental date.")

        # Compute late fee from settings
        late_days = max(0, (actual_date - expected_date).days)
        late_fee = late_days * self.settings.get_late_fee()

        rental["actual_return_date"] = actual_return_date
        rental["late_days"] = late_days
        rental["late_fee"] = late_fee
        rental["total_fee"] = float(rental["rental_fee"]) + late_fee
        rental["status"] = "Returned"

        # Release the vehicle back to available status
        vehicle = self.vehicle.find_by_registration(registration)
        if not vehicle:
            raise ValueError("Vehicle record not found.")

        vehicle.update({
            "status": "Available",
            "rented_by": None,
            "rental_date": None,
            "expected_return_date": None,
            "estimated_rental_fee": 0.00,
        })
        self.vehicle.save()
        self.rental.db.save_rentals(self.rental.rentals)
        return rental

class ReturnPage:
    #Tkinter page 
    def __init__(self, parent, returns, settings):
        self.parent = parent
        self.returns = returns
        self.settings = settings
        self.selected_rental = None
        self.search_results = []
        self.create_interface()
        self.load_active_rentals()
        self.load_completed_returns()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(1, weight=1)
        self.create_search_section()
        self.create_return_section()
        self.create_records_section()

    def create_search_section(self):
        panel = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        panel.grid(row=0, column=0, sticky="nsew", padx=(22, 7), pady=8)
        panel.grid_columnconfigure(0, weight=1)

        tk.Label(panel, text="Find an Active Rental",
                 font=("Segoe UI", 13, "bold"),
                 fg="black", bg="#FFFFFF").grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        self.search_entry = PlaceholderEntry(panel, font=("Segoe UI", 9),
            placeholder="Search by registration number or vehicle model...")
        self.search_entry.grid(row=1, column=0, sticky="ew",padx=16, pady=(0, 10), ipady=5)
        self.search_entry.bind("<KeyRelease>", self.search_rentals)

        tk.Label(panel, text="Matching active rentals",font=("Segoe UI", 8, "bold"),
                 fg="#475569", bg="#FFFFFF").grid(
            row=2, column=0, sticky="w", padx=16, pady=(0, 4))

        self.search_results_frame = ScrollableFrame(panel, bg="#FFFFFF", height=105)
        self.search_results_frame.grid(row=3, column=0, sticky="ew",padx=16, pady=(0, 14))
        self.search_results_frame.grid_columnconfigure(0, weight=1)

    def create_return_section(self):
        self.return_panel = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        self.return_panel.grid(row=0, column=1, sticky="nsew",padx=(7, 22), pady=8)
        self.return_panel.grid_columnconfigure(0, weight=1)

        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_columnconfigure(1, weight=1)

        tk.Label(self.return_panel, text="Return Details",font=("Segoe UI", 13, "bold"),
                 fg="black", bg="#FFFFFF").grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 10))

        self.details_label = tk.Label(
            self.return_panel,
            text="Search and select an active rental to view its details.",
            justify="left", anchor="w", fg="gray", bg="#FFFFFF",
            font=("Segoe UI", 9))
        self.details_label.grid(row=1, column=0, sticky="ew", padx=16, pady=6)

        date_frame = tk.Frame(self.return_panel, bg="#FFFFFF")
        date_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=10)
        date_frame.grid_columnconfigure(1, weight=1)

        tk.Label(date_frame, text="Actual Return Date",
                 font=("Segoe UI", 9, "bold"),
                 fg="black", bg="#FFFFFF").grid(row=0, column=0, sticky="w", padx=(0, 12))

        self.actual_return_entry = tk.Entry(date_frame, width=18,
                                            font=("Segoe UI", 9),
                                            relief="solid", bd=1)
        self.actual_return_entry.grid(row=0, column=1, sticky="w", ipady=5)
        self.actual_return_entry.insert(0, date.today().isoformat())
        self.actual_return_entry.bind(
            "<KeyRelease>", lambda event: self.update_fee_preview())

        self.preview_label = tk.Label(
            self.return_panel,
            text="Fee preview will appear after selecting a rental.",
            justify="left", anchor="w", font=("Segoe UI", 11, "bold"),
            fg="black", bg="#FFFFFF")
        self.preview_label.grid(row=3, column=0, sticky="ew", padx=16, pady=6)

        self.process_button = HoverButton(
            self.return_panel, text="Process Vehicle Return",
            bg="#2563EB", hover_color="#1D4ED8", fg="white",
            font=("Segoe UI", 9), command=self.process_return,
            state="disabled")
        self.process_button.grid(row=4, column=0, sticky="w",
                                 padx=16, pady=(10, 16), ipady=6)

    def create_records_section(self):
        records = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        records.grid(row=1, column=0, columnspan=2, sticky="nsew",
                     padx=22, pady=8)
        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(0, weight=1)

        self.records_tab = ttk.Notebook(records)
        self.records_tab.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        active_tab = tk.Frame(self.records_tab, bg="#FFFFFF")
        completed_tab = tk.Frame(self.records_tab, bg="#FFFFFF")
        self.records_tab.add(active_tab, text="Active Rentals")
        self.records_tab.add(completed_tab, text="Completed Returns")

        self.active_table = self.create_table(
            active_tab,
            ("rental_id", "registration", "vehicle", "customer",
             "rental_date", "expected_date", "rental_fee"),
            ("Rental ID", "Registration", "Vehicle", "Customer",
             "Rental Date", "Expected Return", "Rental Fee"))

        self.completed_table = self.create_table(
            completed_tab,
            ("rental_id", "registration", "customer", "actual_date",
             "late_days", "late_fee", "total_fee"),
            ("Rental ID", "Registration", "Customer", "Actual Return",
             "Late Days", "Late Fee", "Total Fee"))

    def create_table(self, parent, columns, headings):
        container = tk.Frame(parent, bg="#FFFFFF")
        container.pack(fill="both", expand=True, padx=5, pady=5)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        # Configure the shared ttk styles once, from tk_helpers.
        setup_styles()

        table = ttk.Treeview(container, columns=columns,show="headings", height=7)
        for column, heading in zip(columns, headings):
            table.heading(column, text=heading)
            table.column(column, width=115, minwidth=85, anchor="center")

        vertical = ttk.Scrollbar(container, orient="vertical",command=table.yview)
        horizontal = ttk.Scrollbar(container, orient="horizontal",command=table.xview)
        table.configure(yscrollcommand=vertical.set,xscrollcommand=horizontal.set)
        table.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        return table

    def search_rentals(self, event=None):
        keyword = self.search_entry.get().strip().casefold()
        for widget in self.search_results_frame.winfo_children():
            widget.destroy()
        self.search_results = self.returns.get_active_rentals()
        if not keyword:
            return
        matches = [
            r for r in self.search_results
            if keyword in r.get("registration_number", "").casefold()
            or keyword in r.get("vehicle_model", "").casefold()
            or keyword in r.get("customer_name", "").casefold()
            or keyword in r.get("customer_id", "").casefold()
        ]
        if not matches:
            tk.Label(self.search_results_frame,text="No matching active rentals found.",
                     fg="gray", bg="#FFFFFF",
                     font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", padx=8, pady=8)
            return
        for index, rental in enumerate(matches):
            text = (f"{rental.get('registration_number', '')}  |  "
                    f"{rental.get('vehicle_model', '')}  |  "
                    f"{rental.get('customer_name', '')}  |  "
                    f"Expected: {rental.get('expected_return_date', '')}")
            HoverButton(
                self.search_results_frame,
                text=text, anchor="w", justify="left",
                bg="#FFFFFF", hover_color="#F1F5F9", fg="black",
                font=("Segoe UI", 9),
                command=lambda selected=rental: self.select_rental(selected),
            ).grid(row=index, column=0, sticky="ew", padx=5, pady=2, ipady=3)

    def select_rental(self, rental):
        self.selected_rental = rental
        self.details_label.configure(
            text=(f"Vehicle: {rental.get('vehicle_model', '')}\n"
                  f"Registration: {rental.get('registration_number', '')}\n"
                  f"Customer: {rental.get('customer_name', '')} "
                  f"({rental.get('customer_id', '')})\n"
                  f"Rental Date: {rental.get('rental_date', '')}\n"
                  f"Expected Return: {rental.get('expected_return_date', '')}\n"
                  f"Daily Rate: LKR {float(rental.get('daily_rate', 0)):,.2f}\n"
                  f"Original Rental Fee: LKR {float(rental.get('rental_fee', 0)):,.2f}"),
            fg="black")
        self.process_button.configure(state="normal")
        self.update_fee_preview()

    def update_fee_preview(self):
        if not self.selected_rental:
            return
        try:
            actual = datetime.strptime(self.actual_return_entry.get().strip(), "%Y-%m-%d").date()
            expected = datetime.strptime(self.selected_rental["expected_return_date"], "%Y-%m-%d").date()
            rental_date = datetime.strptime(self.selected_rental["rental_date"], "%Y-%m-%d").date()

            if actual < rental_date:
                self.preview_label.configure(
                    text="Invalid return date: date cannot be before rental date.")
                return

            late_days = max(0, (actual - expected).days)
            late_rate = self.settings.get_late_fee()
            late_fee = late_days * late_rate
            rental_fee = float(self.selected_rental.get("rental_fee", 0))
            total = rental_fee + late_fee
            self.preview_label.configure(
                text=(f"Late Days: {late_days}     |     "
                      f"Late Fee: LKR {late_fee:,.2f}     |     "
                      f"Total Fee: LKR {total:,.2f}"))
        except (ValueError, KeyError, TypeError):
            self.preview_label.configure(text="Enter a valid return date using YYYY-MM-DD.")

    def process_return(self):
        if not self.selected_rental:
            messagebox.showwarning("No Rental Selected","Please select an active rental first.")
            return
        actual_date = self.actual_return_entry.get().strip()
        if not messagebox.askyesno(
            "Confirm Vehicle return",
            ("Are you sure want to return ?\n\n"
             f"Vehicle:{self.selected_rental.get('vehicle_model', '')}\n"
             f"Registration:{self.selected_rental.get('registration_number', '')}\n"
             f"Customer: {self.selected_rental.get('customer_name', '')}\n"
             f"Actual Return Date: {actual_date}\n\n")):
            return
        try:
            result = self.returns.process_return(self.selected_rental["registration_number"], actual_date)
            messagebox.showinfo(
                "Return Completed",
                ("Vehicle return processed successfully.\n\n"
                 f"Registration: {result['registration_number']}\n"
                 f"Late Days: {result['late_days']}\n"
                 f"Late Fee: LKR {result['late_fee']:,.2f}\n"
                 f"Total Fee: LKR {result['total_fee']:,.2f}"))
            self.selected_rental = None
            self.details_label.configure(
                text="Search and select an active rental to view its details.",
                fg="gray")
            self.preview_label.configure(text="Fee preview will appear after selecting a rental.")
            self.process_button.configure(state="disabled")
            self.load_active_rentals()
            self.load_completed_returns()
            self.search_rentals()
        except (ValueError, RuntimeError, KeyError, TypeError) as error:
            messagebox.showerror("Return Error", str(error))

    def load_active_rentals(self):
        for item in self.active_table.get_children():
            self.active_table.delete(item)
        for rental in self.returns.get_active_rentals():
            self.active_table.insert("", "end", values=(
                rental.get("rental_id", ""),
                rental.get("registration_number", ""),
                rental.get("vehicle_model", ""),
                rental.get("customer_name", ""),
                rental.get("rental_date", ""),
                rental.get("expected_return_date", ""),
                f"LKR {float(rental.get('rental_fee', 0)):,.2f}"))

    def load_completed_returns(self):
        for item in self.completed_table.get_children():
            self.completed_table.delete(item)
        for rental in self.returns.get_completed_rentals():
            self.completed_table.insert("", "end", values=(
                rental.get("rental_id", ""),
                rental.get("registration_number", ""),
                rental.get("customer_name", ""),
                rental.get("actual_return_date", ""),
                rental.get("late_days", 0),
                f"LKR {float(rental.get('late_fee', 0)):,.2f}",
                f"LKR {float(rental.get('total_fee', 0)):,.2f}"))