import re
import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import HoverButton, PlaceholderEntry, ScrollableFrame

class Customer:
    #Customer functions
    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.customers = self.db.load_customers()
        # Set by main() so delete can check rental history
        self.rental = None

    def get_all(self):
        return self.customers

    def generate_customer_id(self):
        # Find the highest numeric suffix in IDs like C000001
        highest_id = 0
        for customer in self.customers:
            customer_id = str(customer.get("customer_id", ""))
            match = re.fullmatch(r"C(\d+)", customer_id, re.IGNORECASE)
            if match:
                highest_id = max(highest_id, int(match.group(1)))
        return f"C{highest_id + 1:06d}"

    def validate_customer_details(self, customer_name, phone,exclude_customer_id=None):
        customer_name = customer_name.strip().casefold()
        phone = phone.strip().casefold()

        if not customer_name or not phone:
            raise ValueError("Customer name and phone number are required.")

        for customer in self.customers:
            existing_id = str(customer.get("customer_id", "")).casefold()
            # Skip the customer being updated
            if (exclude_customer_id is not None
                    and existing_id == str(exclude_customer_id).strip().casefold()):
                continue

            existing_name = str(customer.get("customer_name", "")).strip().casefold()
            existing_phone = str(customer.get("phone", "")).strip().casefold()

            if existing_name == customer_name:
                raise ValueError("A customer with this name already exists.")
            if existing_phone == phone:
                raise ValueError("A customer with this phone number already exists.")

    def register_customer(self, customer):
        customer_name = str(customer.get("customer_name", "")).strip()
        phone = str(customer.get("phone", "")).strip()

        self.validate_customer_details(customer_name, phone)

        record = {
            "customer_id": self.generate_customer_id(),
            "customer_name": customer_name,
            "phone": phone,
        }
        self.customers.append(record)
        self.db.save_customers(self.customers)
        return record

    def find_by_id(self, customer_id):
        target = str(customer_id).strip().casefold()
        return next(
            (c for c in self.customers
             if str(c.get("customer_id", "")).casefold() == target),
            None,
        )

    def update_customer(self, customer_id, customer_data):
        customer = self.find_by_id(customer_id)
        if not customer:
            raise ValueError("Customer not found.")

        customer_name = str(customer_data.get("customer_name", "")).strip()
        phone = str(customer_data.get("phone", "")).strip()

        self.validate_customer_details(customer_name, phone, exclude_customer_id=customer_id)

        customer["customer_name"] = customer_name
        customer["phone"] = phone
        self.db.save_customers(self.customers)
        return customer

    def delete_customer(self, customer_id):
        customer = self.find_by_id(customer_id)
        if not customer:
            raise ValueError("Customer not found.")

        # Refuse deletion when the rental reference isn't wired
        if self.rental is None:
            raise RuntimeError("Cannot verify deletion safety: rental not connected.")

        # Block deletion if any rental history references this customer
        for rental in self.rental.get_all():
            if (str(rental.get("customer_id", "")).casefold()
                    == str(customer_id).strip().casefold()):
                raise ValueError(
                    "This customer cannot be deleted because "
                    "rental records are associated with them.")

        self.customers.remove(customer)
        self.db.save_customers(self.customers)
        return customer

    def search(self, keyword):
        keyword = str(keyword).strip().casefold()
        if not keyword:
            return self.get_all()
        return [
            c for c in self.customers
            if keyword in str(c.get("customer_id", "")).casefold()
            or keyword in str(c.get("customer_name", "")).casefold()
            or keyword in str(c.get("phone", "")).casefold()
        ]

class CustomerPage:
    #Tkinter page
    def __init__(self, parent, customer):
        self.parent = parent
        self.customer = customer
        self.selected_customer_id = None
        self.create_interface()
        self.load_customers()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(2, weight=1)

        # Registration / edit form
        form = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        tk.Label(form, text="Customer Information",
                 font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(anchor="w", padx=20, pady=(16, 12))

        fields = tk.Frame(form, bg="#FFFFFF")
        fields.pack(fill="x", padx=18, pady=(0, 10))
        fields.grid_columnconfigure((0, 1, 2), weight=1)

        # Customer ID is auto-generated (read-only display)
        id_container = tk.Frame(fields, bg="#FFFFFF")
        id_container.grid(row=0, column=0, sticky="ew", padx=6)
        tk.Label(id_container, text="Customer ID",
                 font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 5))
        self.customer_id_label = tk.Label(
            id_container, text="Automatically generated",
            bg="#F1F5F9", fg="#64748B", anchor="w", font=("Segoe UI", 9))
        self.customer_id_label.pack(fill="x", ipady=7)

        self.customer_name = self.create_field(fields, "Customer Name", 1)
        self.phone = self.create_field(fields, "Phone Number", 2)

        # Action buttons
        actions = tk.Frame(form, bg="#FFFFFF")
        actions.pack(fill="x", padx=18, pady=(0, 16))

        HoverButton(actions, text="Register Customer", width=16,
                    bg="#2563EB", hover_color="#1D4ED8", fg="white",
                    font=("Segoe UI", 9),
                    command=self.register_customer).pack(side="left", ipady=5)
        HoverButton(actions, text="Update Customer", width=15,
                    bg="#0F766E", hover_color="#115E59", fg="white",
                    font=("Segoe UI", 9),
                    command=self.update_customer).pack(side="left", padx=8, ipady=5)
        HoverButton(actions, text="Delete Customer", width=14,
                    bg="#DC2626", hover_color="#B91C1C", fg="white",
                    font=("Segoe UI", 9),
                    command=self.delete_customer).pack(side="left", ipady=5)
        HoverButton(actions, text="Clear", width=9,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.clear_fields).pack(side="left", padx=8, ipady=5)

        # Searchable customer directory
        directory = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        directory.grid(row=2, column=0, sticky="nsew")
        directory.grid_columnconfigure(0, weight=1)
        directory.grid_rowconfigure(2, weight=1)

        top = tk.Frame(directory, bg="#FFFFFF")
        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))
        tk.Label(top, text="All Customers", font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(side="left")
        self.count_label = tk.Label(top, text="0 customers",
                                    font=("Segoe UI", 9),
                                    fg="#64748B", bg="#FFFFFF")
        self.count_label.pack(side="right")

        search_area = tk.Frame(directory, bg="#FFFFFF")
        search_area.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.search_entry = PlaceholderEntry(
            search_area, font=("Segoe UI", 9),
            placeholder="Search by customer ID, name or phone...")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.search_entry.bind("<KeyRelease>", self.search_customers)

        HoverButton(search_area, text="Show All", width=10,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.show_all_customers).pack(
            side="left", padx=(10, 0), ipady=5)

        self.table = ScrollableFrame(directory, bg="#FFFFFF")
        self.table.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.table.grid_columnconfigure((0, 1, 2), weight=1)

        headers = ["CUSTOMER ID", "CUSTOMER NAME", "PHONE NUMBER"]
        for column, title in enumerate(headers):
            tk.Label(self.table, text=title,
                     font=("Segoe UI", 8, "bold"), fg="#475569",
                     bg="#F1F5F9", anchor="w").grid(
                row=0, column=column, sticky="ew", padx=4, pady=4, ipady=8)

    def create_field(self, parent, label, column):
        # Helper that builds a labeled entry widget
        container = tk.Frame(parent, bg="#FFFFFF")
        container.grid(row=0, column=column, sticky="ew", padx=6)
        tk.Label(container, text=label, font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 5))
        entry = PlaceholderEntry(container,font=("Segoe UI", 9),placeholder=f"Enter {label.lower()}")
        entry.pack(fill="x", ipady=6)
        return entry

    def validate_customer_fields(self, customer_data, exclude_customer_id=None):
        customer_name = customer_data["customer_name"].strip()
        phone = customer_data["phone"].strip()

        if not customer_name or not phone:
            messagebox.showerror("Validation Error","Customer name and phone number are required.")
            return False

        for customer in self.customer.get_all():
            existing_id = str(customer.get("customer_id", "")).casefold()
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

    def register_customer(self):
        customer = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip(),
        }
        if not self.validate_customer_fields(customer):
            return
        if not messagebox.askyesno(
            "Confirm Registration",
            "Are you sure you want to register this customer?"):
            return
        try:
            record = self.customer.register_customer(customer)
            messagebox.showinfo("Registration Successful",
                                f"Customer registered successfully.\n\n"
                                f"Customer ID: {record['customer_id']}")
            self.clear_fields()
            self.show_all_customers()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Registration Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def select_customer(self, customer):
        # Load the clicked row into the form
        self.selected_customer_id = customer["customer_id"]
        self.customer_id_label.configure(text=self.selected_customer_id,fg="#17243A")
        self.customer_name.delete(0, "end")
        self.customer_name.insert(0, customer.get("customer_name", ""))
        self.phone.delete(0, "end")
        self.phone.insert(0, customer.get("phone", ""))

        self.display_customers(
            self.customer.get_all()
            if not self.search_entry.get().strip()
            else self.customer.search(self.search_entry.get().strip()))

    def update_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer","Please click a customer row in the table first.")
            return
        customer_data = {
            "customer_name": self.customer_name.get().strip(),
            "phone": self.phone.get().strip(),
        }
        if not self.validate_customer_fields(
            customer_data, exclude_customer_id=self.selected_customer_id):
            return
        if not messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to update customer {self.selected_customer_id}?"):
            return
        try:
            self.customer.update_customer(self.selected_customer_id, customer_data)
            messagebox.showinfo("Update Successful","Customer information updated successfully.")
            self.clear_fields()
            self.show_all_customers()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Update Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def delete_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer","Please click a customer row in the table first.")
            return
        if not messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete customer {self.selected_customer_id}?"):
            return
        try:
            self.customer.delete_customer(self.selected_customer_id)
            messagebox.showinfo("Deletion Successful","Customer deleted successfully.")
            self.clear_fields()
            self.show_all_customers()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Deletion Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def clear_fields(self):
        self.selected_customer_id = None
        self.customer_id_label.configure(text="Automatically generated",fg="#64748B")
        self.customer_name.delete(0, "end")
        self.phone.delete(0, "end")
        if hasattr(self, "table"):
            self.search_customers()

    def clear_table(self):
        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    def display_customers(self, customers):
        self.clear_table()
        self.count_label.configure(text=f"{len(customers)} customers")

        if not customers:
            tk.Label(self.table, text="No customer records found.",
                     font=("Segoe UI", 10), fg="#94A3B8",
                     bg="#FFFFFF").grid(row=1, column=0, columnspan=3, pady=30)
            return

        for row_index, customer in enumerate(customers, start=1):
            customer_id = customer.get("customer_id", "")
            row_color = ("#DBEAFE"
                         if customer_id == self.selected_customer_id
                         else "#FFFFFF")
            row_frame = tk.Frame(self.table, bg=row_color, bd=0)
            row_frame.grid(row=row_index, column=0, columnspan=3,
                           sticky="ew", padx=3, pady=2)
            row_frame.grid_columnconfigure((0, 1, 2), weight=1)
            values = [customer_id,customer.get("customer_name", ""),customer.get("phone", "")]

            def select_row(event, item=customer):
                self.select_customer(item)

            row_frame.bind("<Button-1>", select_row)
            row_frame.configure(cursor="hand2")
            for column, value in enumerate(values):
                cell = tk.Label(row_frame, text=str(value),
                                font=("Segoe UI", 9), fg="#334155",
                                bg=row_color, anchor="w", cursor="hand2")
                cell.grid(row=0, column=column, sticky="ew",padx=10, pady=2, ipady=8)
                cell.bind("<Button-1>", select_row)

    def load_customers(self):
        self.display_customers(self.customer.get_all())

    def search_customers(self, event=None):
        keyword = self.search_entry.get().strip()
        self.display_customers(self.customer.search(keyword))

    def show_all_customers(self):
        self.search_entry.delete(0, "end")
        self.load_customers()