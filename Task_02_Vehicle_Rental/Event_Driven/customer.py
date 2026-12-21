
import re
import tkinter as tk
from tkinter import messagebox

from database.json_database import JSONDatabase
from tk_helpers import HoverButton, PlaceholderEntry, ScrollableFrame


class CustomerManagement:

    # Initialize customer data, database and interface.
    def __init__(self, parent, rental_controller=None, database=None):
        self.parent = parent
        self.rental_controller = rental_controller
        self.db = database or JSONDatabase()
        self.customers = self.db.load_customers()
        self.selected_customer_id = None

        self.create_interface()
        self.load_customers()

    # Generate the next unique customer ID.
    def generate_customer_id(self):
        highest_id = 0

        # Find the highest existing numeric customer ID.
        for customer in self.customers:
            customer_id = str(customer.get("customer_id", ""))

            match = re.fullmatch(
                r"C(\d+)",
                customer_id,
                re.IGNORECASE
            )

            if match:
                highest_id = max(highest_id, int(match.group(1)))

        # Generate the next ID using six-digit zero padding.
        return f"C{highest_id + 1:06d}"

    # Validate customer details and prevent duplicate records.
    def validate_customer_details(
        self,
        customer_name,
        phone,
        exclude_customer_id=None
    ):
        customer_name = customer_name.strip().casefold()
        phone = phone.strip().casefold()

        if not customer_name or not phone:
            raise ValueError(
                "Customer name and phone number are required."
            )

        for customer in self.customers:

            existing_id = str(
                customer.get("customer_id", "")
            ).casefold()

            # Skip the current customer during update validation.
            if (
                exclude_customer_id is not None
                and existing_id == str(
                    exclude_customer_id
                ).strip().casefold()
            ):
                continue

            existing_name = str(
                customer.get("customer_name", "")
            ).strip().casefold()

            existing_phone = str(
                customer.get("phone", "")
            ).strip().casefold()

            # Prevent duplicate customer names.
            if existing_name == customer_name:
                raise ValueError(
                    "A customer with this name already exists."
                )

            # Prevent duplicate phone numbers.
            if existing_phone == phone:
                raise ValueError(
                    "A customer with this phone number already exists."
                )

    # Register a new customer.
    def register_customer(self, customer):

        customer_name = str(
            customer.get("customer_name", "")
        ).strip()

        phone = str(
            customer.get("phone", "")
        ).strip()

        # Validate customer details before registration.
        self.validate_customer_details(
            customer_name,
            phone
        )

        # Create a customer record with an automatically generated ID.
        record = {
            "customer_id": self.generate_customer_id(),
            "customer_name": customer_name,
            "phone": phone
        }

        # Add the customer and save the updated records.
        self.customers.append(record)
        self.db.save_customers(self.customers)

        return record

    # Retrieve all registered customers.
    def get_all_customers(self):
        return self.customers

    # Find a customer using their unique ID.
    def find_by_id(self, customer_id):

        target = str(customer_id).strip().casefold()

        return next(
            (
                customer
                for customer in self.customers
                if str(
                    customer.get("customer_id", "")
                ).casefold() == target
            ),
            None
        )

    # Retrieve a customer using their unique ID.
    def get_customer(self, customer_id):
        customer = self.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        return customer

    # Update an existing customer's information.
    def update_customer(self, customer_id, customer_data):

        customer = self.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        customer_name = str(
            customer_data.get("customer_name", "")
        ).strip()

        phone = str(
            customer_data.get("phone", "")
        ).strip()

        # Validate updated details while excluding the current customer.
        self.validate_customer_details(
            customer_name,
            phone,
            exclude_customer_id=customer_id
        )

        # Update the customer's information.
        customer["customer_name"] = customer_name
        customer["phone"] = phone

        self.db.save_customers(self.customers)

        return customer

    # Delete a customer if no rental records are associated with them.
    def delete_customer(self, customer_id):

        customer = self.find_by_id(customer_id)

        if not customer:
            raise ValueError("Customer not found.")

        # Check rental records before allowing customer deletion.
        if self.rental_controller:
            rentals = self.rental_controller.get_all_rentals()

            for rental in rentals:

                # Compare customer IDs without considering letter case.
                if (
                    str(rental.get("customer_id", "")).casefold()
                    == str(customer_id).casefold()
                ):
                    raise ValueError(
                        "This customer cannot be deleted because "
                        "rental records are associated with them."
                    )

        # Remove the customer and save the updated records.
        self.customers.remove(customer)
        self.db.save_customers(self.customers)

        return customer

    # Search customers by ID, name or phone number.
    def search_customers(self, keyword):

        keyword = str(keyword).strip().casefold()

        # Return all customers when the search field is empty.
        if not keyword:
            return self.get_all_customers()

        # Match the keyword against customer information.
        return [
            customer
            for customer in self.customers
            if keyword in str(
                customer.get("customer_id", "")
            ).casefold()
            or keyword in str(
                customer.get("customer_name", "")
            ).casefold()
            or keyword in str(
                customer.get("phone", "")
            ).casefold()
        ]

    # Create the customer registration form and directory interface.
    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(2, weight=1)

        form = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 16))

        tk.Label(form, text="Customer Information",
                 font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(
            anchor="w", padx=20, pady=(16, 12))

        fields = tk.Frame(form, bg="#FFFFFF")
        fields.pack(fill="x", padx=18, pady=(0, 10))
        fields.grid_columnconfigure((0, 1, 2), weight=1)

        # Display the automatically generated customer ID.
        id_container = tk.Frame(fields, bg="#FFFFFF")
        id_container.grid(row=0, column=0, sticky="ew", padx=6)

        tk.Label(id_container, text="Customer ID",
                 font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 5))

        self.customer_id_label = tk.Label(
            id_container, text="Automatically generated",
            bg="#F1F5F9", fg="#64748B", anchor="w", font=("Segoe UI", 9)
        )
        self.customer_id_label.pack(fill="x", ipady=7)

        # Create customer name and phone number input fields.
        self.customer_name = self.create_field(fields, "Customer Name", 1)
        self.phone = self.create_field(fields, "Phone Number", 2)

        # Create customer management action buttons.
        actions = tk.Frame(form, bg="#FFFFFF")
        actions.pack(fill="x", padx=18, pady=(0, 16))

        HoverButton(actions, text="Register Customer", width=16,
                    bg="#2563EB", hover_color="#1D4ED8", fg="white",
                    font=("Segoe UI", 9),
                    command=self.register_customer_ui).pack(side="left", ipady=5)

        HoverButton(actions, text="Update Customer", width=15,
                    bg="#0F766E", hover_color="#115E59", fg="white",
                    font=("Segoe UI", 9),
                    command=self.update_customer_ui).pack(side="left", padx=8, ipady=5)

        HoverButton(actions, text="Delete Customer", width=14,
                    bg="#DC2626", hover_color="#B91C1C", fg="white",
                    font=("Segoe UI", 9),
                    command=self.delete_customer_ui).pack(side="left", ipady=5)

        HoverButton(actions, text="Clear", width=9,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.clear_fields).pack(side="left", padx=8, ipady=5)

        # Create the customer directory section.
        directory = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        directory.grid(row=2, column=0, sticky="nsew")
        directory.grid_columnconfigure(0, weight=1)
        directory.grid_rowconfigure(2, weight=1)

        top = tk.Frame(directory, bg="#FFFFFF")
        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))

        tk.Label(top, text="All Customers", font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(side="left")

        # Display the total number of customer records.
        self.count_label = tk.Label(top, text="0 customers",
                                    font=("Segoe UI", 9),
                                    fg="#64748B", bg="#FFFFFF")
        self.count_label.pack(side="right")

        # Create the customer search area.
        search_area = tk.Frame(directory, bg="#FFFFFF")
        search_area.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.search_entry = PlaceholderEntry(
            search_area, font=("Segoe UI", 9),
            placeholder="Search by customer ID, name or phone..."
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.search_entry.bind("<KeyRelease>", self.search_customers)

        HoverButton(search_area, text="Show All", width=10,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.show_all_customers).pack(
            side="left", padx=(10, 0), ipady=5)

        # Create the scrollable customer directory.
        self.table = ScrollableFrame(directory, bg="#FFFFFF")
        self.table.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.table.grid_columnconfigure((0, 1, 2), weight=1)

        headers = ["CUSTOMER ID", "CUSTOMER NAME", "PHONE NUMBER"]

        # Display customer directory column headings.
        for column, heading_text in enumerate(headers):
            tk.Label(self.table, text=heading_text,
                     font=("Segoe UI", 8, "bold"), fg="#475569",
                     bg="#F1F5F9", anchor="w").grid(
                row=0, column=column, sticky="ew", padx=4, pady=4, ipady=8)

    # Create and return a labelled customer input field.
    def create_field(self, parent, label, column):
        container = tk.Frame(parent, bg="#FFFFFF")
        container.grid(row=0, column=column, sticky="ew", padx=6)
        tk.Label(container, text=label, font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 5))
        entry = PlaceholderEntry(
            container, font=("Segoe UI", 9),
            placeholder=f"Enter {label.lower()}")
        entry.pack(fill="x", ipady=6)
        return entry

    # Validate customer input and check for duplicate details.
    def validate_customer_fields(self, customer_data, exclude_customer_id=None):
        customer_name = customer_data["customer_name"].strip()
        phone = customer_data["phone"].strip()

        if not customer_name or not phone:
            messagebox.showerror("Validation Error",
                                 "Customer name and phone number are required.")
            return False

        # Check existing customer records for duplicate details.
        for customer in self.get_all_customers():
            existing_id = str(customer.get("customer_id", "")).casefold()

            # Exclude the selected customer during update validation.
            if (exclude_customer_id is not None
                    and existing_id == str(exclude_customer_id).casefold()):
                continue

            existing_name = str(customer.get("customer_name", "")).strip().casefold()
            existing_phone = str(customer.get("phone", "")).strip().casefold()

            if existing_name == customer_name.casefold():
                messagebox.showerror("Validation Error",
                                     "A customer with this name already exists.")
                return False

            if existing_phone == phone.casefold():
                messagebox.showerror("Validation Error",
                                     "A customer with this phone number already exists.")
                return False

        return True

    # Handle customer registration through the graphical interface.
    def register_customer_ui(self):
        customer = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip()
        }

        if not self.validate_customer_fields(customer):
            return

        # Request confirmation before registering the customer.
        if not messagebox.askyesno(
            "Confirm Registration",
            "Are you sure you want to register this customer?"):
            return

        try:
            record = self.register_customer(customer)

            messagebox.showinfo("Registration Successful",
                                f"Customer registered successfully.\n\n"
                                f"Customer ID: {record['customer_id']}")

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Registration Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    # Select a customer and display their information in the form.
    def select_customer(self, customer):
        self.selected_customer_id = customer["customer_id"]

        self.customer_id_label.configure(
            text=self.selected_customer_id,
            fg="#17243A"
        )

        # Populate the input fields with the selected customer details.
        self.customer_name.delete(0, "end")
        self.customer_name.insert(0, customer.get("customer_name", ""))
        self.phone.delete(0, "end")
        self.phone.insert(0, customer.get("phone", ""))

        # Refresh the directory while preserving the current search.
        self.display_customers(
            self.get_all_customers()
            if not self.search_entry.get().strip()
            else self.search_customers(
                self.search_entry.get().strip()
            )
        )

    # Handle customer updates through the graphical interface.
    def update_customer_ui(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer",
                                   "Please click a customer row in the table first.")
            return

        customer_data = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip()
        }

        if not self.validate_customer_fields(
            customer_data, exclude_customer_id=self.selected_customer_id):
            return

        # Request confirmation before updating the customer.
        if not messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to update customer {self.selected_customer_id}?"):
            return

        try:
            self.update_customer(self.selected_customer_id, customer_data)

            messagebox.showinfo("Update Successful",
                                "Customer information updated successfully.")

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Update Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    # Handle customer deletion through the graphical interface.
    def delete_customer_ui(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer",
                                   "Please click a customer row in the table first.")
            return

        # Request confirmation before deleting the customer.
        if not messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete customer {self.selected_customer_id}?"):
            return

        try:
            self.delete_customer(self.selected_customer_id)

            messagebox.showinfo("Deletion Successful",
                                "Customer deleted successfully.")

            self.clear_fields()
            self.show_all_customers()

        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Deletion Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    # Clear customer input fields and reset the selected customer.
    def clear_fields(self):
        self.selected_customer_id = None

        self.customer_id_label.configure(
            text="Automatically generated",
            fg="#64748B"
        )

        self.customer_name.delete(0, "end")
        self.phone.delete(0, "end")

        # Refresh the directory when the table exists.
        if hasattr(self, "table"):
            self.search_customers()

    # Remove existing customer rows while preserving the headers.
    def clear_table(self):
        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    # Display customer records in the scrollable directory.
    def display_customers(self, customers):
        self.clear_table()
        self.count_label.configure(text=f"{len(customers)} customers")

        # Display a message when no matching records are available.
        if not customers:
            tk.Label(self.table, text="No customer records found.",
                     font=("Segoe UI", 10), fg="#94A3B8",
                     bg="#FFFFFF").grid(row=1, column=0, columnspan=3, pady=30)
            return

        # Create a separate row for each customer.
        for row_index, customer in enumerate(customers, start=1):
            customer_id = customer.get("customer_id", "")

            # Highlight the currently selected customer.
            row_color = ("#DBEAFE"
                         if customer_id == self.selected_customer_id
                         else "#FFFFFF")

            row_frame = tk.Frame(self.table, bg=row_color, bd=0)
            row_frame.grid(row=row_index, column=0, columnspan=3,
                           sticky="ew", padx=3, pady=2)
            row_frame.grid_columnconfigure((0, 1, 2), weight=1)

            values = [customer_id,
                      customer.get("customer_name", ""),
                      customer.get("phone", "")]

            # Preserve the correct customer reference for each row.
            def select_row(event, item=customer):
                self.select_customer(item)

            row_frame.bind("<Button-1>", select_row)
            row_frame.configure(cursor="hand2")

            # Create clickable labels for each customer detail.
            for column, value in enumerate(values):
                cell = tk.Label(row_frame, text=str(value),
                                font=("Segoe UI", 9), fg="#334155",
                                bg=row_color, anchor="w", cursor="hand2")
                cell.grid(row=0, column=column, sticky="ew",
                          padx=10, pady=2, ipady=8)
                cell.bind("<Button-1>", select_row)

    # Load and display all registered customers.
    def load_customers(self):
        self.display_customers(self.get_all_customers())

    # Search customer records using the entered keyword.
    def search_customers(self, keyword=None):
        if keyword is None:
            keyword = self.search_entry.get().strip()

        customers = self._filter_customers(keyword)
        self.display_customers(customers)
        return customers

    # Filter customer records without refreshing the interface.
    def _filter_customers(self, keyword):
        keyword = str(keyword).strip().casefold()

        # Return all customers when the search field is empty.
        if not keyword:
            return self.get_all_customers()

        return [
            customer
            for customer in self.customers
            if keyword in str(
                customer.get("customer_id", "")
            ).casefold()
            or keyword in str(
                customer.get("customer_name", "")
            ).casefold()
            or keyword in str(
                customer.get("phone", "")
            ).casefold()
        ]

    # Clear the search field and display all customer records.
    def show_all_customers(self):
        self.search_entry.delete(0, "end")
        self.load_customers()
