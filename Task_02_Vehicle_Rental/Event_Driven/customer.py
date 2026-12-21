# Customer module — linear search defined and used in this file

import re
import tkinter as tk
from tkinter import messagebox
from database.json_database import JSONDatabase
from tk_helpers import (
    HoverButton, PlaceholderEntry, ScrollableFrame,
    blue_button, teal_button, red_button, light_button,
    section_title, form_field, table_header, clear_children,
    BG_WHITE, BG_MAIN, BG_HEADER_ROW, BG_ROW_SELECTED, BG_DISABLED,
    FG_DARK, FG_MEDIUM, FG_LIGHT, FG_MUTED,
    FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_SMALL_BOLD,
)


# ---------- LINEAR SEARCH HELPERS ----------

def linear_search_exact(data, search_key, search_value):
    """Find all records where search_key == search_value (case-insensitive)."""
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
    """Find all records where ANY field contains search_value (case-insensitive)."""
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


# ---------- CUSTOMER DOMAIN ----------

class Customer:
    """Customer records and business rules."""

    def __init__(self, database=None):
        self.db = database or JSONDatabase()
        self.customers = self.db.load_customers()
        self.rental = None

    def get_all(self):
        return self.customers

    def generate_customer_id(self):
        highest = 0
        for c in self.customers:
            cid = str(c.get("customer_id", ""))
            m = re.fullmatch(r"C(\d+)", cid, re.IGNORECASE)
            if m:
                if int(m.group(1)) > highest:
                    highest = int(m.group(1))
        return f"C{highest + 1:06d}"

    def _validate_duplicates(self, name, phone, exclude_id=None):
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
        record = {
            "customer_id": self.generate_customer_id(),
            "customer_name": name,
            "phone": phone,
        }
        self.customers.append(record)
        self.db.save_customers(self.customers)
        return record

    def find_by_id(self, customer_id):
        # Uses linear search (exact match, case-insensitive)
        matches = linear_search_exact(self.customers, "customer_id", customer_id)
        if matches:
            return matches[0]
        return None

    def update_customer(self, customer_id, customer_data):
        c = self.find_by_id(customer_id)
        if not c:
            raise ValueError("Customer not found.")
        name = str(customer_data.get("customer_name", "")).strip()
        phone = str(customer_data.get("phone", "")).strip()
        self._validate_duplicates(name, phone, exclude_id=customer_id)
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

        # Uses linear search to detect rental history for this customer
        matches = linear_search_exact(self.rental.get_all(), "customer_id",
                                       customer_id)
        if matches:
            raise ValueError(
                "This customer cannot be deleted because "
                "rental records are associated with them.")

        self.customers.remove(c)
        self.db.save_customers(self.customers)
        return c

    def search(self, keyword):
        # Uses linear search (substring across ID, name, phone)
        keyword = str(keyword).strip()
        if not keyword:
            return self.get_all()
        return linear_search_any_field(
            self.customers,
            ["customer_id", "customer_name", "phone"],
            keyword,
        )


# ---------- CUSTOMER PAGE ----------

class CustomerPage:
    """Tkinter page for customer management."""

    def __init__(self, parent, customer):
        self.parent = parent
        self.customer = customer
        self.selected_id = None
        self._build()
        self._load()

    def _build(self):
        form = tk.Frame(self.parent, bg=BG_WHITE)
        form.pack(fill="x", pady=(0, 16))
        section_title(form, "Customer Information")

        fields = tk.Frame(form, bg=BG_WHITE)
        fields.pack(fill="x", padx=12, pady=(0, 10))

        id_box = tk.Frame(fields, bg=BG_WHITE)
        id_box.pack(side="left", fill="x", expand=True, padx=6)
        tk.Label(id_box, text="Customer ID", font=FONT_BOLD,
                 fg=FG_MEDIUM, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 4))
        self.id_label = tk.Label(id_box, text="Automatically generated",
                                 bg=BG_DISABLED, fg=FG_LIGHT,
                                 anchor="w", font=FONT_BODY)
        self.id_label.pack(fill="x", ipady=6)

        self.name_entry = form_field(fields, "Customer Name")
        self.phone_entry = form_field(fields, "Phone Number")

        actions = tk.Frame(form, bg=BG_WHITE)
        actions.pack(fill="x", padx=18, pady=(0, 16))
        blue_button(actions, "Register Customer", self.register, 16).pack(side="left", ipady=5)
        teal_button(actions, "Update Customer", self.update, 15).pack(side="left", padx=8, ipady=5)
        red_button(actions, "Delete Customer", self.delete, 14).pack(side="left", ipady=5)
        light_button(actions, "Clear", self.clear, 9).pack(side="left", padx=8, ipady=5)

        directory = tk.Frame(self.parent, bg=BG_WHITE)
        directory.pack(fill="both", expand=True)

        top = tk.Frame(directory, bg=BG_WHITE)
        top.pack(fill="x", padx=18, pady=(16, 10))
        tk.Label(top, text="All Customers", font=FONT_TITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(side="left")
        self.count_label = tk.Label(top, text="0 customers",
                                    font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE)
        self.count_label.pack(side="right")

        search_row = tk.Frame(directory, bg=BG_WHITE)
        search_row.pack(fill="x", padx=18, pady=(0, 10))
        self.search_entry = PlaceholderEntry(
            search_row, font=FONT_BODY,
            placeholder="Search by customer ID, name or phone...")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.search_entry.bind("<KeyRelease>", self._on_search)
        light_button(search_row, "Show All", self.show_all, 10).pack(side="left", padx=(10, 0), ipady=5)

        table_wrapper = tk.Frame(directory, bg=BG_WHITE)
        table_wrapper.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        table_header(table_wrapper, ["CUSTOMER ID", "CUSTOMER NAME", "PHONE NUMBER"])
        self.rows_frame = ScrollableFrame(table_wrapper, bg=BG_WHITE)
        self.rows_frame.pack(fill="both", expand=True)

    def _load(self):
        self._display(self.customer.get_all())

    def _display(self, customers):
        clear_children(self.rows_frame)
        self.count_label.configure(text=f"{len(customers)} customers")
        if not customers:
            tk.Label(self.rows_frame, text="No customer records found.",
                     font=FONT_BODY, fg=FG_MUTED, bg=BG_WHITE).pack(pady=30)
            return
        for c in customers:
            cid = c.get("customer_id", "")
            bg = BG_ROW_SELECTED if cid == self.selected_id else BG_WHITE
            row = tk.Frame(self.rows_frame, bg=bg, cursor="hand2")
            row.pack(fill="x", padx=3, pady=2)
            values = [cid, c.get("customer_name", ""), c.get("phone", "")]
            for v in values:
                cell = tk.Label(row, text=str(v), font=FONT_BODY,
                                fg=FG_MEDIUM, bg=bg, anchor="w", cursor="hand2")
                cell.pack(side="left", fill="x", expand=True, padx=10, pady=8)
                cell.bind("<Button-1>", lambda e, r=c: self._select(r))
            row.bind("<Button-1>", lambda e, r=c: self._select(r))

    def _select(self, customer):
        self.selected_id = customer["customer_id"]
        self.id_label.configure(text=self.selected_id, fg=FG_DARK)
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, customer.get("customer_name", ""))
        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0, customer.get("phone", ""))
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
        self.id_label.configure(text="Automatically generated", fg=FG_LIGHT)
        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self._on_search()

    def register(self):
        data = {
            "customer_name": self.name_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
        }
        if not data["customer_name"] or not data["phone"]:
            messagebox.showerror("Validation Error",
                                 "Customer name and phone number are required.")
            return
        if not messagebox.askyesno("Confirm Registration",
                                    "Are you sure you want to register this customer?"):
            return
        try:
            record = self.customer.register_customer(data)
            messagebox.showinfo("Registration Successful",
                                f"Customer registered successfully.\n\n"
                                f"Customer ID: {record['customer_id']}")
            self.clear()
            self.show_all()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Registration Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("Select Customer",
                                   "Please click a customer row first.")
            return
        data = {
            "customer_name": self.name_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
        }
        if not messagebox.askyesno("Confirm Update",
                                    f"Update customer {self.selected_id}?"):
            return
        try:
            self.customer.update_customer(self.selected_id, data)
            messagebox.showinfo("Update Successful", "Customer updated successfully.")
            self.clear()
            self.show_all()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Update Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Select Customer",
                                   "Please click a customer row first.")
            return
        if not messagebox.askyesno("Confirm Deletion",
                                    f"Delete customer {self.selected_id}?"):
            return
        try:
            self.customer.delete_customer(self.selected_id)
            messagebox.showinfo("Deletion Successful", "Customer deleted successfully.")
            self.clear()
            self.show_all()
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Deletion Error", str(e))
        except Exception as e:
            messagebox.showerror("System Error", str(e))