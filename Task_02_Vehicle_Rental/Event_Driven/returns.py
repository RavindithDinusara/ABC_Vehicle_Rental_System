# Returns module — linear search defined and used in this file

from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox
from tk_helpers import (
    HoverButton, PlaceholderEntry, ScrollableFrame,
    blue_button, section_title, plain_field, clear_children,
    BG_WHITE, BG_MAIN, FG_DARK, FG_MEDIUM, FG_LIGHT, FG_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BOLD, FONT_LARGE_VALUE,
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


# ---------- RETURN DOMAIN ----------

class Return:
    """Vehicle return logic."""

    def __init__(self, rental, vehicle, settings):
        self.rental = rental
        self.vehicle = vehicle
        self.settings = settings

    def get_active_rentals(self):
        return self.rental.get_active_rentals()

    def get_completed_rentals(self):
        return self.rental.get_completed_rentals()

    def process_return(self, registration, actual_return_date):
        registration = str(registration).strip().upper()

        # Uses linear search to find rentals matching this registration
        candidates = linear_search_exact(self.rental.rentals,
                                          "registration_number", registration)
        rental = None
        for item in candidates:
            if item.get("status") == "Rented":
                rental = item
                break
        if not rental:
            raise ValueError("No active rental found for this vehicle.")

        try:
            actual = datetime.strptime(actual_return_date, "%Y-%m-%d").date()
            rdate = datetime.strptime(rental["rental_date"], "%Y-%m-%d").date()
            exp = datetime.strptime(rental["expected_return_date"], "%Y-%m-%d").date()
        except (ValueError, KeyError) as e:
            raise ValueError("Invalid rental or return date.") from e

        if actual < rdate:
            raise ValueError("Return date cannot be before rental date.")

        late_days = max(0, (actual - exp).days)
        late_fee = late_days * self.settings.get_late_fee()

        rental["actual_return_date"] = actual_return_date
        rental["late_days"] = late_days
        rental["late_fee"] = late_fee
        rental["total_fee"] = float(rental["rental_fee"]) + late_fee
        rental["status"] = "Returned"

        vehicle = self.vehicle.find_by_registration(registration)
        if not vehicle:
            raise ValueError("Vehicle record not found.")
        vehicle.update({
            "status": "Available",
            "rented_by": None,
            "rental_date": None,
            "expected_return_date": None,
            "estimated_rental_fee": 0.00,
        })
        self.vehicle.save()
        self.rental.db.save_rentals(self.rental.rentals)
        return rental


# ---------- RETURN PAGE ----------

class ReturnPage:
    """Tkinter page for vehicle returns."""

    def __init__(self, parent, returns, settings):
        self.parent = parent
        self.returns = returns
        self.settings = settings
        self.selected_rental = None
        self._build()
        self._load_active()
        self._load_completed()

    def _build(self):
        top = tk.Frame(self.parent, bg=BG_MAIN)
        top.pack(fill="x", pady=8)
        self._build_search_panel(top)
        self._build_return_panel(top)
        self._build_records()

    def _build_search_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_WHITE)
        panel.pack(side="left", fill="both", expand=True, padx=(22, 7))

        tk.Label(panel, text="Find an Active Rental", font=FONT_TITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", padx=16, pady=(14, 8))

        self.search_entry = PlaceholderEntry(
            panel, font=FONT_BODY,
            placeholder="Search by registration, model or customer...")
        self.search_entry.pack(fill="x", padx=16, pady=(0, 10), ipady=5)
        self.search_entry.bind("<KeyRelease>", self._on_search)

        tk.Label(panel, text="Matching active rentals",
                 font=FONT_BOLD, fg=FG_MEDIUM, bg=BG_WHITE).pack(
            anchor="w", padx=16, pady=(0, 4))

        self.search_results = ScrollableFrame(panel, bg=BG_WHITE, height=105)
        self.search_results.pack(fill="x", padx=16, pady=(0, 14))

    def _build_return_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_WHITE)
        panel.pack(side="left", fill="both", expand=True, padx=(7, 22))

        tk.Label(panel, text="Return Details", font=FONT_TITLE,
                 fg=FG_DARK, bg=BG_WHITE).pack(anchor="w", padx=16, pady=(14, 10))

        self.details_label = tk.Label(
            panel, text="Search and select an active rental.",
            justify="left", anchor="w", fg=FG_LIGHT, bg=BG_WHITE,
            font=FONT_BODY)
        self.details_label.pack(fill="x", padx=16, pady=6)

        date_row = tk.Frame(panel, bg=BG_WHITE)
        date_row.pack(fill="x", padx=16, pady=10)
        self.actual_return = plain_field(date_row, "Actual Return Date",
                                          date.today().isoformat())
        self.actual_return.bind("<KeyRelease>",
                                 lambda e: self._update_preview())

        self.preview_label = tk.Label(
            panel, text="Fee preview appears after selecting a rental.",
            justify="left", anchor="w", font=FONT_LARGE_VALUE,
            fg=FG_DARK, bg=BG_WHITE)
        self.preview_label.pack(fill="x", padx=16, pady=6)

        self.process_button = blue_button(
            panel, "Process Vehicle Return", self.process_return, 20)
        self.process_button.configure(state="disabled")
        self.process_button.pack(anchor="w", padx=16, pady=(10, 16), ipady=6)

    def _build_records(self):
        records = tk.Frame(self.parent, bg=BG_WHITE)
        records.pack(fill="both", expand=True, padx=22, pady=8)

        self.tabs = ttk.Notebook(records)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        active_tab = tk.Frame(self.tabs, bg=BG_WHITE)
        completed_tab = tk.Frame(self.tabs, bg=BG_WHITE)
        self.tabs.add(active_tab, text="Active Rentals")
        self.tabs.add(completed_tab, text="Completed Returns")

        self.active_table = self._make_table(
            active_tab,
            ("rental_id", "registration", "vehicle", "customer",
             "rental_date", "expected_date", "rental_fee"),
            ("Rental ID", "Registration", "Vehicle", "Customer",
             "Rental Date", "Expected Return", "Rental Fee"))

        self.completed_table = self._make_table(
            completed_tab,
            ("rental_id", "registration", "customer", "actual_date",
             "late_days", "late_fee", "total_fee"),
            ("Rental ID", "Registration", "Customer", "Actual Return",
             "Late Days", "Late Fee", "Total Fee"))

    def _make_table(self, parent, columns, headings):
        container = tk.Frame(parent, bg=BG_WHITE)
        container.pack(fill="both", expand=True, padx=5, pady=5)
        table = ttk.Treeview(container, columns=columns,
                             show="headings", height=7)
        for column, heading in zip(columns, headings):
            table.heading(column, text=heading)
            table.column(column, width=115, minwidth=85, anchor="center")
        vsb = ttk.Scrollbar(container, orient="vertical", command=table.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=table.xview)
        table.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        table.pack(side="top", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        return table

    def _on_search(self, event=None):
        keyword = self.search_entry.get().strip()
        clear_children(self.search_results)
        if not keyword:
            return

        active = self.returns.get_active_rentals()

        # Uses linear search across four fields
        matches = linear_search_any_field(
            active,
            ["registration_number", "vehicle_model", "customer_name", "customer_id"],
            keyword,
        )

        if not matches:
            tk.Label(self.search_results, text="No matching active rentals.",
                     fg=FG_LIGHT, bg=BG_WHITE, font=FONT_BODY).pack(pady=8)
            return

        for r in matches:
            text = (f"{r.get('registration_number', '')}  |  "
                    f"{r.get('vehicle_model', '')}  |  "
                    f"{r.get('customer_name', '')}  |  "
                    f"Expected: {r.get('expected_return_date', '')}")
            HoverButton(self.search_results, text=text,
                        anchor="w", justify="left",
                        bg=BG_WHITE, hover_color="#F1F5F9", fg=FG_DARK,
                        font=FONT_BODY,
                        command=lambda item=r: self._select_rental(item)
                        ).pack(fill="x", padx=5, pady=2, ipady=3)

    def _select_rental(self, rental):
        self.selected_rental = rental
        self.details_label.configure(
            text=(f"Vehicle: {rental.get('vehicle_model', '')}\n"
                  f"Registration: {rental.get('registration_number', '')}\n"
                  f"Customer: {rental.get('customer_name', '')} "
                  f"({rental.get('customer_id', '')})\n"
                  f"Rental Date: {rental.get('rental_date', '')}\n"
                  f"Expected Return: {rental.get('expected_return_date', '')}\n"
                  f"Daily Rate: LKR {float(rental.get('daily_rate', 0)):,.2f}\n"
                  f"Original Fee: LKR {float(rental.get('rental_fee', 0)):,.2f}"),
            fg=FG_DARK)
        self.process_button.configure(state="normal")
        self._update_preview()

    def _update_preview(self):
        if not self.selected_rental:
            return
        try:
            actual = datetime.strptime(
                self.actual_return.get().strip(), "%Y-%m-%d").date()
            exp = datetime.strptime(
                self.selected_rental["expected_return_date"], "%Y-%m-%d").date()
            rdate = datetime.strptime(
                self.selected_rental["rental_date"], "%Y-%m-%d").date()
            if actual < rdate:
                self.preview_label.configure(
                    text="Invalid return date: before rental date.")
                return
            late_days = max(0, (actual - exp).days)
            late_fee = late_days * self.settings.get_late_fee()
            total = float(self.selected_rental.get("rental_fee", 0)) + late_fee
            self.preview_label.configure(
                text=(f"Late Days: {late_days}     |     "
                      f"Late Fee: LKR {late_fee:,.2f}     |     "
                      f"Total: LKR {total:,.2f}"))
        except (ValueError, KeyError, TypeError):
            self.preview_label.configure(
                text="Enter a valid return date using YYYY-MM-DD.")

    def process_return(self):
        if not self.selected_rental:
            messagebox.showwarning("No Rental", "Select an active rental first.")
            return
        date_str = self.actual_return.get().strip()
        if not messagebox.askyesno(
            "Confirm Vehicle Return",
            f"Return {self.selected_rental.get('vehicle_model', '')} "
            f"({self.selected_rental.get('registration_number', '')})?"):
            return
        try:
            result = self.returns.process_return(
                self.selected_rental["registration_number"], date_str)
            messagebox.showinfo(
                "Return Completed",
                f"Registration: {result['registration_number']}\n"
                f"Late Days: {result['late_days']}\n"
                f"Late Fee: LKR {result['late_fee']:,.2f}\n"
                f"Total: LKR {result['total_fee']:,.2f}")
            self.selected_rental = None
            self.details_label.configure(
                text="Search and select an active rental.", fg=FG_LIGHT)
            self.preview_label.configure(
                text="Fee preview appears after selecting a rental.")
            self.process_button.configure(state="disabled")
            self._load_active()
            self._load_completed()
            self._on_search()
        except (ValueError, RuntimeError, KeyError, TypeError) as e:
            messagebox.showerror("Return Error", str(e))

    def _load_active(self):
        for item in self.active_table.get_children():
            self.active_table.delete(item)
        for r in self.returns.get_active_rentals():
            self.active_table.insert("", "end", values=(
                r.get("rental_id", ""),
                r.get("registration_number", ""),
                r.get("vehicle_model", ""),
                r.get("customer_name", ""),
                r.get("rental_date", ""),
                r.get("expected_return_date", ""),
                f"LKR {float(r.get('rental_fee', 0)):,.2f}"))

    def _load_completed(self):
        for item in self.completed_table.get_children():
            self.completed_table.delete(item)
        for r in self.returns.get_completed_rentals():
            self.completed_table.insert("", "end", values=(
                r.get("rental_id", ""),
                r.get("registration_number", ""),
                r.get("customer_name", ""),
                r.get("actual_return_date", ""),
                r.get("late_days", 0),
                f"LKR {float(r.get('late_fee', 0)):,.2f}",
                f"LKR {float(r.get('total_fee', 0)):,.2f}"))