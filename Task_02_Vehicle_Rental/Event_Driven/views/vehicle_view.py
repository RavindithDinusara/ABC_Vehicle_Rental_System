import tkinter as tk
from tkinter import ttk, messagebox

from tk_helpers import HoverButton, PlaceholderEntry, ScrollableFrame


class VehicleView:

    def __init__(self, parent, vehicle_controller):
        self.parent = parent
        self.controller = vehicle_controller
        self.selected_registration = None
        self.create_interface()
        self.load_vehicles()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_rowconfigure(2, weight=1)

        form = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 16))

        tk.Label(form, text="Vehicle Details", font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(
            anchor="w", padx=20, pady=(16, 12))

        fields = tk.Frame(form, bg="#FFFFFF")
        fields.pack(fill="x", padx=18, pady=(0, 10))
        fields.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.vehicle_id = self.create_field(fields, "Vehicle ID", 0,
                                            placeholder="Auto-generated")
        self.vehicle_id.configure(state="disabled")
        self.registration = self.create_field(fields, "Registration Number", 1)
        self.model = self.create_field(fields, "Vehicle Model", 2)
        self.vehicle_type = self.create_field(fields, "Vehicle Type", 3)
        self.daily_rate = self.create_field(
            fields, "Daily Rental Price (LKR)", 0, row=1)

        actions = tk.Frame(form, bg="#FFFFFF")
        actions.pack(fill="x", padx=18, pady=(0, 16))

        HoverButton(actions, text="Register Vehicle", width=16,
                    bg="#2563EB", hover_color="#1D4ED8", fg="white",
                    font=("Segoe UI", 9),
                    command=self.register_vehicle).pack(side="left", ipady=5)
        HoverButton(actions, text="Update Vehicle", width=15,
                    bg="#0F766E", hover_color="#115E59", fg="white",
                    font=("Segoe UI", 9),
                    command=self.update_vehicle).pack(side="left", padx=8, ipady=5)
        HoverButton(actions, text="Delete Vehicle", width=14,
                    bg="#DC2626", hover_color="#B91C1C", fg="white",
                    font=("Segoe UI", 9),
                    command=self.delete_vehicle).pack(side="left", ipady=5)
        HoverButton(actions, text="Clear Fields", width=12,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.clear_fields).pack(side="left", padx=8, ipady=5)

        directory = tk.Frame(self.parent, bg="#FFFFFF", bd=0)
        directory.grid(row=2, column=0, sticky="nsew")
        directory.grid_columnconfigure(0, weight=1)
        directory.grid_rowconfigure(2, weight=1)

        top = tk.Frame(directory, bg="#FFFFFF")
        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))

        tk.Label(top, text="Vehicle Inventory", font=("Segoe UI", 13, "bold"),
                 fg="#17243A", bg="#FFFFFF").pack(side="left")

        self.count_label = tk.Label(top, text="0 vehicles",
                                    font=("Segoe UI", 9),
                                    fg="#64748B", bg="#FFFFFF")
        self.count_label.pack(side="right")

        controls = tk.Frame(directory, bg="#FFFFFF")
        controls.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))

        self.search_entry = PlaceholderEntry(
            controls, font=("Segoe UI", 9),
            placeholder="Search registration number or vehicle model...")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.search_entry.bind("<KeyRelease>", self.search_vehicles)

        self.filter_menu = ttk.Combobox(
            controls, values=["All Vehicles", "Available", "Rented"],
            state="readonly", width=16, font=("Segoe UI", 9))
        self.filter_menu.set("All Vehicles")
        self.filter_menu.pack(side="left", padx=10)
        self.filter_menu.bind("<<ComboboxSelected>>",
                              lambda e: self.apply_filter(self.filter_menu.get()))

        HoverButton(controls, text="Refresh", width=10,
                    bg="#E2E8F0", hover_color="#CBD5E1", fg="#334155",
                    font=("Segoe UI", 9),
                    command=self.reset_filters).pack(side="left", ipady=5)

        self.table = ScrollableFrame(directory, bg="#FFFFFF")
        self.table.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.table.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        headers = ["VEHICLE ID", "REGISTRATION", "VEHICLE MODEL",
                   "TYPE", "DAILY RATE (LKR)", "STATUS"]
        for column, title in enumerate(headers):
            tk.Label(self.table, text=title, font=("Segoe UI", 8, "bold"),
                     fg="#475569", bg="#F1F5F9", anchor="w").grid(
                row=0, column=column, sticky="ew", padx=3, pady=4, ipady=8)

    def create_field(self, parent, label, column, row=0, placeholder=None):
        container = tk.Frame(parent, bg="#FFFFFF")
        container.grid(row=row, column=column, sticky="ew", padx=6, pady=4)
        tk.Label(container, text=label, font=("Segoe UI", 9, "bold"),
                 fg="#475569", bg="#FFFFFF").pack(anchor="w", pady=(0, 5))
        entry = PlaceholderEntry(
            container, font=("Segoe UI", 9),
            placeholder=(placeholder if placeholder is not None
                         else f"Enter {label.lower()}"))
        entry.pack(fill="x", ipady=6)
        return entry

    def set_entry(self, entry, value, disabled=False):
        entry.configure(state="normal")
        entry.delete(0, "end")
        if value is not None and str(value) != "":
            entry.insert(0, str(value))
        if disabled:
            entry.configure(state="disabled")

    def validate_vehicle_fields(self, vehicle, exclude_registration=None):
        registration = vehicle["registration_number"]
        model = vehicle["vehicle_model"]
        vehicle_type = vehicle["vehicle_type"]
        daily_rate = vehicle["daily_rate"]
        if not registration or not model or not vehicle_type or not daily_rate:
            messagebox.showerror("Validation Error",
                                 "All vehicle fields are required.")
            return False
        try:
            rate = float(daily_rate)
            if rate <= 0:
                raise ValueError
        except (TypeError, ValueError):
            messagebox.showerror("Validation Error",
                                 "Enter a valid daily rental price greater than zero.")
            return False
        for existing_vehicle in self.controller.search_vehicles(registration):
            existing_registration = str(
                existing_vehicle.get("registration_number", "")
            ).strip().upper()
            if existing_registration != registration.upper():
                continue
            if (exclude_registration is not None
                    and existing_registration == exclude_registration.upper()):
                continue
            messagebox.showerror("Validation Error",
                                 "A vehicle with this registration number already exists.")
            return False
        return True

    def register_vehicle(self):
        vehicle = {
            "registration_number": self.registration.get().strip().upper(),
            "vehicle_model": self.model.get().strip(),
            "vehicle_type": self.vehicle_type.get().strip(),
            "daily_rate": self.daily_rate.get().strip()
        }
        if not self.validate_vehicle_fields(vehicle):
            return
        if not messagebox.askyesno(
            "Confirm Registration",
            "Are you sure you want to register this vehicle?"):
            return
        try:
            created_vehicle = self.controller.register_vehicle(vehicle)
            generated_id = created_vehicle.get("vehicle_id", "")
            messagebox.showinfo("Registration Successful",
                                f"Vehicle registered successfully.\n\n"
                                f"Generated Vehicle ID: {generated_id}")
            self.clear_fields()
            self.reset_filters()
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Registration Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def select_vehicle(self, vehicle):
        self.selected_registration = vehicle.get("registration_number")
        self.set_entry(self.vehicle_id, vehicle.get("vehicle_id", ""), disabled=True)
        self.set_entry(self.registration, vehicle.get("registration_number", ""),
                       disabled=False)
        self.set_entry(self.model, vehicle.get("vehicle_model", ""))
        self.set_entry(self.vehicle_type, vehicle.get("vehicle_type", ""))
        self.set_entry(self.daily_rate, vehicle.get("daily_rate", ""))
        self.display_vehicles(self.get_filtered_vehicles())

    def update_vehicle(self):
        if not self.selected_registration:
            messagebox.showwarning("No Vehicle Selected",
                                   "Please click a vehicle row in the inventory first.")
            return
        vehicle_data = {
            "registration_number": self.registration.get().strip().upper(),
            "vehicle_model": self.model.get().strip(),
            "vehicle_type": self.vehicle_type.get().strip(),
            "daily_rate": self.daily_rate.get().strip()
        }
        for vehicle in self.controller.get_all_vehicles():
            if (vehicle.get("registration_number", "").upper()
                    == self.selected_registration.upper()
                    and vehicle.get("status") == "Rented"):
                messagebox.showerror("Update Error",
                                     "A rented vehicle cannot be updated.")
                return
        if not self.validate_vehicle_fields(
            vehicle_data, exclude_registration=self.selected_registration):
            return
        if not messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to update vehicle {self.selected_registration}?"):
            return
        try:
            self.controller.update_vehicle(self.selected_registration, vehicle_data)
            messagebox.showinfo("Update Successful",
                                "Vehicle details updated successfully.")
            self.clear_fields()
            self.display_vehicles(self.get_filtered_vehicles())
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Update Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def delete_vehicle(self):
        if not self.selected_registration:
            messagebox.showwarning("No Vehicle Selected",
                                   "Please click a vehicle row in the inventory first.")
            return
        for vehicle in self.controller.get_all_vehicles():
            if (vehicle.get("registration_number", "").upper()
                    == self.selected_registration.upper()
                    and vehicle.get("status") == "Rented"):
                messagebox.showerror("Deletion Error",
                                     "A rented vehicle cannot be deleted.")
                return
        if not messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete vehicle {self.selected_registration}?"):
            return
        try:
            self.controller.delete_vehicle(self.selected_registration)
            messagebox.showinfo("Deletion Successful",
                                "Vehicle deleted successfully.")
            self.clear_fields()
            self.display_vehicles(self.get_filtered_vehicles())
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Deletion Error", str(error))
        except Exception as error:
            messagebox.showerror("System Error", str(error))

    def clear_fields(self):
        self.selected_registration = None
        self.set_entry(self.vehicle_id, "", disabled=True)
        self.set_entry(self.registration, "", disabled=False)
        self.set_entry(self.model, "")
        self.set_entry(self.vehicle_type, "")
        self.set_entry(self.daily_rate, "")
        if hasattr(self, "table"):
            self.display_vehicles(self.get_filtered_vehicles())

    def clear_table(self):
        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    def display_vehicles(self, vehicles):
        self.clear_table()
        self.count_label.configure(text=f"{len(vehicles)} vehicles")
        if not vehicles:
            tk.Label(self.table, text="No matching vehicles found.",
                     font=("Segoe UI", 10), fg="#94A3B8",
                     bg="#FFFFFF").grid(row=1, column=0, columnspan=6, pady=30)
            return
        for row_index, vehicle in enumerate(vehicles, start=1):
            registration = vehicle.get("registration_number", "")
            status = vehicle.get("status", "Available")
            row_color = ("#DBEAFE"
                         if registration == self.selected_registration
                         else "#FFFFFF")
            row_frame = tk.Frame(self.table, bg=row_color, bd=0)
            row_frame.grid(row=row_index, column=0, columnspan=6,
                           sticky="ew", padx=3, pady=2)
            row_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)
            values = [
                vehicle.get("vehicle_id", ""),
                registration,
                vehicle.get("vehicle_model", ""),
                vehicle.get("vehicle_type", ""),
                f'{float(vehicle.get("daily_rate", 0)):,.2f}',
                status]

            def select_row(event, item=vehicle):
                self.select_vehicle(item)

            row_frame.bind("<Button-1>", select_row)
            row_frame.configure(cursor="hand2")
            for column, value in enumerate(values):
                text_color = ("#059669" if status == "Available"
                              else "#D97706") if column == 5 else "#334155"
                cell = tk.Label(row_frame, text=str(value),
                                font=("Segoe UI", 9), fg=text_color,
                                bg=row_color, anchor="w", cursor="hand2")
                cell.grid(row=0, column=column, sticky="ew",
                          padx=8, pady=2, ipady=8)
                cell.bind("<Button-1>", select_row)

    def get_filtered_vehicles(self):
        keyword = self.search_entry.get().strip()
        filter_value = self.filter_menu.get()
        vehicles = self.controller.search_vehicles(keyword)
        if filter_value == "Available":
            vehicles = [v for v in vehicles if v.get("status") == "Available"]
        elif filter_value == "Rented":
            vehicles = [v for v in vehicles if v.get("status") == "Rented"]
        return vehicles

    def search_vehicles(self, event=None):
        self.display_vehicles(self.get_filtered_vehicles())

    def apply_filter(self, value):
        self.display_vehicles(self.get_filtered_vehicles())

    def load_vehicles(self):
        self.display_vehicles(self.controller.get_all_vehicles())

    def reset_filters(self):
        self.search_entry.delete(0, "end")
        self.filter_menu.set("All Vehicles")
        self.load_vehicles()