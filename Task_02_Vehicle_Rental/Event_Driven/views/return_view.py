
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import date, datetime


class ReturnView:

    def __init__(
        self,
        parent,
        return_controller,
        vehicle_controller,
        settings_controller
    ):
        self.parent = parent
        self.return_controller = return_controller
        self.vehicle_controller = vehicle_controller
        self.settings_controller = settings_controller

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
        panel = ctk.CTkFrame(self.parent, corner_radius=12)
        panel.grid(
            row=0, column=0, sticky="nsew",
            padx=(25, 8), pady=8
        )
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="Find an Active Rental",
            font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(15, 8))

        self.search_entry = ctk.CTkEntry(
            panel,
            placeholder_text="Search by registration number or vehicle model...",
            height=38
        )
        self.search_entry.grid(
            row=1, column=0, sticky="ew",
            padx=18, pady=(0, 12)
        )
        self.search_entry.bind("<KeyRelease>", self.search_rentals)

        self.search_results_frame = ctk.CTkScrollableFrame(
            panel,
            height=105,
            label_text="Matching active rentals"
        )
        self.search_results_frame.grid(
            row=2, column=0, sticky="ew",
            padx=18, pady=(0, 15)
        )
        self.search_results_frame.grid_columnconfigure(0, weight=1)

    def create_return_section(self):
        self.return_panel = ctk.CTkFrame(
            self.parent,
            corner_radius=12
        )
        self.return_panel.grid(
            row=0, column=1, sticky="nsew",
            padx=(8, 25), pady=8
        )
        self.return_panel.grid_columnconfigure(0, weight=1)

        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self.return_panel,
            text="Return Details",
            font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(15, 10))

        self.details_label = ctk.CTkLabel(
            self.return_panel,
            text="Search and select an active rental to view its details.",
            justify="left",
            anchor="w",
            text_color="gray"
        )
        self.details_label.grid(
            row=1, column=0, sticky="ew",
            padx=18, pady=8
        )

        date_frame = ctk.CTkFrame(
            self.return_panel,
            fg_color="transparent"
        )
        date_frame.grid(
            row=2, column=0, sticky="ew",
            padx=18, pady=10
        )
        date_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            date_frame,
            text="Actual Return Date",
            font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=(0, 15))

        self.actual_return_entry = ctk.CTkEntry(
            date_frame,
            placeholder_text="YYYY-MM-DD",
            height=36,
            width=180
        )
        self.actual_return_entry.grid(row=0, column=1, sticky="w")
        self.actual_return_entry.insert(0, date.today().isoformat())
        self.actual_return_entry.bind(
            "<KeyRelease>",
            lambda event: self.update_fee_preview()
        )

        self.preview_label = ctk.CTkLabel(
            self.return_panel,
            text="Fee preview will appear after selecting a rental.",
            justify="left",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.preview_label.grid(
            row=3, column=0, sticky="ew",
            padx=18, pady=8
        )

        self.process_button = ctk.CTkButton(
            self.return_panel,
            text="Process Vehicle Return",
            height=40,
            command=self.process_return,
            state="disabled"
        )
        self.process_button.grid(
            row=4, column=0, sticky="w",
            padx=18, pady=(10, 18)
        )

    def create_records_section(self):
        records = ctk.CTkFrame(self.parent, corner_radius=12)
        records.grid(
            row=1, column=0, columnspan=2, sticky="nsew",
            padx=25, pady=8
        )
        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(0, weight=1)

        self.records_tab = ctk.CTkTabview(records)
        self.records_tab.grid(
            row=0, column=0, sticky="nsew",
            padx=12, pady=12
        )

        active_tab = self.records_tab.add("Active Rentals")
        completed_tab = self.records_tab.add("Completed Returns")

        self.active_table = self.create_table(
            active_tab,
            (
                "rental_id", "registration", "vehicle",
                "customer", "rental_date", "expected_date",
                "rental_fee"
            ),
            (
                "Rental ID", "Registration", "Vehicle",
                "Customer", "Rental Date", "Expected Return",
                "Rental Fee"
            )
        )

        self.completed_table = self.create_table(
            completed_tab,
            (
                "rental_id", "registration", "customer",
                "actual_date", "late_days", "late_fee", "total_fee"
            ),
            (
                "Rental ID", "Registration", "Customer",
                "Actual Return", "Late Days", "Late Fee", "Total Fee"
            )
        )

    def create_table(self, parent, columns, headings):
        container = ctk.CTkFrame(parent)
        container.pack(fill="both", expand=True, padx=5, pady=5)

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold")
        )

        table = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            height=7
        )

        for column, heading in zip(columns, headings):
            table.heading(column, text=heading)
            table.column(column, width=125, minwidth=90, anchor="center")

        vertical = ttk.Scrollbar(
            container,
            orient="vertical",
            command=table.yview
        )
        horizontal = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        return table

    def search_rentals(self, event=None):
        keyword = self.search_entry.get().strip().casefold()

        for widget in self.search_results_frame.winfo_children():
            widget.destroy()

        self.search_results = self.return_controller.get_active_rentals()

        if not keyword:
            return

        matches = [
            rental for rental in self.search_results
            if keyword in rental.get("registration_number", "").casefold()
            or keyword in rental.get("vehicle_model", "").casefold()
            or keyword in rental.get("customer_name", "").casefold()
            or keyword in rental.get("customer_id", "").casefold()
        ]

        if not matches:
            ctk.CTkLabel(
                self.search_results_frame,
                text="No matching active rentals found.",
                text_color="gray"
            ).grid(row=0, column=0, sticky="w", padx=8, pady=8)
            return

        for index, rental in enumerate(matches):
            text = (
                f"{rental.get('registration_number', '')}  |  "
                f"{rental.get('vehicle_model', '')}  |  "
                f"{rental.get('customer_name', '')}  |  "
                f"Expected: {rental.get('expected_return_date', '')}"
            )

            button = ctk.CTkButton(
                self.search_results_frame,
                text=text,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray85", "gray25"),
                command=lambda selected=rental: self.select_rental(selected)
            )
            button.grid(
                row=index, column=0,
                sticky="ew", padx=5, pady=3
            )

    def select_rental(self, rental):
        self.selected_rental = rental

        self.details_label.configure(
            text=(
                f"Vehicle: {rental.get('vehicle_model', '')}\n"
                f"Registration: {rental.get('registration_number', '')}\n"
                f"Customer: {rental.get('customer_name', '')} "
                f"({rental.get('customer_id', '')})\n"
                f"Rental Date: {rental.get('rental_date', '')}\n"
                f"Expected Return: {rental.get('expected_return_date', '')}\n"
                f"Daily Rate: LKR {float(rental.get('daily_rate', 0)):,.2f}\n"
                f"Original Rental Fee: LKR {float(rental.get('rental_fee', 0)):,.2f}"
            ),
            text_color=("gray10", "gray90")
        )

        self.process_button.configure(state="normal")
        self.update_fee_preview()

    def update_fee_preview(self):
        if not self.selected_rental:
            return

        try:
            actual = datetime.strptime(
                self.actual_return_entry.get().strip(),
                "%Y-%m-%d"
            ).date()

            expected = datetime.strptime(
                self.selected_rental["expected_return_date"],
                "%Y-%m-%d"
            ).date()

            rental_date = datetime.strptime(
                self.selected_rental["rental_date"],
                "%Y-%m-%d"
            ).date()

            if actual < rental_date:
                self.preview_label.configure(
                    text="Invalid return date: date cannot be before rental date."
                )
                return

            late_days = max(0, (actual - expected).days)
            late_rate = self.settings_controller.get_late_fee()
            late_fee = late_days * late_rate
            rental_fee = float(self.selected_rental.get("rental_fee", 0))
            total = rental_fee + late_fee

            self.preview_label.configure(
                text=(
                    f"Late Days: {late_days}     |     "
                    f"Late Fee: LKR {late_fee:,.2f}     |     "
                    f"Total Fee: LKR {total:,.2f}"
                )
            )

        except (ValueError, KeyError, TypeError):
            self.preview_label.configure(
                text="Enter a valid return date using YYYY-MM-DD."
            )

    def process_return(self):
        if not self.selected_rental:
            messagebox.showwarning(
                "No Rental Selected",
                "Please select an active rental first."
            )
            return

        actual_date = self.actual_return_entry.get().strip()

        confirm = messagebox.askyesno(
            "Confirm Vehicle return",
            (
                "Are you sure want to return ?\n\n"
                f"Vehicle:{self.selected_rental.get('vehicle_model', '')}\n"
                f"Registration:{self.selected_rental.get('registration_number', '')}\n"
                f"Customer: {self.selected_rental.get('customer_name', '')}\n"
                f"Actual Return Date: {actual_date}\n\n"
            )
        )
        if not confirm:
            return
        
        try:
            result = self.return_controller.process_return(
                self.selected_rental["registration_number"],
                actual_date
            )

            messagebox.showinfo(
                "Return Completed",
                (
                    "Vehicle return processed successfully.\n\n"
                    f"Registration: {result['registration_number']}\n"
                    f"Late Days: {result['late_days']}\n"
                    f"Late Fee: LKR {result['late_fee']:,.2f}\n"
                    f"Total Fee: LKR {result['total_fee']:,.2f}"
                )
            )

            self.selected_rental = None
            self.details_label.configure(
                text="Search and select an active rental to view its details.",
                text_color="gray"
            )
            self.preview_label.configure(
                text="Fee preview will appear after selecting a rental."
            )
            self.process_button.configure(state="disabled")

            self.load_active_rentals()
            self.load_completed_returns()
            self.search_rentals()

        except (ValueError, RuntimeError, KeyError, TypeError) as error:
            messagebox.showerror("Return Error", str(error))

    def load_active_rentals(self):
        for item in self.active_table.get_children():
            self.active_table.delete(item)

        for rental in self.return_controller.get_active_rentals():
            self.active_table.insert(
                "",
                "end",
                values=(
                    rental.get("rental_id", ""),
                    rental.get("registration_number", ""),
                    rental.get("vehicle_model", ""),
                    rental.get("customer_name", ""),
                    rental.get("rental_date", ""),
                    rental.get("expected_return_date", ""),
                    f"LKR {float(rental.get('rental_fee', 0)):,.2f}"
                )
            )

    def load_completed_returns(self):
        for item in self.completed_table.get_children():
            self.completed_table.delete(item)

        for rental in self.return_controller.get_completed_rentals():
            self.completed_table.insert(
                "",
                "end",
                values=(
                    rental.get("rental_id", ""),
                    rental.get("registration_number", ""),
                    rental.get("customer_name", ""),
                    rental.get("actual_return_date", ""),
                    rental.get("late_days", 0),
                    f"LKR {float(rental.get('late_fee', 0)):,.2f}",
                    f"LKR {float(rental.get('total_fee', 0)):,.2f}"
                )
            )
