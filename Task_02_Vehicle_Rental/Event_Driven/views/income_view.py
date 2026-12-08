
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import customtkinter as ctk
from tkcalendar import DateEntry


class IncomeView:

    def __init__(
        self,
        parent,
        income_controller,
        pdf_generator
    ):
        self.parent = parent
        self.income_controller = income_controller
        self.pdf_generator = pdf_generator

        self.current_report = None
        self.pdf_path = None

        self.create_interface()

    def create_interface(self):

        self.parent.grid_columnconfigure(0, weight=1)

        # Page heading
        heading = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        heading.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=(10, 15)
        )

        ctk.CTkLabel(
            heading,
            text="Income & Financial Reports",
            font=("Arial", 25, "bold"),
            text_color="#17243A"
        ).pack(anchor="w")

        ctk.CTkLabel(
            heading,
            text="Analyse completed rental income and generate financial reports.",
            font=("Arial", 13),
            text_color="#64748B"
        ).pack(anchor="w", pady=(5, 0))

        self.create_filter_section()
        self.create_summary_section()
        self.create_transaction_section()
        self.create_actions_section()

    def create_filter_section(self):

        filter_frame = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=12
        )
        filter_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=8
        )

        filter_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        ctk.CTkLabel(
            filter_frame,
            text="REPORT PERIOD",
            font=("Arial", 13, "bold"),
            text_color="#17243A"
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=18,
            pady=(15, 10)
        )

        # From date
        ctk.CTkLabel(
            filter_frame,
            text="From Date",
            font=("Arial", 12, "bold"),
            text_color="#475569"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=18
        )

        self.from_date = DateEntry(
            filter_frame,
            width=17,
            date_pattern="yyyy-mm-dd",
            background="#2864D7",
            foreground="white",
            borderwidth=2,
            font=("Arial", 11)
        )
        self.from_date.grid(
            row=2,
            column=0,
            sticky="w",
            padx=18,
            pady=(5, 18)
        )

        # To date
        ctk.CTkLabel(
            filter_frame,
            text="To Date",
            font=("Arial", 12, "bold"),
            text_color="#475569"
        ).grid(
            row=1,
            column=1,
            sticky="w",
            padx=18
        )

        self.to_date = DateEntry(
            filter_frame,
            width=17,
            date_pattern="yyyy-mm-dd",
            background="#2864D7",
            foreground="white",
            borderwidth=2,
            font=("Arial", 11)
        )
        self.to_date.grid(
            row=2,
            column=1,
            sticky="w",
            padx=18,
            pady=(5, 18)
        )

        # Generate report button
        self.generate_button = ctk.CTkButton(
            filter_frame,
            text="Generate Report",
            height=38,
            width=165,
            corner_radius=8,
            fg_color="#2864D7",
            hover_color="#1D4FB0",
            font=("Arial", 12, "bold"),
            command=self.generate_report
        )
        self.generate_button.grid(
            row=2,
            column=2,
            padx=18,
            pady=(5, 18),
            sticky="w"
        )

        # Reset button
        ctk.CTkButton(
            filter_frame,
            text="Reset",
            height=38,
            width=100,
            corner_radius=8,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.reset_report
        ).grid(
            row=2,
            column=3,
            padx=18,
            pady=(5, 18),
            sticky="w"
        )

    def create_summary_section(self):

        summary_frame = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        summary_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=10,
            pady=8
        )

        summary_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        self.summary_values = {}

        cards = [
            ("Total Income", "LKR 0.00", "#E8F1FF", "#2864D7"),
            ("Rental Income", "LKR 0.00", "#E8F7EF", "#16834A"),
            ("Late Fee Income", "LKR 0.00", "#FFF4E5", "#D97706"),
            ("Completed Rentals", "0", "#F0EBFF", "#7952B3")
        ]

        for index, (title, value, background, accent) in enumerate(cards):

            card = ctk.CTkFrame(
                summary_frame,
                fg_color=background,
                corner_radius=12,
                height=115
            )
            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=6
            )
            card.grid_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 12, "bold"),
                text_color="#475569"
            ).pack(
                anchor="w",
                padx=15,
                pady=(17, 8)
            )

            value_label = ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 19, "bold"),
                text_color=accent
            )
            value_label.pack(
                anchor="w",
                padx=15
            )

            self.summary_values[title] = value_label

    def create_transaction_section(self):

        section = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=12
        )
        section.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=10,
            pady=8
        )

        section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            section,
            text="Income Transaction Details",
            font=("Arial", 16, "bold"),
            text_color="#17243A"
        ).pack(
            anchor="w",
            padx=18,
            pady=(15, 10)
        )

        table_frame = ctk.CTkFrame(
            section,
            fg_color="#FFFFFF"
        )
        table_frame.pack(
            fill="x",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        columns = (
            "rental_id",
            "customer",
            "vehicle",
            "registration",
            "return_date",
            "rental_income",
            "late_fee",
            "total"
        )

        style = ttk.Style()

        style.configure(
            "Income.Treeview",
            rowheight=32,
            font=("Arial", 10)
        )

        style.configure(
            "Income.Treeview.Heading",
            font=("Arial", 10, "bold"),
            background="#E8EEF7"
        )

        self.transaction_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=9,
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
            "rental_id": 90,
            "customer": 150,
            "vehicle": 130,
            "registration": 110,
            "return_date": 110,
            "rental_income": 120,
            "late_fee": 100,
            "total": 120
        }

        for column in columns:

            self.transaction_table.heading(
                column,
                text=headings[column]
            )

            self.transaction_table.column(
                column,
                width=widths[column],
                minwidth=80,
                anchor="center"
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.transaction_table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.transaction_table.xview
        )

        self.transaction_table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.transaction_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.grid_columnconfigure(0, weight=1)

    def create_actions_section(self):

        actions = ctk.CTkFrame(
            self.parent,
            fg_color="transparent"
        )
        actions.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=10,
            pady=(10, 25)
        )

        self.pdf_button = ctk.CTkButton(
            actions,
            text="Generate & Save PDF",
            width=210,
            height=44,
            corner_radius=8,
            fg_color="#16834A",
            hover_color="#116638",
            font=("Arial", 13, "bold"),
            command=self.generate_pdf,
            state="disabled"
        )
        self.pdf_button.pack(
            side="left",
            padx=(0, 12)
        )

        self.status_label = ctk.CTkLabel(
            actions,
            text="Select a date range and generate a report.",
            font=("Arial", 11),
            text_color="#64748B"
        )
        self.status_label.pack(
            side="right",
            padx=10
        )

    def generate_report(self):

        try:
            start = self.from_date.get_date().strftime("%Y-%m-%d")
            end = self.to_date.get_date().strftime("%Y-%m-%d")

            report = self.income_controller.generate_income_report(
                start,
                end
            )

            self.current_report = report
            self.pdf_path = None

            self.update_summary(report)
            self.update_table(report)

            self.pdf_button.configure(state="normal")

            self.status_label.configure(
                text=f"{report['total_transactions']} completed transactions found."
            )

        except Exception as error:
            messagebox.showerror(
                "Income Report Error",
                str(error)
            )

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
                "",
                "end",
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

        # User cancelled the dialog
        if not filepath:
            return

        try:
            saved_path = self.pdf_generator.generate(
                self.current_report,
                filepath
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
                "PDF Generation Error",
                str(error)
            )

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

        self.pdf_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Select a date range and generate a report."
        )
