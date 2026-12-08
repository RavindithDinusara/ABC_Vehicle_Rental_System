
import customtkinter as ctk
from tkinter import messagebox


class SettingsView:

    def __init__(self, parent, settings_controller):
        self.parent = parent
        self.settings_controller = settings_controller

        self.create_interface()
        self.load_settings()

    def create_interface(self):
        self.parent.grid_columnconfigure(0, weight=1)

        heading = ctk.CTkLabel(
            self.parent,
            text="System Settings",
            font=ctk.CTkFont(size=25, weight="bold")
        )
        heading.grid(
            row=0, column=0,
            sticky="w", padx=25, pady=(25, 5)
        )

        subtitle = ctk.CTkLabel(
            self.parent,
            text="Configure rental charges and system preferences.",
            text_color="gray"
        )
        subtitle.grid(
            row=1, column=0,
            sticky="w", padx=25, pady=(0, 20)
        )

        panel = ctk.CTkFrame(
            self.parent,
            corner_radius=12
        )
        panel.grid(
            row=2, column=0,
            sticky="nw", padx=25, pady=10
        )
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="Rental Fee Configuration",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(
            row=0, column=0,
            sticky="w", padx=22, pady=(20, 8)
        )

        ctk.CTkLabel(
            panel,
            text="Late Return Fee (LKR per day)",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(
            row=1, column=0,
            sticky="w", padx=22, pady=(15, 5)
        )

        self.late_fee_entry = ctk.CTkEntry(
            panel,
            width=300,
            height=40,
            placeholder_text="Enter late fee per day"
        )
        self.late_fee_entry.grid(
            row=2, column=0,
            sticky="w", padx=22, pady=5
        )

        ctk.CTkLabel(
            panel,
            text="This amount is charged for each day a vehicle is returned late.",
            text_color="gray",
            wraplength=450,
            justify="left"
        ).grid(
            row=3, column=0,
            sticky="w", padx=22, pady=(5, 15)
        )

        self.save_button = ctk.CTkButton(
            panel,
            text="Save Settings",
            width=160,
            height=40,
            command=self.save_settings
        )
        self.save_button.grid(
            row=4, column=0,
            sticky="w", padx=22, pady=(5, 20)
        )

        info_panel = ctk.CTkFrame(
            self.parent,
            corner_radius=12,
            fg_color=("gray90", "gray17")
        )
        info_panel.grid(
            row=3, column=0,
            sticky="ew", padx=25, pady=15
        )

        ctk.CTkLabel(
            info_panel,
            text="How the late fee works",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            info_panel,
            text=(
                "Late Fee = Number of Late Days × Late Fee Per Day\n"
                "Total Amount = Original Rental Fee + Late Fee"
            ),
            justify="left",
            text_color="gray"
        ).pack(anchor="w", padx=20, pady=(5, 15))

    def load_settings(self):
        try:
            current_fee = self.settings_controller.get_late_fee()

            self.late_fee_entry.delete(0, "end")
            self.late_fee_entry.insert(0, str(current_fee))

        except Exception as error:
            messagebox.showerror(
                "Settings Error",
                f"Unable to load settings:\n{error}"
            )

    def save_settings(self):
        amount = self.late_fee_entry.get().strip()

        try:
            saved_amount = self.settings_controller.update_late_fee(amount)

            messagebox.showinfo(
                "Settings Saved",
                f"Late return fee updated successfully.\n\n"
                f"New late fee: LKR {saved_amount:,.2f} per day"
            )

            self.load_settings()

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Invalid Setting",
                str(error)
            )
