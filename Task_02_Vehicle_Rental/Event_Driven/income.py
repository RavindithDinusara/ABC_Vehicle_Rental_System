from datetime import datetime
from tkinter import messagebox, filedialog
from database.json_database import JSONDatabase
from tk_helpers import *

class Income:
    # Calculate rental and late-fee income reports.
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
                "registration_number": rental.get(
                    "registration_number", ""
                ),
                "vehicle_model": rental.get("vehicle_model", ""),
                "rental_date": rental.get("rental_date", ""),
                "actual_return_date": actual,
                "rental_income": rental_fee,
                "late_fee": late_fee,
                "total_income": rental_fee + late_fee
            })
            total_rental += rental_fee
            total_late += late_fee

        # Sort by actual_return_date.
        transactions.sort(key=lambda item: item["actual_return_date"])

        return {
            "from_date": from_date,
            "to_date": to_date,
            "transactions": transactions,
            "total_transactions": len(transactions),
            "total_rental_income": total_rental,
            "total_late_fee": total_late,
            "total_income": total_rental + total_late
        }


class IncomePage:
    # Provide the Tkinter page for income reports.
    def __init__(self, parent, income, pdf_generator):
        self.parent = parent
        self.income = income
        self.pdf_generator = pdf_generator
        self.current_report = None
        self.pdf_path = None
        self._build()

    def _build(self):
        widgets = build_income_page(self.parent,self.generate_report,self.reset_report,self.generate_pdf)
        self.from_date = widgets["from_date"]
        self.to_date = widgets["to_date"]
        self.summary_values = widgets["summary_values"]
        self.transaction_table = widgets["transaction_table"]
        self.pdf_button = widgets["pdf_button"]
        self.status_label = widgets["status_label"]

    def generate_report(self):
        try:
            start = self.from_date.get_date().strftime("%Y-%m-%d")
            end = self.to_date.get_date().strftime("%Y-%m-%d")
            report = self.income.generate_income_report(start, end)
            self.current_report = report
            self.pdf_path = None
            display_income_summary(self.summary_values, report)
            display_income_transactions(self.transaction_table, report)
            self.pdf_button.configure(state="normal")
            self.status_label.configure(text=(f"{report['total_transactions']} ""completed transactions found."))
        except Exception as e:
            messagebox.showerror("Income Report Error", str(e))

    def generate_pdf(self):
        if not self.current_report:
            messagebox.showwarning("No Report","Generate a report first.")
            return

        from_date = self.current_report["from_date"]
        to_date = self.current_report["to_date"]

        default_name = (f"ABC_Income_Report_{from_date}_to_{to_date}.pdf")
        filepath = filedialog.asksaveasfilename(
            title="Save Income Report",
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF Documents", "*.pdf"),("All Files", "*.*")]
        )
        if not filepath:
            return
        
        try:
            saved = self.pdf_generator.generate(self.current_report, filepath)
            self.pdf_path = saved
            self.status_label.configure(text="PDF report saved successfully.")
            messagebox.showinfo("PDF Saved",f"Report saved to:\n\n{saved}")
        except Exception as e:
            messagebox.showerror("PDF Generation Error", str(e))

    def reset_report(self):
        self.current_report = None
        self.pdf_path = None
        reset_income_display(self.summary_values,self.transaction_table)
        self.pdf_button.configure(state="disabled")
        self.status_label.configure(text="Select a date range and generate a report.")