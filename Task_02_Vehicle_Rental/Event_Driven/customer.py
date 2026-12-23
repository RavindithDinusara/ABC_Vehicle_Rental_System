# customer.py

import re
import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import *

# LINEAR SEARCH HELPERS
def linear_search_exact(data, search_key, search_value):
    # Find all records where search_key equals search_value (case-insensitive).
    if not search_key or search_value is None:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []
    results = []
    try:
        for record in data:
            if isinstance(record, dict):
                raw = record.get(search_key, "")
            else:
                raw = getattr(record, search_key, "")
            if raw is None:
                continue
            current = str(raw).strip().casefold()
            if current and current == target:
                results.append(record)

    except (TypeError, AttributeError):
        return []
    return results

def linear_search_any_field(data, fields, search_value):
    # Find all records where any field contains search_value (case-insensitive).
    if not fields:
        return []
    target = str(search_value).strip().casefold()
    if not target:
        return []
    results = []

    try:
        for record in data:
            matched = False
            for field in fields:
                if isinstance(record, dict):
                    raw = record.get(field, "")
                else:
                    raw = getattr(record, field, "")
                if raw is None:
                    continue
                if target in str(raw).casefold():
                    matched = True
                    break
            if matched:
                results.append(record)
    except (TypeError, AttributeError):
        return []
    return results

# CUSTOMER DOMAIN
class Customer:
    # Manage customer records and their business rules.
    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.customers = self.db.load_customers()
        self.rental = None

    def get_all(self):
        return self.customers
    def generate_customer_id(self):
        # Find the highest existing numeric ID to avoid reusing deleted IDs.
        highest = 0
        for c in self.customers:
            cid = str(c.get("customer_id", ""))
            m = re.fullmatch(r"C(\d+)", cid, re.IGNORECASE)
            if m:
                if int(m.group(1)) > highest:
                    highest = int(m.group(1))
        return f"C{highest + 1:06d}"
    def _validate_duplicates(self, name, phone, exclude_id=None):
        # Exclude the current record during updates so unchanged values are allowed.
        name_key = name.strip().lower()
        phone_key = phone.strip().lower()
        if not name_key or not phone_key:
            raise ValueError("Customer name and phone number are required.")
        for c in self.customers:
            existing_id = str(c.get("customer_id", "")).lower()
            if exclude_id is not None and existing_id == str(exclude_id).strip().lower():
                continue
            if str(c.get("customer_name", "")).strip().lower() == name_key:
                raise ValueError("A customer with this name already exists.")
            if str(c.get("phone", "")).strip().lower() == phone_key:
                raise ValueError("A customer with this phone number already exists.")

    def register_customer(self, customer):
        name = str(customer.get("customer_name", "")).strip()
        phone = str(customer.get("phone", "")).strip()
        self._validate_duplicates(name, phone)
        record = {"customer_id": self.generate_customer_id(),"customer_name": name,"phone": phone,}
        self.customers.append(record)
        self.db.save_customers(self.customers)
        return record

    def find_by_id(self, customer_id):
        # Uses linear search (exact match, case-insensitive).
        matches = linear_search_exact(self.customers,"customer_id",customer_id)
        if matches:
            return matches[0]
        return None

    def update_customer(self, customer_id, customer_data):
        c = self.find_by_id(customer_id)
        if not c:
            raise ValueError("Customer not found.")

        name = str(customer_data.get("customer_name", "")).strip()
        phone = str(customer_data.get("phone", "")).strip()
        self._validate_duplicates(name,phone,exclude_id=customer_id)
        c["customer_name"] = name
        c["phone"] = phone
        self.db.save_customers(self.customers)
        return c

    def delete_customer(self, customer_id):
        c = self.find_by_id(customer_id)
        if not c:
            raise ValueError("Customer not found.")
        if self.rental is None:
            raise RuntimeError("Cannot verify deletion safety: rental not connected.")

        # Uses linear search to detect rental history for this customer.
        matches = linear_search_exact(self.rental.get_all(),"customer_id",customer_id)

        if matches:
            raise ValueError("Cannot be deleted because rental records are associated with them.")
        self.customers.remove(c)
        self.db.save_customers(self.customers)
        return c

    def search(self, keyword):
        # Uses linear search (substring across ID, name, phone).
        keyword = str(keyword).strip()
        if not keyword:
            return self.get_all()
        return linear_search_any_field(self.customers,["customer_id", "customer_name", "phone"],keyword)

# CUSTOMER PAGE
class CustomerPage:
    # Provide the Tkinter page for customer management.
    def __init__(self, parent, customer):
        self.parent = parent
        self.customer = customer
        self.selected_id = None
        self._build()
        self._load()

    def _build(self):
        # All Customer page UI creation is handled by tk_helpers.py.
        widgets = build_customer_page(
            self.parent,
            register_command=self.register,
            update_command=self.update,
            delete_command=self.delete,
            clear_command=self.clear,
            search_command=self._on_search,
            show_all_command=self.show_all
        )
        # Store the returned widgets for page event handling.
        self.id_label = widgets["id_label"]
        self.name_entry = widgets["name_entry"]
        self.phone_entry = widgets["phone_entry"]
        self.count_label = widgets["count_label"]
        self.search_entry = widgets["search_entry"]
        self.rows_frame = widgets["rows_frame"]

    def _load(self):
        self._display(self.customer.get_all())

    def _display(self, customers):
        # Delegate customer row design and creation to tk_helpers.py.
        self.count_label.configure(text=f"{len(customers)} customers")
        display_customer_rows(self.rows_frame,customers,self.selected_id,self._select)

    def _select(self, customer):
        self.selected_id = customer["customer_id"]
        self.id_label.configure(text=self.selected_id,fg=FG_DARK)

        self.name_entry.delete(0, "end")
        self.name_entry.insert(0,customer.get("customer_name", ""))

        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0,customer.get("phone", ""))

        keyword = self.search_entry.get().strip()

        if keyword:
            self._display(self.customer.search(keyword))
        else:
            self._display(self.customer.get_all())

    def _on_search(self, event=None):
        self._display(self.customer.search(self.search_entry.get().strip()))

    def show_all(self):
        self.search_entry.delete(0, "end")
        self._load()

    def clear(self):
        self.selected_id = None
        self.id_label.configure(text="Automatically generated",fg=FG_LIGHT)
        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self._on_search()

    def register(self):
        data = {"customer_name": self.name_entry.get().strip(),"phone": self.phone_entry.get().strip(),}

        if not data["customer_name"] or not data["phone"]:
            messagebox.showerror("Validation Error","Customer name and phone number are required.")
            return
        if not messagebox.askyesno("Confirm Registration","Are you sure you want to register this customer?"):
            return

        try:
            record = self.customer.register_customer(data)
            messagebox.showinfo(
                "Registration Successful",
                f"Customer registered successfully.\n\n"
                f"Customer ID: {record['customer_id']}"
            )
            self.clear()
            self.show_all()

        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Registration Error",str(e))
        except Exception as e:
            messagebox.showerror("System Error",str(e))

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("Select Customer","Please click a customer row first.")
            return

        data = {"customer_name": self.name_entry.get().strip(),"phone": self.phone_entry.get().strip(),}

        if not messagebox.askyesno("Confirm Update",f"Update customer {self.selected_id}?"):
            return

        try:
            self.customer.update_customer(self.selected_id,data)
            messagebox.showinfo("Update Successful""Customer updated successfully.")
            self.clear()
            self.show_all()

        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Update Error",str(e))
        except Exception as e:
            messagebox.showerror("System Error",str(e))

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Select Customer","Please click a customer row first.")
            return
        if not messagebox.askyesno("Confirm Deletion",f"Delete customer {self.selected_id}?"):
            return

        try:
            self.customer.delete_customer(self.selected_id)
            messagebox.showinfo("Deletion Successful","Customer deleted successfully.")
            self.clear()
            self.show_all()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Deletion Error",str(e))
        except Exception as e:
            messagebox.showerror("System Error",str(e))