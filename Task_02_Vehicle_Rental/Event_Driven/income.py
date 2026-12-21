
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from tkcalendar import DateEntry
from database.json_database import JSONDatabase
from tk_helpers import HoverButton
from utils.income_pdf_generator import IncomePDFGenerator


class IncomeManagement:

    def __init__(self, parent, database=None, pdf_generator=None):
        self.parent = parent
        self.db = database or JSONDatabase()
        self.pdf_generator = pdf_generator or IncomePDFGenerator()
        self.current_report = None
        self.pdf_path = None

        self.create_interface()

    # INCOME DATABASE AND REPORT MANAGEMENT

    def get_income_report(self, from_date, to_date):

        try:
            start_date = datetime.strptime(
                from_date, "%Y-%m-%d"
            ).date()

            end_date = datetime.strptime(
                to_date, "%Y-%m-%d"
            ).date()

        except ValueError as error:
            raise ValueError(
                "Please enter valid dates in YYYY-MM-DD format."
            ) from error

        if start_date > end_date:
            raise ValueError(
                "From date cannot be later than To date."
            )

        rentals = self.db.load_rentals()

        transactions = []
        total_rental_income = 0.0
        total_late_fee = 0.0

        for rental in rentals:

            # Only completed rentals count as received income
            if rental.get("status") != "Returned":
                continue

            actual_return_date = rental.get("actual_return_date")

            if not actual_return_date:
                continue

            try:
                return_date = datetime.strptime(
                    actual_return_date, "%Y-%m-%d"
                ).date()
            except ValueError:
                continue

            # Include both selected dates
            if not start_date <= return_date <= end_date:
                continue

            rental_income = float(
                rental.get("rental_fee", 0.0)
            )

            late_fee = float(
                rental.get("late_fee", 0.0)
            )

            total_income = rental_income + late_fee

            transaction = {
                "rental_id": rental.get("rental_id", ""),
                "customer_id": rental.get("customer_id", ""),
                "customer_name": rental.get("customer_name", ""),
                "registration_number": rental.get(
                    "registration_number", ""
                ),
                "vehicle_model": rental.get("vehicle_model", ""),
                "rental_date": rental.get("rental_date", ""),
                "actual_return_date": actual_return_date,
                "rental_income": rental_income,
                "late_fee": late_fee,
                "total_income": total_income
            }

            transactions.append(transaction)

            total_rental_income += rental_income
            total_late_fee += late_fee

        transactions.sort(
            key=lambda item: item["actual_return_date"]
        )

        return {
            "from_date": from_date,
            "to_date": to_date,
            "transactions": transactions,
            "total_transactions": len(transactions),
            "total_rental_income": total_rental_income,
            "total_late_fee": total_late_fee,
            "total_income": (
                total_rental_income + total_late_fee
            )
        }

    def generate_income_report(self, from_date, to_date):

        if not from_date or not to_date:
            raise ValueError(
                "Please select both From Date and To Date."
            )

        return self.get_income_report(from_date, to_date)

    # INCOME INTERFACE

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        self.create_filter_section()
        self.create_summary_section()
        self.create_transaction_section()
        self.create_actions_section()

    def create_filter_section(self):
        filter_frame = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        filter_frame.grid(
            row=1, column=0, sticky="ew", padx=8, pady=8
        )
        filter_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        tk.Label(
            filter_frame, text="REPORT PERIOD",
            font=("Segoe UI", 10, "bold"),
            fg="#17243A", bg="#FFFFFF"
        ).grid(
            row=0, column=0, columnspan=4, sticky="w",
            padx=16, pady=(12, 8)
        )

        tk.Label(
            filter_frame, text="From Date",
            font=("Segoe UI", 9, "bold"),
            fg="#475569", bg="#FFFFFF"
        ).grid(row=1, column=0, sticky="w", padx=16)

        self.from_date = DateEntry(
            filter_frame, width=15,
            date_pattern="yyyy-mm-dd",
            background="#2864D7", foreground="white",
            borderwidth=2, font=("Segoe UI", 9)
        )
        self.from_date.grid(
            row=2, column=0, sticky="w",
            padx=16, pady=(4, 14)
        )

        tk.Label(
            filter_frame, text="To Date",
            font=("Segoe UI", 9, "bold"),
            fg="#475569", bg="#FFFFFF"
        ).grid(row=1, column=1, sticky="w", padx=16)

        self.to_date = DateEntry(
            filter_frame, width=15,
            date_pattern="yyyy-mm-dd",
            background="#2864D7", foreground="white",
            borderwidth=2, font=("Segoe UI", 9)
        )
        self.to_date.grid(
            row=2, column=1, sticky="w",
            padx=16, pady=(4, 14)
        )

        self.generate_button = HoverButton(
            filter_frame, text="Generate Report", width=16,
            font=("Segoe UI", 10, "bold"),
            bg="#2864D7", hover_color="#1D4FB0", fg="white",
            command=self.generate_report
        )
        self.generate_button.grid(
            row=2, column=2, padx=16,
            pady=(4, 14), sticky="w", ipady=5
        )

        HoverButton(
            filter_frame, text="Reset", width=10,
            bg="#64748B", hover_color="#475569", fg="white",
            font=("Segoe UI", 9),
            command=self.reset_report
        ).grid(
            row=2, column=3, padx=16,
            pady=(4, 14), sticky="w", ipady=5
        )

    def create_summary_section(self):
        summary_frame = tk.Frame(self.parent, bg="#F4F6FA")
        summary_frame.grid(
            row=2, column=0, sticky="ew", padx=8, pady=8
        )
        summary_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.summary_values = {}

        cards = [
            ("Total Income", "LKR 0.00", "#E8F1FF", "#2864D7"),
            ("Rental Income", "LKR 0.00", "#E8F7EF", "#16834A"),
            ("Late Fee Income", "LKR 0.00", "#FFF4E5", "#D97706"),
            ("Completed Rentals", "0", "#F0EBFF", "#7952B3")
        ]

        for index, (title, value, background, accent) in enumerate(cards):
            card = tk.Frame(
                summary_frame, bg=background, bd=0, height=95
            )
            card.grid(row=0, column=index, sticky="nsew", padx=5)
            card.pack_propagate(False)

            tk.Label(
                card, text=title,
                font=("Segoe UI", 9, "bold"),
                fg="#475569", bg=background
            ).pack(anchor="w", padx=14, pady=(14, 6))

            value_label = tk.Label(
                card, text=value,
                font=("Segoe UI", 14, "bold"),
                fg=accent, bg=background
            )
            value_label.pack(anchor="w", padx=14)

            self.summary_values[title] = value_label

    def create_transaction_section(self):
        section = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        section.grid(
            row=3, column=0, sticky="ew", padx=8, pady=8
        )
        section.grid_columnconfigure(0, weight=1)

        tk.Label(
            section, text="Income Transaction Details",
            font=("Segoe UI", 13, "bold"),
            fg="#17243A", bg="#FFFFFF"
        ).pack(anchor="w", padx=16, pady=(12, 8))

        table_frame = tk.Frame(section, bg="#FFFFFF")
        table_frame.pack(
            fill="x", expand=True, padx=12, pady=(0, 12)
        )

        columns = (
            "rental_id", "customer", "vehicle", "registration",
            "return_date", "rental_income", "late_fee", "total"
        )

        style = ttk.Style()
        style.configure(
            "Income.Treeview", rowheight=28,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Income.Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#E8EEF7"
        )

        self.transaction_table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", height=9,
            style="Income.Treeview"
        )

        headings = {
            "rental_id": "Rental ID",
            "customer": "Customer",
            "vehicle": "Vehicle",
            "registration": "Registration",
            "return_date": "Return Date",
            "rental_income": "Rental Income",
            "late_fee": "Late Fee",
            "total": "Total Income"
        }

        widths = {
            "rental_id": 85,
            "customer": 140,
            "vehicle": 120,
            "registration": 105,
            "return_date": 105,
            "rental_income": 115,
            "late_fee": 95,
            "total": 115
        }

        for column in columns:
            self.transaction_table.heading(
                column, text=headings[column]
            )
            self.transaction_table.column(
                column, width=widths[column],
                minwidth=75, anchor="center"
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame, orient="vertical",
            command=self.transaction_table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame, orient="horizontal",
            command=self.transaction_table.xview
        )

        self.transaction_table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.transaction_table.grid(
            row=0, column=0, sticky="nsew"
        )
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.grid_columnconfigure(0, weight=1)

    def create_actions_section(self):
        actions = tk.Frame(self.parent, bg="#F4F6FA")
        actions.grid(
            row=4, column=0, sticky="ew",
            padx=8, pady=(8, 20)
        )

        self.pdf_button = HoverButton(
            actions, text="Generate & Save PDF", width=20,
            font=("Segoe UI", 10, "bold"),
            bg="#16834A", hover_color="#116638", fg="white",
            command=self.generate_pdf, state="disabled"
        )
        self.pdf_button.pack(
            side="left", padx=(0, 10), ipady=7
        )

        self.status_label = tk.Label(
            actions,
            text="Select a date range and generate a report.",
            font=("Segoe UI", 9),
            fg="#64748B", bg="#F4F6FA"
        )
        self.status_label.pack(side="right", padx=10)

    # INCOME REPORT OPERATIONS

    def generate_report(self):
        try:
            start = self.from_date.get_date().strftime("%Y-%m-%d")
            end = self.to_date.get_date().strftime("%Y-%m-%d")

            report = self.generate_income_report(start, end)

            self.current_report = report
            self.pdf_path = None

            self.update_summary(report)
            self.update_table(report)

            self.pdf_button.configure(state="normal")
            self.status_label.configure(
                text=f"{report['total_transactions']} "
                     f"completed transactions found."
            )

        except Exception as error:
            messagebox.showerror("Income Report Error", str(error))

    def update_summary(self, report):
        self.summary_values["Total Income"].configure(
            text=f"LKR {report['total_income']:,.2f}"
        )
        self.summary_values["Rental Income"].configure(
            text=f"LKR {report['total_rental_income']:,.2f}"
        )
        self.summary_values["Late Fee Income"].configure(
            text=f"LKR {report['total_late_fee']:,.2f}"
        )
        self.summary_values["Completed Rentals"].configure(
            text=str(report["total_transactions"])
        )

    def update_table(self, report):
        for item in self.transaction_table.get_children():
            self.transaction_table.delete(item)

        for transaction in report["transactions"]:
            self.transaction_table.insert(
                "", "end",
                values=(
                    transaction["rental_id"],
                    transaction["customer_name"],
                    transaction["vehicle_model"],
                    transaction["registration_number"],
                    transaction["actual_return_date"],
                    f"LKR {transaction['rental_income']:,.2f}",
                    f"LKR {transaction['late_fee']:,.2f}",
                    f"LKR {transaction['total_income']:,.2f}"
                )
            )

    # PDF REPORT GENERATION

    def generate_pdf(self):
        if not self.current_report:
            messagebox.showwarning(
                "No Report",
                "Please generate an income report first."
            )
            return

        from_date = self.current_report["from_date"]
        to_date = self.current_report["to_date"]

        default_filename = (
            f"ABC_Income_Report_{from_date}_to_{to_date}.pdf"
        )

        filepath = filedialog.asksaveasfilename(
            title="Save Income Report",
            defaultextension=".pdf",
            initialfile=default_filename,
            filetypes=[
                ("PDF Documents", "*.pdf"),
                ("All Files", "*.*")
            ]
        )

        if not filepath:
            return

        try:
            saved_path = self.pdf_generator.generate(
                self.current_report, filepath
            )

            self.pdf_path = saved_path
            self.status_label.configure(
                text="PDF report saved successfully."
            )

            messagebox.showinfo(
                "PDF Saved Successfully",
                f"Your income report has been saved to:\n\n{saved_path}"
            )

        except Exception as error:
            messagebox.showerror(
                "PDF Generation Error", str(error)
            )

    # RESET INCOME REPORT

    def reset_report(self):
        self.current_report = None
        self.pdf_path = None

        for item in self.transaction_table.get_children():
            self.transaction_table.delete(item)

        self.summary_values["Total Income"].configure(
            text="LKR 0.00"
        )
        self.summary_values["Rental Income"].configure(
            text="LKR 0.00"
        )
        self.summary_values["Late Fee Income"].configure(
            text="LKR 0.00"
        )
        self.summary_values["Completed Rentals"].configure(
            text="0"
        )

        self.pdf_button.configure(state="disabled")
        self.status_label.configure(
            text="Select a date range and generate a report."
        )
