
import customtkinter as ctk
from tkinter import messagebox


class CustomerView:

    def __init__(self, parent, customer_controller):
        self.parent = parent
        self.controller = customer_controller
        self.selected_customer_id = None

        self.create_interface()
        self.load_customers()

    def create_interface(self):

        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(2, weight=1)

        # Customer form
        form = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        form.grid(row=1, column=0, sticky="ew", pady=(0, 18))

        ctk.CTkLabel(
            form,
            text="Customer Information",
            font=("Arial", 17, "bold"),
            text_color="#17243A"
        ).pack(anchor="w", padx=22, pady=(18, 14))

        fields = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        fields.pack(fill="x", padx=20, pady=(0, 12))

        fields.grid_columnconfigure((0, 1, 2), weight=1)

        # Automatically generated ID display
        id_container = ctk.CTkFrame(
            fields,
            fg_color="transparent"
        )
        id_container.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=7
        )

        ctk.CTkLabel(
            id_container,
            text="Customer ID",
            font=("Arial", 11, "bold"),
            text_color="#475569"
        ).pack(anchor="w", pady=(0, 6))

        self.customer_id_label = ctk.CTkLabel(
            id_container,
            text="Automatically generated",
            height=40,
            fg_color="#F1F5F9",
            corner_radius=8,
            text_color="#64748B",
            anchor="w"
        )
        self.customer_id_label.pack(fill="x")

        self.customer_name = self.create_field(
            fields, "Customer Name", 1
        )

        self.phone = self.create_field(
            fields, "Phone Number", 2
        )

        # Action buttons
        actions = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        actions.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkButton(
            actions,
            text="Register Customer",
            width=150,
            height=38,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.register_customer
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Update Customer",
            width=145,
            height=38,
            fg_color="#0F766E",
            hover_color="#115E59",
            command=self.update_customer
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            actions,
            text="Delete Customer",
            width=140,
            height=38,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_customer
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Clear",
            width=90,
            height=38,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            command=self.clear_fields
        ).pack(side="left", padx=8)

        # Customer directory
        directory = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        directory.grid(
            row=2,
            column=0,
            sticky="nsew"
        )

        directory.grid_columnconfigure(0, weight=1)
        directory.grid_rowconfigure(2, weight=1)

        top = ctk.CTkFrame(
            directory,
            fg_color="transparent"
        )
        top.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(18, 12)
        )

        ctk.CTkLabel(
            top,
            text="All Customers",
            font=("Arial", 17, "bold"),
            text_color="#17243A"
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            top,
            text="0 customers",
            font=("Arial", 11),
            text_color="#64748B"
        )
        self.count_label.pack(side="right")

        # Search
        search_area = ctk.CTkFrame(
            directory,
            fg_color="transparent"
        )
        search_area.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 12)
        )

        self.search_entry = ctk.CTkEntry(
            search_area,
            height=38,
            placeholder_text="Search by customer ID, name or phone..."
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self.search_customers
        )

        ctk.CTkButton(
            search_area,
            text="Show All",
            width=105,
            height=38,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            command=self.show_all_customers
        ).pack(side="left", padx=(10, 0))

        # Table
        self.table = ctk.CTkScrollableFrame(
            directory,
            fg_color="#FFFFFF",
            corner_radius=8
        )
        self.table.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=15,
            pady=(0, 15)
        )

        self.table.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        headers = [
            "CUSTOMER ID",
            "CUSTOMER NAME",
            "PHONE NUMBER"
        ]

        for column, heading_text in enumerate(headers):
            ctk.CTkLabel(
                self.table,
                text=heading_text,
                font=("Arial", 11, "bold"),
                text_color="#475569",
                fg_color="#F1F5F9",
                corner_radius=5,
                anchor="w"
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=4,
                pady=5,
                ipady=10
            )

    def create_field(self, parent, label, column):

        container = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        container.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=7
        )

        ctk.CTkLabel(
            container,
            text=label,
            font=("Arial", 11, "bold"),
            text_color="#475569"
        ).pack(anchor="w", pady=(0, 6))

        entry = ctk.CTkEntry(
            container,
            height=40,
            placeholder_text=f"Enter {label.lower()}"
        )
        entry.pack(fill="x")

        return entry

    def validate_customer_fields(
        self,
        customer_data,
        exclude_customer_id=None
    ):

        customer_name = customer_data["customer_name"].strip()
        phone = customer_data["phone"].strip()

        if not customer_name or not phone:
            messagebox.showerror(
                "Validation Error",
                "Customer name and phone number are required."
            )
            return False

        customers = self.controller.get_all_customers()

        for customer in customers:

            existing_id = str(
                customer.get("customer_id", "")
            ).casefold()

            if (
                exclude_customer_id is not None
                and existing_id == str(
                    exclude_customer_id
                ).casefold()
            ):
                continue

            existing_name = str(
                customer.get("customer_name", "")
            ).strip().casefold()

            existing_phone = str(
                customer.get("phone", "")
            ).strip().casefold()

            if existing_name == customer_name.casefold():
                messagebox.showerror(
                    "Validation Error",
                    "A customer with this name already exists."
                )
                return False

            if existing_phone == phone.casefold():
                messagebox.showerror(
                    "Validation Error",
                    "A customer with this phone number already exists."
                )
                return False

        return True

    def register_customer(self):

        customer = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip()
        }

        # Validate fields before confirmation
        if not self.validate_customer_fields(customer):
            return

        # Confirmation after successful validation
        confirm = messagebox.askyesno(
            "Confirm Registration",
            "Are you sure you want to register this customer?"
        )

        if not confirm:
            return

        try:
            record = self.controller.register_customer(customer)

            messagebox.showinfo(
                "Registration Successful",
                f"Customer registered successfully.\n\n"
                f"Customer ID: {record['customer_id']}"
            )

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror(
                "Registration Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "System Error",
                str(error)
            )

    def select_customer(self, customer):

        self.selected_customer_id = customer["customer_id"]

        self.customer_id_label.configure(
            text=self.selected_customer_id,
            text_color="#17243A"
        )

        self.customer_name.delete(0, "end")
        self.customer_name.insert(
            0, customer.get("customer_name", "")
        )

        self.phone.delete(0, "end")
        self.phone.insert(
            0, customer.get("phone", "")
        )

        # Refresh the table to highlight the selected row.
        self.display_customers(
            self.controller.get_all_customers()
            if not self.search_entry.get().strip()
            else self.controller.search_customers(
                self.search_entry.get().strip()
            )
        )

    def update_customer(self):

        if not self.selected_customer_id:
            messagebox.showwarning(
                "Select Customer",
                "Please click a customer row in the table first."
            )
            return

        customer_data = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip()
        }

        # Validate fields before confirmation
        if not self.validate_customer_fields(
            customer_data,
            exclude_customer_id=self.selected_customer_id
        ):
            return

        # Confirmation after successful validation
        confirm = messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to update customer "
            f"{self.selected_customer_id}?"
        )

        if not confirm:
            return

        try:
            self.controller.update_customer(
                self.selected_customer_id,
                customer_data
            )

            messagebox.showinfo(
                "Update Successful",
                "Customer information updated successfully."
            )

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror(
                "Update Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "System Error",
                str(error)
            )

    def delete_customer(self):

        if not self.selected_customer_id:
            messagebox.showwarning(
                "Select Customer",
                "Please click a customer row in the table first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete customer "
            f"{self.selected_customer_id}?"
        )

        if not confirm:
            return

        try:
            self.controller.delete_customer(
                self.selected_customer_id
            )

            messagebox.showinfo(
                "Deletion Successful",
                "Customer deleted successfully."
            )

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror(
                "Deletion Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "System Error",
                str(error)
            )

    def clear_fields(self):

        self.selected_customer_id = None

        self.customer_id_label.configure(
            text="Automatically generated",
            text_color="#64748B"
        )

        self.customer_name.delete(0, "end")
        self.phone.delete(0, "end")

        # Remove the selected-row highlight.
        if hasattr(self, "table"):
            self.search_customers()

    def clear_table(self):

        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    def display_customers(self, customers):

        self.clear_table()

        self.count_label.configure(
            text=f"{len(customers)} customers"
        )

        if not customers:
            ctk.CTkLabel(
                self.table,
                text="No customer records found.",
                font=("Arial", 13),
                text_color="#94A3B8"
            ).grid(
                row=1,
                column=0,
                columnspan=3,
                pady=35
            )
            return

        for row_index, customer in enumerate(customers, start=1):

            customer_id = customer.get("customer_id", "")

            row_color = (
                "#DBEAFE"
                if customer_id == self.selected_customer_id
                else "#FFFFFF"
            )

            row_frame = ctk.CTkFrame(
                self.table,
                fg_color=row_color,
                corner_radius=6
            )
            row_frame.grid(
                row=row_index,
                column=0,
                columnspan=3,
                sticky="ew",
                padx=3,
                pady=2
            )

            row_frame.grid_columnconfigure(
                (0, 1, 2),
                weight=1
            )

            values = [
                customer_id,
                customer.get("customer_name", ""),
                customer.get("phone", "")
            ]

            def select_row(event, item=customer):
                self.select_customer(item)

            row_frame.bind("<Button-1>", select_row)
            row_frame.configure(cursor="hand2")

            for column, value in enumerate(values):

                cell = ctk.CTkLabel(
                    row_frame,
                    text=str(value),
                    font=("Arial", 12),
                    text_color="#334155",
                    fg_color=row_color,
                    anchor="w",
                    height=42,
                    cursor="hand2"
                )
                cell.grid(
                    row=0,
                    column=column,
                    sticky="ew",
                    padx=10,
                    pady=2
                )

                cell.bind("<Button-1>", select_row)

    def load_customers(self):
        customers = self.controller.get_all_customers()
        self.display_customers(customers)

    def search_customers(self, event=None):

        keyword = self.search_entry.get().strip()

        customers = self.controller.search_customers(keyword)
        self.display_customers(customers)

    def show_all_customers(self):

        self.search_entry.delete(0, "end")
        self.load_customers()
