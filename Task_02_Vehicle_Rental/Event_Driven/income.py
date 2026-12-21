from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from database.json_database import JSONDatabase
from tk_helpers import (
    HoverButton, blue_button, gray_button, green_button,
    clear_children,
    BG_MAIN, BG_WHITE, BG_HEADER_ROW,
    FG_DARK, FG_MEDIUM, FG_LIGHT, FG_WHITE,
    CARD_BLUE, CARD_GREEN, CARD_ORANGE, CARD_PURPLE,
    BTN_BLUE, BTN_BLUE_HOVER, BTN_GREEN,
    FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_LARGE_VALUE, FONT_SMALL,
)


class Income:
    """Income report calculations."""

    def __init__(self, database=None):
        self.db = database or JSONDatabase()

    def generate_income_report(self, from_date, to_date):
        if not from_date or not to_date:
            raise ValueError("Please select both From Date and To Date.")
        try:
            start = datetime.strptime(from_date, "%Y-%m-%d").date()
            end = datetime.strptime(to_date, "%Y-%m-%d").date()
        except ValueError as e:
            raise ValueError("Please enter valid dates.") from e
        if start > end:
            raise ValueError("From date cannot be later than To date.")

        rentals = self.db.load_rentals()
        transactions = []
        total_rental = 0.0
        total_late = 0.0

        for rental in rentals:
            if rental.get("status") != "Returned":
                continue
            actual = rental.get("actual_return_date")
            if not actual:
                continue
            try:
                returned = datetime.strptime(actual, "%Y-%m-%d").date()
            except ValueError:
                continue
            if not start <= returned <= end:
                continue
            rental_fee = float(rental.get("rental_fee", 0.0))
            late_fee = float(rental.get("late_fee", 0.0))
            transactions.append({
                "rental_id": rental.get("rental_id", ""),
                "customer_id": rental.get("customer_id", ""),
                "customer_name": rental.get("customer_name", ""),
                "registration_number": rental.get("registration_number", ""),
                "vehicle_model": rental.get("vehicle_model", ""),
                "rental_date": rental.get("rental_date", ""),
                "actual_return_date": actual,
                "rental_income": rental_fee,
                "late_fee": late_fee,
                "total_income": rental_fee + late_fee,
            })
            total_rental += rental_fee
            total_late += late_fee

        # Sort by actual_return_date
        transactions.sort(key=lambda item: item["actual_return_date"])

        return {
            "from_date": from_date,
            "to_date": to_date,
            "transactions": transactions,
            "total_transactions": len(transactions),
            "total_rental_income": total_rental,
            "total_late_fee": total_late,
            "total_income": total_rental + total_late,
        }


class IncomePage:
    """Tkinter page for income reports."""

    def __init__(self, parent, income, pdf_generator):
        self.parent = parent
        self.income = income
        self.pdf_generator = pdf_generator
        self.current_report = None
        self.pdf_path = None
        self._build()

    def _build(self):
        self._build_filter()
        self._build_summary()
        self._build_transactions()
        self._build_actions()

    def _build_filter(self):
        frame = tk.Frame(self.parent, bg=BG_WHITE)
        frame.pack(fill="x", padx=8, pady=8)

        tk.Label(frame, text="REPORT PERIOD", font=FONT_BOLD,
                 fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", padx=16, pady=(12, 8))

        row = tk.Frame(frame, bg=BG_WHITE)
        row.pack(fill="x", padx=16, pady=(0, 14))

        tk.Label(row, text="From Date", font=FONT_BOLD,
                 fg=FG_MEDIUM, bg=BG_WHITE).pack(anchor="w")
        self.from_date = DateEntry(row, width=15, date_pattern="yyyy-mm-dd",
                                    background=BTN_BLUE, foreground=FG_WHITE,
                                    borderwidth=2, font=FONT_BODY)
        self.from_date.pack(side="left", padx=(0, 16))

        tk.Label(row, text="To Date", font=FONT_BOLD,
                 fg=FG_MEDIUM, bg=BG_WHITE).pack(anchor="w")
        self.to_date = DateEntry(row, width=15, date_pattern="yyyy-mm-dd",
                                  background=BTN_BLUE, foreground=FG_WHITE,
                                  borderwidth=2, font=FONT_BODY)
        self.to_date.pack(side="left", padx=(0, 16))

        HoverButton(row, text="Generate Report", width=16,
                    font=FONT_BOLD, bg=BTN_BLUE, hover_color=BTN_BLUE_HOVER,
                    fg=FG_WHITE, command=self.generate_report
                    ).pack(side="left", padx=(0, 10), ipady=5)

        gray_button(row, "Reset", self.reset_report, 10).pack(side="left", ipady=5)

    def _build_summary(self):
        frame = tk.Frame(self.parent, bg=BG_MAIN)
        frame.pack(fill="x", padx=8, pady=8)

        cards = [
            ("Total Income", "LKR 0.00", CARD_BLUE, "#2864D7"),
            ("Rental Income", "LKR 0.00", CARD_GREEN, "#16834A"),
            ("Late Fee Income", "LKR 0.00", CARD_ORANGE, "#D97706"),
            ("Completed Rentals", "0", CARD_PURPLE, "#7952B3"),
        ]
        self.summary_values = {}
        for title, value, bg, accent in cards:
            card = tk.Frame(frame, bg=bg, height=95)
            card.pack(side="left", fill="x", expand=True, padx=5)
            card.pack_propagate(False)
            tk.Label(card, text=title, font=FONT_BOLD, fg=FG_MEDIUM,
                     bg=bg).pack(anchor="w", padx=14, pady=(14, 6))
            lbl = tk.Label(card, text=value, font=FONT_LARGE_VALUE,
                            fg=accent, bg=bg)
            lbl.pack(anchor="w", padx=14)
            self.summary_values[title] = lbl

    def _build_transactions(self):
        section = tk.Frame(self.parent, bg=BG_WHITE)
        section.pack(fill="both", expand=True, padx=8, pady=8)
        tk.Label(section, text="Income Transaction Details",
                 font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE).pack(
            anchor="w", padx=16, pady=(12, 8))

        table_frame = tk.Frame(section, bg=BG_WHITE)
        table_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        columns = ("rental_id", "customer", "vehicle", "registration",
                   "return_date", "rental_income", "late_fee", "total")
        self.transaction_table = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            height=9, style="Income.Treeview")

        headings = {
            "rental_id": "Rental ID", "customer": "Customer",
            "vehicle": "Vehicle", "registration": "Registration",
            "return_date": "Return Date", "rental_income": "Rental Income",
            "late_fee": "Late Fee", "total": "Total Income",
        }
        widths = {
            "rental_id": 85, "customer": 140, "vehicle": 120,
            "registration": 105, "return_date": 105,
            "rental_income": 115, "late_fee": 95, "total": 115,
        }
        for col in columns:
            self.transaction_table.heading(col, text=headings[col])
            self.transaction_table.column(col, width=widths[col],
                                           minwidth=75, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical",
                            command=self.transaction_table.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal",
                            command=self.transaction_table.xview)
        self.transaction_table.configure(yscrollcommand=vsb.set,
                                          xscrollcommand=hsb.set)
        self.transaction_table.pack(side="top", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")

    def _build_actions(self):
        actions = tk.Frame(self.parent, bg=BG_MAIN)
        actions.pack(fill="x", padx=8, pady=(8, 20))

        self.pdf_button = green_button(
            actions, "Generate & Save PDF", self.generate_pdf, 20)
        self.pdf_button.configure(state="disabled")
        self.pdf_button.pack(side="left", padx=(0, 10), ipady=7)

        self.status_label = tk.Label(
            actions, text="Select a date range and generate a report.",
            font=FONT_BODY, fg=FG_LIGHT, bg=BG_MAIN)
        self.status_label.pack(side="right", padx=10)

    def generate_report(self):
        try:
            start = self.from_date.get_date().strftime("%Y-%m-%d")
            end = self.to_date.get_date().strftime("%Y-%m-%d")
            report = self.income.generate_income_report(start, end)
            self.current_report = report
            self.pdf_path = None
            self._update_summary(report)
            self._update_table(report)
            self.pdf_button.configure(state="normal")
            self.status_label.configure(
                text=f"{report['total_transactions']} completed transactions found.")
        except Exception as e:
            messagebox.showerror("Income Report Error", str(e))

    def _update_summary(self, report):
        self.summary_values["Total Income"].configure(
            text=f"LKR {report['total_income']:,.2f}")
        self.summary_values["Rental Income"].configure(
            text=f"LKR {report['total_rental_income']:,.2f}")
        self.summary_values["Late Fee Income"].configure(
            text=f"LKR {report['total_late_fee']:,.2f}")
        self.summary_values["Completed Rentals"].configure(
            text=str(report["total_transactions"]))

    def _update_table(self, report):
        for item in self.transaction_table.get_children():
            self.transaction_table.delete(item)
        for t in report["transactions"]:
            self.transaction_table.insert("", "end", values=(
                t["rental_id"], t["customer_name"], t["vehicle_model"],
                t["registration_number"], t["actual_return_date"],
                f"LKR {t['rental_income']:,.2f}",
                f"LKR {t['late_fee']:,.2f}",
                f"LKR {t['total_income']:,.2f}"))

    def generate_pdf(self):
        if not self.current_report:
            messagebox.showwarning("No Report", "Generate a report first.")
            return
        from_date = self.current_report["from_date"]
        to_date = self.current_report["to_date"]
        default_name = f"ABC_Income_Report_{from_date}_to_{to_date}.pdf"
        filepath = filedialog.asksaveasfilename(
            title="Save Income Report", defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF Documents", "*.pdf"), ("All Files", "*.*")])
        if not filepath:
            return
        try:
            saved = self.pdf_generator.generate(self.current_report, filepath)
            self.pdf_path = saved
            self.status_label.configure(text="PDF report saved successfully.")
            messagebox.showinfo("PDF Saved",
                                f"Report saved to:\n\n{saved}")
        except Exception as e:
            messagebox.showerror("PDF Generation Error", str(e))

    def reset_report(self):
        self.current_report = None
        self.pdf_path = None
        for item in self.transaction_table.get_children():
            self.transaction_table.delete(item)
        self.summary_values["Total Income"].configure(text="LKR 0.00")
        self.summary_values["Rental Income"].configure(text="LKR 0.00")
        self.summary_values["Late Fee Income"].configure(text="LKR 0.00")
        self.summary_values["Completed Rentals"].configure(text="0")
        self.pdf_button.configure(state="disabled")
        self.status_label.configure(
            text="Select a date range and generate a report.")