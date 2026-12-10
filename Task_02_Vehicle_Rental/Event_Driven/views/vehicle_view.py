
import customtkinter as ctk
from tkinter import messagebox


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

        # Registration and update form
        form = ctk.CTkFrame(
            self.parent,
            fg_color="#FFFFFF",
            corner_radius=14
        )
        form.grid(row=1, column=0, sticky="ew", pady=(0, 18))

        ctk.CTkLabel(
            form,
            text="Vehicle Details",
            font=("Arial", 17, "bold"),
            text_color="#17243A"
        ).pack(anchor="w", padx=22, pady=(18, 14))

        fields = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        fields.pack(fill="x", padx=20, pady=(0, 12))

        fields.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Automatically generated ID - read-only
        self.vehicle_id = self.create_field(
            fields,
            "Vehicle ID",
            0,
            placeholder="Auto-generated"
        )
        self.vehicle_id.configure(state="disabled")

        # Editable when registering a new vehicle
        self.registration = self.create_field(
            fields,
            "Registration Number",
            1
        )

        self.model = self.create_field(
            fields,
            "Vehicle Model",
            2
        )

        self.vehicle_type = self.create_field(
            fields,
            "Vehicle Type",
            3
        )

        self.daily_rate = self.create_field(
            fields,
            "Daily Rental Price (LKR)",
            0,
            row=1
        )

        # Action buttons
        actions = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        actions.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkButton(
            actions,
            text="Register Vehicle",
            width=145,
            height=38,
            corner_radius=8,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.register_vehicle
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Update Vehicle",
            width=135,
            height=38,
            corner_radius=8,
            fg_color="#0F766E",
            hover_color="#115E59",
            command=self.update_vehicle
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            actions,
            text="Delete Vehicle",
            width=130,
            height=38,
            corner_radius=8,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_vehicle
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Clear Fields",
            width=110,
            height=38,
            corner_radius=8,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            command=self.clear_fields
        ).pack(side="left", padx=8)

        # Inventory panel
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
            text="Vehicle Inventory",
            font=("Arial", 17, "bold"),
            text_color="#17243A"
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            top,
            text="0 vehicles",
            font=("Arial", 11),
            text_color="#64748B"
        )
        self.count_label.pack(side="right")

        # Search and filters
        controls = ctk.CTkFrame(
            directory,
            fg_color="transparent"
        )
        controls.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 12)
        )

        self.search_entry = ctk.CTkEntry(
            controls,
            height=38,
            placeholder_text="Search registration number or vehicle model..."
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self.search_vehicles
        )

        self.filter_menu = ctk.CTkOptionMenu(
            controls,
            values=["All Vehicles", "Available", "Rented"],
            width=145,
            height=38,
            command=self.apply_filter
        )
        self.filter_menu.pack(side="left", padx=10)

        ctk.CTkButton(
            controls,
            text="Refresh",
            width=90,
            height=38,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            command=self.reset_filters
        ).pack(side="left")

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
            (0, 1, 2, 3, 4, 5),
            weight=1
        )

        headers = [
            "VEHICLE ID",
            "REGISTRATION",
            "VEHICLE MODEL",
            "TYPE",
            "DAILY RATE (LKR)",
            "STATUS"
        ]

        for column, title in enumerate(headers):
            ctk.CTkLabel(
                self.table,
                text=title,
                font=("Arial", 10, "bold"),
                text_color="#475569",
                fg_color="#F1F5F9",
                corner_radius=5,
                anchor="w"
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=3,
                pady=5,
                ipady=10
            )

    def create_field(
        self,
        parent,
        label,
        column,
        row=0,
        placeholder=None
    ):

        container = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        container.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=7,
            pady=5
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
            placeholder_text=(
                placeholder
                if placeholder is not None
                else f"Enter {label.lower()}"
            )
        )
        entry.pack(fill="x")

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
            messagebox.showerror(
                "Validation Error",
                "All vehicle fields are required."
            )
            return False

        try:
            rate = float(daily_rate)

            if rate <= 0:
                raise ValueError

        except (TypeError, ValueError):
            messagebox.showerror(
                "Validation Error",
                "Enter a valid daily rental price greater than zero."
            )
            return False

        existing_vehicles = self.controller.search_vehicles(registration)

        for existing_vehicle in existing_vehicles:

            existing_registration = str(
                existing_vehicle.get("registration_number", "")
            ).strip().upper()

            if existing_registration != registration.upper():
                continue

            if (
                exclude_registration is not None
                and existing_registration == exclude_registration.upper()
            ):
                continue

            messagebox.showerror(
                "Validation Error",
                "A vehicle with this registration number already exists."
            )
            return False

        return True

    def register_vehicle(self):

        vehicle = {
            "registration_number": self.registration.get().strip().upper(),
            "vehicle_model": self.model.get().strip(),
            "vehicle_type": self.vehicle_type.get().strip(),
            "daily_rate": self.daily_rate.get().strip()
        }

        # Validate fields before confirmation
        if not self.validate_vehicle_fields(vehicle):
            return

        # Confirmation after successful validation
        confirm = messagebox.askyesno(
            "Confirm Registration",
            "Are you sure you want to register this vehicle?"
        )

        if not confirm:
            return

        try:
            created_vehicle = self.controller.register_vehicle(vehicle)

            generated_id = created_vehicle.get("vehicle_id", "")

            messagebox.showinfo(
                "Registration Successful",
                f"Vehicle registered successfully.\n\n"
                f"Generated Vehicle ID: {generated_id}"
            )

            self.clear_fields()
            self.reset_filters()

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

    def select_vehicle(self, vehicle):

        self.selected_registration = vehicle.get(
            "registration_number"
        )

        self.set_entry(
            self.vehicle_id,
            vehicle.get("vehicle_id", ""),
            disabled=True
        )

        self.set_entry(
            self.registration,
            vehicle.get("registration_number", ""),
            disabled=False
        )

        self.set_entry(
            self.model,
            vehicle.get("vehicle_model", "")
        )

        self.set_entry(
            self.vehicle_type,
            vehicle.get("vehicle_type", "")
        )

        self.set_entry(
            self.daily_rate,
            vehicle.get("daily_rate", "")
        )

        # Refresh the current filtered results to highlight the row.
        self.display_vehicles(
            self.get_filtered_vehicles()
        )

    def update_vehicle(self):

        if not self.selected_registration:
            messagebox.showwarning(
                "No Vehicle Selected",
                "Please click a vehicle row in the inventory first."
            )
            return

        vehicle_data = {
            "registration_number": self.registration.get().strip().upper(),
            "vehicle_model": self.model.get().strip(),
            "vehicle_type": self.vehicle_type.get().strip(),
            "daily_rate": self.daily_rate.get().strip()
        }

        # Check whether the selected vehicle is rented
        selected_vehicle = self.controller.get_all_vehicles()

        for vehicle in selected_vehicle:
            if (
                vehicle.get("registration_number", "").upper()
                == self.selected_registration.upper()
                and vehicle.get("status") == "Rented"
            ):
                messagebox.showerror(
                    "Update Error",
                    "A rented vehicle cannot be updated."
                )
                return

        # Validate fields before confirmation
        if not self.validate_vehicle_fields(
            vehicle_data,
            exclude_registration=self.selected_registration
        ):
            return

        # Confirmation after successful validation
        confirm = messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to update vehicle "
            f"{self.selected_registration}?"
        )

        if not confirm:
            return

        try:
            self.controller.update_vehicle(
                self.selected_registration,
                vehicle_data
            )

            messagebox.showinfo(
                "Update Successful",
                "Vehicle details updated successfully."
            )

            self.clear_fields()
            self.display_vehicles(self.get_filtered_vehicles())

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

    def delete_vehicle(self):

        if not self.selected_registration:
            messagebox.showwarning(
                "No Vehicle Selected",
                "Please click a vehicle row in the inventory first."
            )
            return

        # Check whether the vehicle can be deleted
        for vehicle in self.controller.get_all_vehicles():

            if (
                vehicle.get("registration_number", "").upper()
                == self.selected_registration.upper()
                and vehicle.get("status") == "Rented"
            ):
                messagebox.showerror(
                    "Deletion Error",
                    "A rented vehicle cannot be deleted."
                )
                return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete vehicle "
            f"{self.selected_registration}?"
        )

        if not confirm:
            return

        try:
            self.controller.delete_vehicle(
                self.selected_registration
            )

            messagebox.showinfo(
                "Deletion Successful",
                "Vehicle deleted successfully."
            )

            self.clear_fields()
            self.display_vehicles(self.get_filtered_vehicles())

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

        self.selected_registration = None

        # Clear ID and restore the Auto-generated placeholder.
        self.set_entry(
            self.vehicle_id,
            "",
            disabled=True
        )

        # Make registration editable for a new vehicle.
        self.set_entry(
            self.registration,
            "",
            disabled=False
        )

        self.set_entry(self.model, "")
        self.set_entry(self.vehicle_type, "")
        self.set_entry(self.daily_rate, "")

        # Remove the selected-row highlight.
        if hasattr(self, "table"):
            self.display_vehicles(self.get_filtered_vehicles())

    def clear_table(self):

        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    def display_vehicles(self, vehicles):

        self.clear_table()

        self.count_label.configure(
            text=f"{len(vehicles)} vehicles"
        )

        if not vehicles:
            ctk.CTkLabel(
                self.table,
                text="No matching vehicles found.",
                font=("Arial", 13),
                text_color="#94A3B8"
            ).grid(
                row=1,
                column=0,
                columnspan=6,
                pady=35
            )
            return

        for row_index, vehicle in enumerate(vehicles, start=1):

            registration = vehicle.get("registration_number", "")
            status = vehicle.get("status", "Available")

            row_color = (
                "#DBEAFE"
                if registration == self.selected_registration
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
                columnspan=6,
                sticky="ew",
                padx=3,
                pady=2
            )

            row_frame.grid_columnconfigure(
                (0, 1, 2, 3, 4, 5),
                weight=1
            )

            values = [
                vehicle.get("vehicle_id", ""),
                registration,
                vehicle.get("vehicle_model", ""),
                vehicle.get("vehicle_type", ""),
                f'{float(vehicle.get("daily_rate", 0)):,.2f}',
                status
            ]

            def select_row(event, item=vehicle):
                self.select_vehicle(item)

            row_frame.bind("<Button-1>", select_row)
            row_frame.configure(cursor="hand2")

            for column, value in enumerate(values):

                if column == 5:
                    text_color = (
                        "#059669"
                        if status == "Available"
                        else "#D97706"
                    )
                else:
                    text_color = "#334155"

                cell = ctk.CTkLabel(
                    row_frame,
                    text=str(value),
                    font=("Arial", 11),
                    text_color=text_color,
                    fg_color=row_color,
                    anchor="w",
                    height=42,
                    cursor="hand2"
                )
                cell.grid(
                    row=0,
                    column=column,
                    sticky="ew",
                    padx=8,
                    pady=2
                )

                cell.bind("<Button-1>", select_row)

    def get_filtered_vehicles(self):

        keyword = self.search_entry.get().strip()
        filter_value = self.filter_menu.get()

        vehicles = self.controller.search_vehicles(keyword)

        if filter_value == "Available":
            vehicles = [
                vehicle for vehicle in vehicles
                if vehicle.get("status") == "Available"
            ]

        elif filter_value == "Rented":
            vehicles = [
                vehicle for vehicle in vehicles
                if vehicle.get("status") == "Rented"
            ]

        return vehicles

    def search_vehicles(self, event=None):

        self.display_vehicles(
            self.get_filtered_vehicles()
        )

    def apply_filter(self, value):

        self.display_vehicles(
            self.get_filtered_vehicles()
        )

    def load_vehicles(self):

        self.display_vehicles(
            self.controller.get_all_vehicles()
        )

    def reset_filters(self):

        self.search_entry.delete(0, "end")
        self.filter_menu.set("All Vehicles")
        self.load_vehicles()
