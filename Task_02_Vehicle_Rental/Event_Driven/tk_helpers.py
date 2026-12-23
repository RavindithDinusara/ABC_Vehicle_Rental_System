# Every page imports from here so styling stays consistent.
import tkinter as tk
import math
from datetime import date, datetime
from tkinter import ttk
from tkcalendar import DateEntry
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# COLORS
BG_MAIN = "#F4F6FA"
BG_WHITE = "#FFFFFF"
BG_SIDEBAR = "#17243A"
BG_SIDEBAR_HOVER = "#293C58"
BG_SIDEBAR_ACTIVE = "#2864D7"
BG_HOVER = "#F1F5F9"
BG_ROW_SELECTED = "#DBEAFE"
BG_DISABLED = "#F1F5F9"
BG_HEADER_ROW = "#F1F5F9"

FG_DARK = "#17243A"
FG_MEDIUM = "#475569"
FG_LIGHT = "#64748B"
FG_MUTED = "#94A3B8"
FG_WHITE = "#FFFFFF"
FG_SIDEBAR = "#D8E1EF"
FG_SIDEBAR_MUTED = "#8092AA"
FG_SIDEBAR_SUB = "#A9B9CE"

BTN_BLUE = "#2563EB"
BTN_BLUE_HOVER = "#1D4ED8"
BTN_TEAL = "#0F766E"
BTN_TEAL_HOVER = "#115E59"
BTN_RED = "#DC2626"
BTN_RED_HOVER = "#B91C1C"
BTN_GREEN = "#16834A"
BTN_GREEN_HOVER = "#116638"
BTN_GRAY = "#64748B"
BTN_GRAY_HOVER = "#475569"
BTN_LIGHT = "#E2E8F0"
BTN_LIGHT_HOVER = "#CBD5E1"

STATUS_AVAILABLE = "#059669"
STATUS_RENTED = "#D97706"

# Summary-card backgrounds (Income page)
CARD_BLUE = "#E8F1FF"
CARD_GREEN = "#E8F7EF"
CARD_ORANGE = "#FFF4E5"
CARD_PURPLE = "#F0EBFF"

# FONTS
FONT_BRAND = ("Segoe UI", 24, "bold")
FONT_BRAND_SUB = ("Segoe UI", 10, "bold")
FONT_HEADER = ("Segoe UI", 16, "bold")
FONT_TITLE = ("Segoe UI", 13, "bold")
FONT_SUBTITLE = ("Segoe UI", 12, "bold")
FONT_CARD_VALUE = ("Segoe UI", 22, "bold")
FONT_LARGE_VALUE = ("Segoe UI", 14, "bold")
FONT_BODY = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_SMALL = ("Segoe UI", 8)
FONT_SMALL_BOLD = ("Segoe UI", 8, "bold")


# TTK STYLES
def setup_styles():
    # Configure shared ttk styles once from Window.__init__.
    style = ttk.Style()
    style.configure("Treeview", rowheight=26, font=FONT_BODY)
    style.configure("Treeview.Heading", font=FONT_BOLD)
    style.configure("Income.Treeview", rowheight=28, font=FONT_BODY)
    style.configure(
        "Income.Treeview.Heading",
        font=FONT_BOLD,
        background="#E8EEF7"
    )
    return style


# WIDGET CLASSES

class HoverButton(tk.Button):
    # A tk.Button that changes background on hover.

    def __init__(self, parent, hover_color=None, normal_color=None, **kwargs):
        if normal_color is None:
            normal_color = kwargs.get("bg", BG_WHITE)
        if hover_color is None:
            hover_color = normal_color

        kwargs.setdefault("bd", 0)
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("activebackground", hover_color)
        kwargs.setdefault("activeforeground", kwargs.get("fg", "black"))
        kwargs.setdefault("cursor", "hand2")

        super().__init__(parent, **kwargs)

        self._hover_color = hover_color
        self._normal_color = normal_color

        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")

    def _on_enter(self, event):
        if str(self.cget("state")) != "disabled":
            self.configure(bg=self._hover_color)

    def _on_leave(self, event):
        if str(self.cget("state")) != "disabled":
            self.configure(bg=self._normal_color)


class PlaceholderEntry(tk.Entry):
    # A tk.Entry that displays a placeholder until the user enters text.

    def __init__(self, parent, placeholder="", placeholder_color=FG_MUTED, **kwargs):
        self._placeholder = placeholder
        self._placeholder_color = placeholder_color
        self._default_fg = kwargs.get("fg", FG_DARK)
        self._showing_placeholder = False

        kwargs.setdefault("relief", "solid")
        kwargs.setdefault("bd", 1)

        super().__init__(parent, **kwargs)

        if placeholder:
            self._show_placeholder()
            self.bind("<FocusIn>", self._on_focus_in, add="+")
            self.bind("<FocusOut>", self._on_focus_out, add="+")

    def _show_placeholder(self):
        if super().get():
            return

        was_disabled = str(self.cget("state")) == "disabled"

        if was_disabled:
            self.configure(state="normal")

        self._showing_placeholder = True
        self.configure(fg=self._placeholder_color)
        super().insert(0, self._placeholder)

        if was_disabled:
            self.configure(state="disabled")

    def _on_focus_in(self, event):
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            super().delete(0, "end")

    def _on_focus_out(self, event):
        if not super().get():
            self._show_placeholder()

    def get(self):
        if self._showing_placeholder:
            return ""
        return super().get()

    def delete(self, first, last=None):
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            return super().delete(0, "end")

        if last is None:
            return super().delete(first)

        return super().delete(first, last)

    def insert(self, index, string):
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            super().delete(0, "end")

        return super().insert(index, string)


class ScrollableFrame(tk.Frame):
    # A frame whose content is displayed inside a vertical canvas.

    def __init__(self, parent, bg=BG_WHITE, height=None, **kwargs):
        self._outer = tk.Frame(
            parent,
            bg=bg,
            bd=0,
            highlightthickness=0
        )

        self._canvas = tk.Canvas(
            self._outer,
            bg=bg,
            bd=0,
            highlightthickness=0
        )

        if height is not None:
            self._canvas.configure(height=height)

        self._vsb = ttk.Scrollbar(
            self._outer,
            orient="vertical",
            command=self._canvas.yview
        )

        self._canvas.configure(yscrollcommand=self._vsb.set)

        self._vsb.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        super().__init__(
            self._canvas,
            bg=bg,
            bd=0,
            highlightthickness=0,
            **kwargs
        )

        self._win = self._canvas.create_window(
            (0, 0),
            window=self,
            anchor="nw"
        )

        self.bind("<Configure>", self._on_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._canvas.bind("<Enter>", self._bind_wheel)
        self._canvas.bind("<Leave>", self._unbind_wheel)

    def _on_configure(self, event):
        self._canvas.configure(
            scrollregion=self._canvas.bbox("all")
        )

    def _on_canvas_configure(self, event):
        self._canvas.itemconfig(self._win, width=event.width)

    def _bind_wheel(self, event):
        self._canvas.bind_all("<MouseWheel>", self._on_wheel)
        self._canvas.bind_all("<Button-4>", self._on_wheel_linux)
        self._canvas.bind_all("<Button-5>", self._on_wheel_linux)

    def _unbind_wheel(self, event):
        self._canvas.unbind_all("<MouseWheel>")
        self._canvas.unbind_all("<Button-4>")
        self._canvas.unbind_all("<Button-5>")

    def _on_wheel(self, event):
        self._canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    def _on_wheel_linux(self, event):
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")

    # Forward geometry methods to the outer frame used for scrolling.

    def grid(self, **kwargs):
        self._outer.grid(**kwargs)

    def pack(self, **kwargs):
        self._outer.pack(**kwargs)

    def grid_forget(self):
        self._outer.grid_forget()

    def pack_forget(self):
        self._outer.pack_forget()

    def grid_info(self):
        return self._outer.grid_info()

    def pack_info(self):
        return self._outer.pack_info()


# WIDGET FACTORIES

def blue_button(parent, text, command, width=16):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_BLUE,
        hover_color=BTN_BLUE_HOVER,
        fg=FG_WHITE,
        font=FONT_BODY,
        command=command
    )


def teal_button(parent, text, command, width=16):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_TEAL,
        hover_color=BTN_TEAL_HOVER,
        fg=FG_WHITE,
        font=FONT_BODY,
        command=command
    )


def red_button(parent, text, command, width=14):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_RED,
        hover_color=BTN_RED_HOVER,
        fg=FG_WHITE,
        font=FONT_BODY,
        command=command
    )


def green_button(parent, text, command, width=20):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_GREEN,
        hover_color=BTN_GREEN_HOVER,
        fg=FG_WHITE,
        font=FONT_BOLD,
        command=command
    )


def light_button(parent, text, command, width=10):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_LIGHT,
        hover_color=BTN_LIGHT_HOVER,
        fg=FG_MEDIUM,
        font=FONT_BODY,
        command=command
    )


def gray_button(parent, text, command, width=10):
    return HoverButton(
        parent,
        text=text,
        width=width,
        bg=BTN_GRAY,
        hover_color=BTN_GRAY_HOVER,
        fg=FG_WHITE,
        font=FONT_BODY,
        command=command
    )


def section_title(parent, text):
    lbl = tk.Label(
        parent,
        text=text,
        font=FONT_TITLE,
        fg=FG_DARK,
        bg=BG_WHITE,
        anchor="w"
    )

    lbl.pack(fill="x", padx=18, pady=(14, 8))
    return lbl


def form_field(parent, label_text, placeholder="", side="left"):
    container = tk.Frame(parent, bg=BG_WHITE)

    tk.Label(
        container,
        text=label_text,
        font=FONT_BOLD,
        fg=FG_MEDIUM,
        bg=BG_WHITE,
        anchor="w"
    ).pack(fill="x", pady=(0, 4))

    entry = PlaceholderEntry(
        container,
        font=FONT_BODY,
        placeholder=placeholder or f"Enter {label_text.lower()}"
    )

    entry.pack(fill="x", ipady=5)
    container.pack(side=side, fill="x", expand=True, padx=6)

    return entry


def plain_field(parent, label_text, default_value="", side="left"):
    container = tk.Frame(parent, bg=BG_WHITE)

    tk.Label(
        container,
        text=label_text,
        font=FONT_BOLD,
        fg=FG_MEDIUM,
        bg=BG_WHITE,
        anchor="w"
    ).pack(fill="x", pady=(0, 4))

    entry = tk.Entry(
        container,
        font=FONT_BODY,
        relief="solid",
        bd=1
    )

    entry.pack(fill="x", ipady=5)

    if default_value:
        entry.insert(0, default_value)

    container.pack(side=side, fill="x", expand=True, padx=6)

    return entry


def table_header(parent, titles):
    row = tk.Frame(parent, bg=BG_HEADER_ROW)
    row.pack(fill="x", padx=3, pady=4)

    for title in titles:
        tk.Label(
            row,
            text=title,
            font=FONT_SMALL_BOLD,
            fg=FG_MEDIUM,
            bg=BG_HEADER_ROW,
            anchor="w"
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=8,
            pady=6
        )

    return row


def clear_children(widget):
    for child in widget.winfo_children():
        child.destroy()


# CUSTOMER PAGE UI FACTORIES

def build_customer_page(parent, register_command, update_command,
                        delete_command, clear_command,
                        search_command, show_all_command):

    form = tk.Frame(parent, bg=BG_WHITE)
    form.pack(fill="x", pady=(0, 16))

    section_title(form, "Customer Information")

    fields = tk.Frame(form, bg=BG_WHITE)
    fields.pack(fill="x", padx=12, pady=(0, 10))

    id_box = tk.Frame(fields, bg=BG_WHITE)
    id_box.pack(side="left", fill="x", expand=True, padx=6)

    tk.Label(
        id_box,
        text="Customer ID",
        font=FONT_BOLD,
        fg=FG_MEDIUM,
        bg=BG_WHITE,
        anchor="w"
    ).pack(fill="x", pady=(0, 4))

    id_label = tk.Label(
        id_box,
        text="Automatically generated",
        bg=BG_DISABLED,
        fg=FG_LIGHT,
        anchor="w",
        font=FONT_BODY
    )

    id_label.pack(fill="x", ipady=6)

    name_entry = form_field(fields, "Customer Name")
    phone_entry = form_field(fields, "Phone Number")

    actions = tk.Frame(form, bg=BG_WHITE)
    actions.pack(fill="x", padx=18, pady=(0, 16))

    blue_button(
        actions, "Register Customer", register_command, 16
    ).pack(side="left", ipady=5)

    teal_button(
        actions, "Update Customer", update_command, 15
    ).pack(side="left", padx=8, ipady=5)

    red_button(
        actions, "Delete Customer", delete_command, 14
    ).pack(side="left", ipady=5)

    light_button(
        actions, "Clear", clear_command, 9
    ).pack(side="left", padx=8, ipady=5)

    directory = tk.Frame(parent, bg=BG_WHITE)
    directory.pack(fill="both", expand=True)

    top = tk.Frame(directory, bg=BG_WHITE)
    top.pack(fill="x", padx=18, pady=(16, 10))

    tk.Label(
        top, text="All Customers",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(side="left")

    count_label = tk.Label(
        top, text="0 customers",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE
    )
    count_label.pack(side="right")

    search_row = tk.Frame(directory, bg=BG_WHITE)
    search_row.pack(fill="x", padx=18, pady=(0, 10))

    search_entry = PlaceholderEntry(
        search_row, font=FONT_BODY,
        placeholder="Search by customer ID, name or phone..."
    )
    search_entry.pack(side="left", fill="x", expand=True, ipady=5)
    search_entry.bind("<KeyRelease>", search_command)

    light_button(
        search_row, "Show All", show_all_command, 10
    ).pack(side="left", padx=(10, 0), ipady=5)

    table_wrapper = tk.Frame(directory, bg=BG_WHITE)
    table_wrapper.pack(
        fill="both", expand=True, padx=14, pady=(0, 14)
    )

    table_header(
        table_wrapper,
        ["CUSTOMER ID", "CUSTOMER NAME", "PHONE NUMBER"]
    )

    rows_frame = ScrollableFrame(table_wrapper, bg=BG_WHITE)
    rows_frame.pack(fill="both", expand=True)

    return {
        "id_label": id_label,
        "name_entry": name_entry,
        "phone_entry": phone_entry,
        "count_label": count_label,
        "search_entry": search_entry,
        "rows_frame": rows_frame
    }


def display_customer_rows(rows_frame, customers, selected_id, on_select):
    clear_children(rows_frame)

    if not customers:
        tk.Label(
            rows_frame, text="No customer records found.",
            font=FONT_BODY, fg=FG_MUTED, bg=BG_WHITE
        ).pack(pady=30)
        return

    for customer in customers:
        cid = customer.get("customer_id", "")
        bg = BG_ROW_SELECTED if cid == selected_id else BG_WHITE

        row = tk.Frame(rows_frame, bg=bg, cursor="hand2")
        row.pack(fill="x", padx=3, pady=2)

        values = [
            cid,
            customer.get("customer_name", ""),
            customer.get("phone", "")
        ]

        for value in values:
            cell = tk.Label(
                row, text=str(value), font=FONT_BODY,
                fg=FG_MEDIUM, bg=bg, anchor="w", cursor="hand2"
            )
            cell.pack(side="left", fill="x", expand=True, padx=10, pady=8)
            cell.bind(
                "<Button-1>",
                lambda event, record=customer: on_select(record)
            )

        row.bind(
            "<Button-1>",
            lambda event, record=customer: on_select(record)
        )


def set_customer_id_display(label, customer_id=None):
    if customer_id:
        label.configure(text=customer_id, fg=FG_DARK)
    else:
        label.configure(
            text="Automatically generated",
            fg=FG_LIGHT
        )


# VEHICLE PAGE UI FACTORIES

def build_vehicle_page(parent, register_command, update_command,
                       delete_command, clear_command,
                       search_command, filter_command,
                       refresh_command):

    form = tk.Frame(parent, bg=BG_WHITE)
    form.pack(fill="x", pady=(0, 16))

    section_title(form, "Vehicle Details")

    fields = tk.Frame(form, bg=BG_WHITE)
    fields.pack(fill="x", padx=12, pady=(0, 10))

    id_box = tk.Frame(fields, bg=BG_WHITE)
    id_box.pack(side="left", fill="x", expand=True, padx=6)

    tk.Label(
        id_box, text="Vehicle ID",
        font=FONT_BOLD, fg=FG_MEDIUM, bg=BG_WHITE, anchor="w"
    ).pack(fill="x", pady=(0, 4))

    id_label = tk.Label(
        id_box, text="Auto-generated",
        bg=BG_DISABLED, fg=FG_LIGHT,
        anchor="w", font=FONT_BODY
    )
    id_label.pack(fill="x", ipady=6)

    reg_entry = form_field(fields, "Registration Number")
    model_entry = form_field(fields, "Vehicle Model")
    type_entry = form_field(fields, "Vehicle Type")

    rate_row = tk.Frame(form, bg=BG_WHITE)
    rate_row.pack(fill="x", padx=12, pady=(0, 10))

    rate_entry = form_field(
        rate_row, "Daily Rental Price (LKR)"
    )

    actions = tk.Frame(form, bg=BG_WHITE)
    actions.pack(fill="x", padx=18, pady=(0, 16))

    blue_button(
        actions, "Register Vehicle", register_command, 16
    ).pack(side="left", ipady=5)

    teal_button(
        actions, "Update Vehicle", update_command, 15
    ).pack(side="left", padx=8, ipady=5)

    red_button(
        actions, "Delete Vehicle", delete_command, 14
    ).pack(side="left", ipady=5)

    light_button(
        actions, "Clear", clear_command, 9
    ).pack(side="left", padx=8, ipady=5)

    directory = tk.Frame(parent, bg=BG_WHITE)
    directory.pack(fill="both", expand=True)

    top = tk.Frame(directory, bg=BG_WHITE)
    top.pack(fill="x", padx=18, pady=(16, 10))

    tk.Label(
        top, text="Vehicle Inventory",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(side="left")

    count_label = tk.Label(
        top, text="0 vehicles",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE
    )
    count_label.pack(side="right")

    search_row = tk.Frame(directory, bg=BG_WHITE)
    search_row.pack(fill="x", padx=18, pady=(0, 10))

    search_entry = PlaceholderEntry(
        search_row, font=FONT_BODY,
        placeholder="Search registration or model..."
    )
    search_entry.pack(side="left", fill="x", expand=True, ipady=5)
    search_entry.bind("<KeyRelease>", search_command)

    filter_menu = ttk.Combobox(
        search_row,
        values=["All Vehicles", "Available", "Rented"],
        state="readonly",
        width=14,
        font=FONT_BODY
    )
    filter_menu.set("All Vehicles")
    filter_menu.pack(side="left", padx=10)
    filter_menu.bind("<<ComboboxSelected>>", filter_command)

    light_button(
        search_row, "Refresh", refresh_command, 10
    ).pack(side="left", ipady=5)

    table_wrapper = tk.Frame(directory, bg=BG_WHITE)
    table_wrapper.pack(
        fill="both", expand=True, padx=14, pady=(0, 14)
    )

    table_header(
        table_wrapper,
        [
            "VEHICLE ID", "REGISTRATION", "MODEL",
            "TYPE", "DAILY RATE", "STATUS"
        ]
    )

    rows_frame = ScrollableFrame(table_wrapper, bg=BG_WHITE)
    rows_frame.pack(fill="both", expand=True)

    return {
        "id_label": id_label,
        "reg_entry": reg_entry,
        "model_entry": model_entry,
        "type_entry": type_entry,
        "rate_entry": rate_entry,
        "count_label": count_label,
        "search_entry": search_entry,
        "filter_menu": filter_menu,
        "rows_frame": rows_frame
    }


def display_vehicle_rows(rows_frame, vehicles,
                         selected_registration, on_select):
    clear_children(rows_frame)

    if not vehicles:
        tk.Label(
            rows_frame, text="No matching vehicles found.",
            font=FONT_BODY, fg=FG_MUTED, bg=BG_WHITE
        ).pack(pady=30)
        return

    for vehicle in vehicles:
        reg = vehicle.get("registration_number", "")
        status = vehicle.get("status", "Available")
        bg = (
            BG_ROW_SELECTED
            if reg == selected_registration
            else BG_WHITE
        )

        row = tk.Frame(rows_frame, bg=bg, cursor="hand2")
        row.pack(fill="x", padx=3, pady=2)

        try:
            daily_rate = float(vehicle.get("daily_rate", 0))
            if not math.isfinite(daily_rate):
                raise ValueError
            rate_text = f"{daily_rate:,.2f}"
        except (TypeError, ValueError):
            rate_text = "Invalid rate"

        values = [
            vehicle.get("vehicle_id", ""),
            reg,
            vehicle.get("vehicle_model", ""),
            vehicle.get("vehicle_type", ""),
            rate_text,
            status
        ]

        for i, value in enumerate(values):
            if i == 5 and status == "Available":
                fg = STATUS_AVAILABLE
            elif i == 5 and status == "Rented":
                fg = STATUS_RENTED
            else:
                fg = FG_MEDIUM

            cell = tk.Label(
                row, text=str(value), font=FONT_BODY,
                fg=fg, bg=bg, anchor="w", cursor="hand2"
            )
            cell.pack(side="left", fill="x", expand=True, padx=8, pady=8)
            cell.bind(
                "<Button-1>",
                lambda event, record=vehicle: on_select(record)
            )

        row.bind(
            "<Button-1>",
            lambda event, record=vehicle: on_select(record)
        )


def set_vehicle_id_display(label, vehicle_id=None):
    if vehicle_id:
        label.configure(text=vehicle_id, fg=FG_DARK)
    else:
        label.configure(text="Auto-generated", fg=FG_LIGHT)


# RENTAL PAGE UI FACTORIES

def build_rental_page(parent, customer_search_command, vehicle_search_command,
                      create_command, clear_command):

    selection = tk.Frame(parent, bg=BG_MAIN)
    selection.pack(fill="x", pady=(0, 12))

    customer_panel = tk.Frame(selection, bg=BG_WHITE)
    customer_panel.pack(
        side="left", fill="both", expand=True, padx=(0, 6)
    )

    tk.Label(
        customer_panel, text="1. Select Customer",
        font=FONT_SUBTITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=14, pady=(12, 8))

    customer_search = PlaceholderEntry(
        customer_panel, font=FONT_BODY,
        placeholder="Search customer ID or name..."
    )
    customer_search.pack(fill="x", padx=14, ipady=5)
    customer_search.bind("<KeyRelease>", customer_search_command)

    customer_results = ScrollableFrame(
        customer_panel, bg=BG_WHITE, height=85
    )
    customer_results.pack(fill="x", padx=14, pady=8)

    customer_details = tk.Label(
        customer_panel, text="No customer selected.",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE,
        justify="left", anchor="w"
    )
    customer_details.pack(fill="x", padx=14, pady=(0, 12))

    vehicle_panel = tk.Frame(selection, bg=BG_WHITE)
    vehicle_panel.pack(
        side="left", fill="both", expand=True, padx=(6, 0)
    )

    tk.Label(
        vehicle_panel, text="2. Select Available Vehicle",
        font=FONT_SUBTITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=14, pady=(12, 8))

    vehicle_search = PlaceholderEntry(
        vehicle_panel, font=FONT_BODY,
        placeholder="Search registration or model..."
    )
    vehicle_search.pack(fill="x", padx=14, ipady=5)
    vehicle_search.bind("<KeyRelease>", vehicle_search_command)

    vehicle_results = ScrollableFrame(
        vehicle_panel, bg=BG_WHITE, height=85
    )
    vehicle_results.pack(fill="x", padx=14, pady=8)

    vehicle_details = tk.Label(
        vehicle_panel, text="No vehicle selected.",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE,
        justify="left", anchor="w"
    )
    vehicle_details.pack(fill="x", padx=14, pady=(0, 12))

    form = tk.Frame(parent, bg=BG_WHITE)
    form.pack(fill="x", pady=(0, 12))

    section_title(form, "3. Rental Schedule & Confirmation")

    fields = tk.Frame(form, bg=BG_WHITE)
    fields.pack(fill="x", padx=12, pady=(0, 8))

    rental_date = plain_field(
        fields, "Rental Date", date.today().isoformat()
    )
    expected_return = plain_field(
        fields, "Expected Return Date", date.today().isoformat()
    )

    actions = tk.Frame(form, bg=BG_WHITE)
    actions.pack(fill="x", padx=18, pady=(8, 14))

    blue_button(
        actions, "Confirm Rental", create_command, 16
    ).pack(side="left", ipady=6)

    light_button(
        actions, "Clear Selection", clear_command, 15
    ).pack(side="left", padx=10, ipady=6)

    records = tk.Frame(parent, bg=BG_WHITE)
    records.pack(fill="both", expand=True)

    top = tk.Frame(records, bg=BG_WHITE)
    top.pack(fill="x", padx=16, pady=(12, 6))

    tk.Label(
        top, text="Active Rental Records",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(side="left")

    rental_count = tk.Label(
        top, text="0 active rentals",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE
    )
    rental_count.pack(side="right")

    table_header(
        records,
        [
            "RENTAL ID", "CUSTOMER", "VEHICLE", "RENTAL DATE",
            "EXPECTED RETURN", "RENTAL FEE", "STATUS"
        ]
    )

    rows_frame = ScrollableFrame(
        records, bg=BG_WHITE, height=190
    )
    rows_frame.pack(
        fill="both", expand=True, padx=10, pady=(0, 10)
    )

    return {
        "customer_search": customer_search,
        "customer_results": customer_results,
        "customer_details": customer_details,
        "vehicle_search": vehicle_search,
        "vehicle_results": vehicle_results,
        "vehicle_details": vehicle_details,
        "rental_date": rental_date,
        "expected_return": expected_return,
        "rental_count": rental_count,
        "rows_frame": rows_frame
    }


def display_rental_search_results(results_frame, matches, on_select,
                                  customer=True):
    clear_children(results_frame)

    if customer:
        if not matches:
            tk.Label(
                results_frame, text="No matching customers found.",
                fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY
            ).pack(pady=8)
            return

        for item in matches[:20]:
            text = (
                f'{item.get("customer_id", "")}  |  '
                f'{item.get("customer_name", "")}  |  '
                f'{item.get("phone", "")}'
            )

            HoverButton(
                results_frame, text=text, anchor="w",
                justify="left", bg=BG_WHITE,
                hover_color=BG_HOVER, fg=FG_MEDIUM,
                font=FONT_BODY,
                command=lambda selected=item: on_select(selected)
            ).pack(fill="x", pady=2, ipady=3)

    else:
        if not matches:
            tk.Label(
                results_frame, text="No available vehicles found.",
                fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY
            ).pack(pady=8)
            return

        for item in matches[:20]:
            try:
                rate = float(item.get("daily_rate", 0))
                if not math.isfinite(rate):
                    raise ValueError
                rate_text = f"LKR {rate:,.2f}/day"
            except (TypeError, ValueError):
                rate_text = "Invalid daily rate"

            text = (
                f'{item.get("registration_number", "")}  |  '
                f'{item.get("vehicle_model", "")}  |  '
                f'{rate_text}'
            )

            HoverButton(
                results_frame, text=text, anchor="w",
                justify="left", bg=BG_WHITE,
                hover_color=BG_HOVER, fg=FG_MEDIUM,
                font=FONT_BODY,
                command=lambda selected=item: on_select(selected)
            ).pack(fill="x", pady=2, ipady=3)


def display_active_rental_rows(rows_frame, rentals):
    clear_children(rows_frame)

    if not rentals:
        tk.Label(
            rows_frame, text="No active rentals.",
            fg=FG_MUTED, bg=BG_WHITE, font=FONT_BODY
        ).pack(pady=20)
        return

    for rental in rentals:
        row = tk.Frame(rows_frame, bg=BG_WHITE)
        row.pack(fill="x", padx=3, pady=2)

        try:
            fee = float(rental.get("rental_fee", 0))
            fee_text = (
                f"{fee:,.2f}" if math.isfinite(fee) else "Invalid"
            )
        except (TypeError, ValueError):
            fee_text = "Invalid"

        values = [
            rental.get("rental_id", "-"),
            rental.get("customer_name", "-"),
            rental.get("registration_number", "-"),
            rental.get("rental_date", "-"),
            rental.get("expected_return_date", "-"),
            fee_text,
            rental.get("status", "-")
        ]

        for index, value in enumerate(values):
            fg = STATUS_RENTED if index == 6 else FG_MEDIUM

            tk.Label(
                row, text=str(value), font=FONT_BODY,
                fg=fg, bg=BG_WHITE, anchor="w"
            ).pack(
                side="left", fill="x", expand=True,
                padx=7, pady=8
            )


# RETURN PAGE UI FACTORIES

def build_return_page(parent, search_command, date_change_command,
                      process_command):

    top = tk.Frame(parent, bg=BG_MAIN)
    top.pack(fill="x", pady=8)

    search_panel = tk.Frame(top, bg=BG_WHITE)
    search_panel.pack(
        side="left", fill="both", expand=True, padx=(22, 7)
    )

    tk.Label(
        search_panel, text="Find an Active Rental",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=16, pady=(14, 8))

    search_entry = PlaceholderEntry(
        search_panel, font=FONT_BODY,
        placeholder="Search by registration, model or customer..."
    )
    search_entry.pack(fill="x", padx=16, pady=(0, 10), ipady=5)
    search_entry.bind("<KeyRelease>", search_command)

    tk.Label(
        search_panel, text="Matching active rentals",
        font=FONT_BOLD, fg=FG_MEDIUM, bg=BG_WHITE
    ).pack(anchor="w", padx=16, pady=(0, 4))

    search_results = ScrollableFrame(
        search_panel, bg=BG_WHITE, height=105
    )
    search_results.pack(fill="x", padx=16, pady=(0, 14))

    return_panel = tk.Frame(top, bg=BG_WHITE)
    return_panel.pack(
        side="left", fill="both", expand=True, padx=(7, 22)
    )

    tk.Label(
        return_panel, text="Return Details",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=16, pady=(14, 10))

    details_label = tk.Label(
        return_panel, text="Search and select an active rental.",
        justify="left", anchor="w",
        fg=FG_LIGHT, bg=BG_WHITE, font=FONT_BODY
    )
    details_label.pack(fill="x", padx=16, pady=6)

    date_row = tk.Frame(return_panel, bg=BG_WHITE)
    date_row.pack(fill="x", padx=16, pady=10)

    actual_return = plain_field(
        date_row, "Actual Return Date", date.today().isoformat()
    )
    actual_return.bind("<KeyRelease>", date_change_command)

    preview_label = tk.Label(
        return_panel,
        text="Fee preview appears after selecting a rental.",
        justify="left", anchor="w",
        font=FONT_LARGE_VALUE, fg=FG_DARK, bg=BG_WHITE
    )
    preview_label.pack(fill="x", padx=16, pady=6)

    process_button = blue_button(
        return_panel, "Process Vehicle Return",
        process_command, 20
    )
    process_button.configure(state="disabled")
    process_button.pack(
        anchor="w", padx=16, pady=(10, 16), ipady=6
    )

    records = tk.Frame(parent, bg=BG_WHITE)
    records.pack(fill="both", expand=True, padx=22, pady=8)

    tabs = ttk.Notebook(records)
    tabs.pack(fill="both", expand=True, padx=10, pady=10)

    active_tab = tk.Frame(tabs, bg=BG_WHITE)
    completed_tab = tk.Frame(tabs, bg=BG_WHITE)

    tabs.add(active_tab, text="Active Rentals")
    tabs.add(completed_tab, text="Completed Returns")

    active_table = build_return_table(
        active_tab,
        (
            "rental_id", "registration", "vehicle", "customer",
            "rental_date", "expected_date", "rental_fee"
        ),
        (
            "Rental ID", "Registration", "Vehicle", "Customer",
            "Rental Date", "Expected Return", "Rental Fee"
        )
    )

    completed_table = build_return_table(
        completed_tab,
        (
            "rental_id", "registration", "customer",
            "actual_date", "late_days", "late_fee", "total_fee"
        ),
        (
            "Rental ID", "Registration", "Customer",
            "Actual Return", "Late Days", "Late Fee", "Total Fee"
        )
    )

    return {
        "search_entry": search_entry,
        "search_results": search_results,
        "details_label": details_label,
        "actual_return": actual_return,
        "preview_label": preview_label,
        "process_button": process_button,
        "active_table": active_table,
        "completed_table": completed_table
    }


def build_return_table(parent, columns, headings):
    container = tk.Frame(parent, bg=BG_WHITE)
    container.pack(fill="both", expand=True, padx=5, pady=5)

    table = ttk.Treeview(
        container, columns=columns, show="headings", height=7
    )

    for column, heading in zip(columns, headings):
        table.heading(column, text=heading)
        table.column(
            column, width=115, minwidth=85, anchor="center"
        )

    vertical_scrollbar = ttk.Scrollbar(
        container, orient="vertical", command=table.yview
    )
    horizontal_scrollbar = ttk.Scrollbar(
        container, orient="horizontal", command=table.xview
    )

    table.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    table.pack(side="top", fill="both", expand=True)
    vertical_scrollbar.pack(side="right", fill="y")
    horizontal_scrollbar.pack(side="bottom", fill="x")

    return table


def display_return_search_results(results_frame, matches, on_select):
    clear_children(results_frame)

    if not matches:
        tk.Label(
            results_frame, text="No matching active rentals.",
            fg=FG_LIGHT, bg=BG_WHITE, font=FONT_BODY
        ).pack(pady=8)
        return

    for rental in matches:
        text = (
            f"{rental.get('registration_number', '')}  |  "
            f"{rental.get('vehicle_model', '')}  |  "
            f"{rental.get('customer_name', '')}  |  "
            f"Expected: {rental.get('expected_return_date', '')}"
        )

        HoverButton(
            results_frame, text=text, anchor="w",
            justify="left", bg=BG_WHITE,
            hover_color=BG_HOVER, fg=FG_DARK,
            font=FONT_BODY,
            command=lambda selected=rental: on_select(selected)
        ).pack(fill="x", padx=5, pady=2, ipady=3)


def display_active_return_records(table, rentals):
    for item in table.get_children():
        table.delete(item)

    for rental in rentals:
        try:
            fee = float(rental.get("rental_fee", 0))
            fee_text = (
                f"LKR {fee:,.2f}" if math.isfinite(fee) else "Invalid"
            )
        except (TypeError, ValueError):
            fee_text = "Invalid"

        table.insert(
            "", "end",
            values=(
                rental.get("rental_id", ""),
                rental.get("registration_number", ""),
                rental.get("vehicle_model", ""),
                rental.get("customer_name", ""),
                rental.get("rental_date", ""),
                rental.get("expected_return_date", ""),
                fee_text
            )
        )


def display_completed_return_records(table, rentals):
    for item in table.get_children():
        table.delete(item)

    for rental in rentals:
        try:
            late_fee = float(rental.get("late_fee", 0))
            late_fee_text = (
                f"LKR {late_fee:,.2f}"
                if math.isfinite(late_fee) else "Invalid"
            )
        except (TypeError, ValueError):
            late_fee_text = "Invalid"

        try:
            total_fee = float(rental.get("total_fee", 0))
            total_fee_text = (
                f"LKR {total_fee:,.2f}"
                if math.isfinite(total_fee) else "Invalid"
            )
        except (TypeError, ValueError):
            total_fee_text = "Invalid"

        table.insert(
            "", "end",
            values=(
                rental.get("rental_id", ""),
                rental.get("registration_number", ""),
                rental.get("customer_name", ""),
                rental.get("actual_return_date", ""),
                rental.get("late_days", 0),
                late_fee_text,
                total_fee_text
            )
        )


# INCOME PAGE UI FACTORIES

def build_income_page(parent, generate_command, reset_command,
                      pdf_command):

    filter_frame = tk.Frame(parent, bg=BG_WHITE)
    filter_frame.pack(fill="x", padx=8, pady=8)

    tk.Label(
        filter_frame, text="REPORT PERIOD",
        font=FONT_BOLD, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=16, pady=(12, 8))

    date_row = tk.Frame(filter_frame, bg=BG_WHITE)
    date_row.pack(fill="x", padx=16, pady=(0, 14))

    tk.Label(
        date_row, text="From Date",
        font=FONT_BOLD, fg=FG_MEDIUM, bg=BG_WHITE
    ).pack(anchor="w")

    from_date = DateEntry(
        date_row, width=15, date_pattern="yyyy-mm-dd",
        background=BTN_BLUE, foreground=FG_WHITE,
        borderwidth=2, font=FONT_BODY
    )
    from_date.pack(side="left", padx=(0, 16))

    tk.Label(
        date_row, text="To Date",
        font=FONT_BOLD, fg=FG_MEDIUM, bg=BG_WHITE
    ).pack(anchor="w")

    to_date = DateEntry(
        date_row, width=15, date_pattern="yyyy-mm-dd",
        background=BTN_BLUE, foreground=FG_WHITE,
        borderwidth=2, font=FONT_BODY
    )
    to_date.pack(side="left", padx=(0, 16))

    HoverButton(
        date_row, text="Generate Report", width=16,
        font=FONT_BOLD, bg=BTN_BLUE,
        hover_color=BTN_BLUE_HOVER, fg=FG_WHITE,
        command=generate_command
    ).pack(side="left", padx=(0, 10), ipady=5)

    gray_button(
        date_row, "Reset", reset_command, 10
    ).pack(side="left", ipady=5)

    summary_frame = tk.Frame(parent, bg=BG_MAIN)
    summary_frame.pack(fill="x", padx=8, pady=8)

    cards = [
        ("Total Income", "LKR 0.00", CARD_BLUE, "#2864D7"),
        ("Rental Income", "LKR 0.00", CARD_GREEN, "#16834A"),
        ("Late Fee Income", "LKR 0.00", CARD_ORANGE, "#D97706"),
        ("Completed Rentals", "0", CARD_PURPLE, "#7952B3")
    ]

    summary_values = {}

    for title, value, bg, accent in cards:
        card = tk.Frame(summary_frame, bg=bg, height=95)
        card.pack(side="left", fill="x", expand=True, padx=5)
        card.pack_propagate(False)

        tk.Label(
            card, text=title, font=FONT_BOLD,
            fg=FG_MEDIUM, bg=bg
        ).pack(anchor="w", padx=14, pady=(14, 6))

        label = tk.Label(
            card, text=value, font=FONT_LARGE_VALUE,
            fg=accent, bg=bg
        )
        label.pack(anchor="w", padx=14)

        summary_values[title] = label

    section = tk.Frame(parent, bg=BG_WHITE)
    section.pack(fill="both", expand=True, padx=8, pady=8)

    tk.Label(
        section, text="Income Transaction Details",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=16, pady=(12, 8))

    table_frame = tk.Frame(section, bg=BG_WHITE)
    table_frame.pack(
        fill="both", expand=True, padx=12, pady=(0, 12)
    )

    columns = (
        "rental_id", "customer", "vehicle", "registration",
        "return_date", "rental_income", "late_fee", "total"
    )

    table = ttk.Treeview(
        table_frame, columns=columns,
        show="headings", height=9,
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
        "rental_id": 85,
        "customer": 140,
        "vehicle": 120,
        "registration": 105,
        "return_date": 105,
        "rental_income": 115,
        "late_fee": 95,
        "total": 115
    }

    for column in columns:
        table.heading(column, text=headings[column])
        table.column(
            column, width=widths[column],
            minwidth=75, anchor="center"
        )

    vertical_scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical",
        command=table.yview
    )
    horizontal_scrollbar = ttk.Scrollbar(
        table_frame, orient="horizontal",
        command=table.xview
    )

    table.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    table.pack(side="top", fill="both", expand=True)
    vertical_scrollbar.pack(side="right", fill="y")
    horizontal_scrollbar.pack(side="bottom", fill="x")

    actions = tk.Frame(parent, bg=BG_MAIN)
    actions.pack(fill="x", padx=8, pady=(8, 20))

    pdf_button = green_button(
        actions, "Generate & Save PDF", pdf_command, 20
    )
    pdf_button.configure(state="disabled")
    pdf_button.pack(side="left", padx=(0, 10), ipady=7)

    status_label = tk.Label(
        actions,
        text="Select a date range and generate a report.",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_MAIN
    )
    status_label.pack(side="right", padx=10)

    return {
        "from_date": from_date,
        "to_date": to_date,
        "summary_values": summary_values,
        "transaction_table": table,
        "pdf_button": pdf_button,
        "status_label": status_label
    }


def display_income_summary(summary_values, report):
    summary_values["Total Income"].configure(
        text=f"LKR {report['total_income']:,.2f}"
    )
    summary_values["Rental Income"].configure(
        text=f"LKR {report['total_rental_income']:,.2f}"
    )
    summary_values["Late Fee Income"].configure(
        text=f"LKR {report['total_late_fee']:,.2f}"
    )
    summary_values["Completed Rentals"].configure(
        text=str(report["total_transactions"])
    )


def display_income_transactions(table, report):
    for item in table.get_children():
        table.delete(item)

    for transaction in report["transactions"]:
        table.insert(
            "", "end",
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


def reset_income_display(summary_values, table):
    for item in table.get_children():
        table.delete(item)

    summary_values["Total Income"].configure(text="LKR 0.00")
    summary_values["Rental Income"].configure(text="LKR 0.00")
    summary_values["Late Fee Income"].configure(text="LKR 0.00")
    summary_values["Completed Rentals"].configure(text="0")


# DASHBOARD PAGE UI FACTORIES

def build_dashboard_cards(parent, customer_count, vehicle_count,
                          available, active):

    cards_frame = tk.Frame(parent, bg=BG_MAIN)
    cards_frame.pack(fill="x", pady=(0, 18))

    card_data = [
        ("Total Customers", customer_count, "#2563EB", "CUSTOMERS"),
        ("Total Vehicles", vehicle_count, "#7C3AED", "VEHICLES"),
        ("Available Vehicles", available, "#059669", "AVAILABLE"),
        ("Active Rentals", active, "#D97706", "ON RENT")
    ]

    for title, value, accent, label in card_data:
        card = tk.Frame(cards_frame, bg=BG_WHITE, height=110)
        card.pack(side="left", fill="x", expand=True, padx=6)
        card.pack_propagate(False)

        tk.Frame(card, width=4, bg=accent).pack(
            side="left", fill="y"
        )

        body = tk.Frame(card, bg=BG_WHITE)
        body.pack(side="left", fill="both", expand=True, pady=14)

        tk.Label(
            body, text=title, font=FONT_BODY,
            fg=FG_LIGHT, bg=BG_WHITE
        ).pack(anchor="w")

        tk.Label(
            body, text=str(value), font=FONT_CARD_VALUE,
            fg=FG_DARK, bg=BG_WHITE
        ).pack(anchor="w", pady=4)

        tk.Label(
            body, text=label, font=FONT_SMALL,
            fg=accent, bg=BG_WHITE
        ).pack(anchor="w")


def build_dashboard_chart(parent, months, monthly_income):
    chart_frame = tk.Frame(parent, bg=BG_WHITE)
    chart_frame.pack(fill="both", expand=True, pady=(0, 12))

    tk.Label(
        chart_frame, text="Monthly Income Analysis",
        font=FONT_TITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=18, pady=(16, 2))

    tk.Label(
        chart_frame,
        text="Total rental fees and late fees from completed rentals",
        font=FONT_BODY, fg=FG_LIGHT, bg=BG_WHITE
    ).pack(anchor="w", padx=18, pady=(0, 6))

    dates = [
        datetime(year, month, 1)
        for year, month in months
    ]

    values = [
        monthly_income.get((year, month), 0)
        for year, month in months
    ]

    figure = Figure(
        figsize=(10, 3.6), dpi=100, facecolor="white"
    )

    axis = figure.add_subplot(111)

    axis.bar(
        dates, values, width=20,
        color="#2563EB", edgecolor="#1D4ED8",
        linewidth=0.7
    )

    axis.set_title(
        "Monthly Rental Income", fontsize=12,
        fontweight="bold", color=FG_DARK, pad=12
    )

    axis.set_xlabel("Month", fontsize=9, color=FG_MEDIUM)
    axis.set_ylabel("Income (LKR)", fontsize=9, color=FG_MEDIUM)

    axis.xaxis.set_major_locator(
        mdates.MonthLocator(interval=1)
    )
    axis.xaxis.set_major_formatter(
        mdates.DateFormatter("%b %Y")
    )

    axis.tick_params(axis="x", labelrotation=35, labelsize=8)
    axis.tick_params(axis="y", labelsize=8)

    axis.grid(axis="y", linestyle="--", alpha=0.3)
    axis.set_axisbelow(True)

    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)

    axis.yaxis.set_major_formatter(
        plt.FuncFormatter(
            lambda value, position: f"{value:,.0f}"
        )
    )

    figure.tight_layout(pad=2)

    canvas = FigureCanvasTkAgg(figure, master=chart_frame)
    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both", expand=True, padx=12, pady=(0, 12)
    )

    return canvas


# SETTINGS PAGE UI FACTORY

def build_settings_page(parent, save_command):
    panel = tk.Frame(parent, bg=BG_WHITE)
    panel.pack(anchor="nw", padx=22, pady=10)
    panel.configure(width=520)

    tk.Label(
        panel, text="Rental Fee Configuration",
        font=FONT_SUBTITLE, fg=FG_DARK, bg=BG_WHITE
    ).pack(anchor="w", padx=20, pady=(18, 6))

    fields = tk.Frame(panel, bg=BG_WHITE)
    fields.pack(fill="x", padx=14, pady=(10, 0))

    late_fee_entry = form_field(
        fields,
        "Late Return Fee (LKR per day)",
        placeholder="Enter late fee per day"
    )

    late_fee_entry.configure(width=28)

    tk.Label(
        panel,
        text=(
            "This amount is charged for each day "
            "a vehicle is returned late."
        ),
        fg=FG_LIGHT, bg=BG_WHITE,
        wraplength=420, justify="left",
        font=FONT_SMALL
    ).pack(anchor="w", padx=20, pady=(4, 12))

    blue_button(
        panel, "Save Settings", save_command, 16
    ).pack(anchor="w", padx=20, pady=(5, 18), ipady=5)

    return {
        "late_fee_entry": late_fee_entry
    }


# MAIN WINDOW UI FACTORIES

def build_main_sidebar(parent, show_page):
    sidebar = tk.Frame(parent, width=220, bg=BG_SIDEBAR)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar, text="ABC", font=FONT_BRAND,
        fg=FG_WHITE, bg=BG_SIDEBAR
    ).pack(anchor="w", padx=20, pady=(22, 0))

    tk.Label(
        sidebar, text="VEHICLE RENTALS", font=FONT_BRAND_SUB,
        fg=FG_SIDEBAR_SUB, bg=BG_SIDEBAR
    ).pack(anchor="w", padx=20)

    nav_items = [
        ("Dashboard", "dashboard"),
        ("Customers", "customers"),
        ("Vehicles", "vehicles"),
        ("Rentals", "rentals"),
        ("Returns", "returns"),
        ("Income & Reports", "income"),
        ("Settings", "settings"),
    ]

    nav_buttons = {}

    for label, page in nav_items:
        btn = HoverButton(
            sidebar,
            text=f"   {label}",
            anchor="w",
            justify="left",
            font=FONT_BODY,
            bg=BG_SIDEBAR,
            hover_color=BG_SIDEBAR_HOVER,
            fg=FG_SIDEBAR,
            command=lambda p=page: show_page(p)
        )
        btn.pack(fill="x", padx=12, pady=3, ipady=7)
        nav_buttons[page] = btn

    tk.Label(
        sidebar,
        text="ABC Vehicle Rentals\nManagement System",
        font=FONT_SMALL,
        fg=FG_SIDEBAR_MUTED,
        bg=BG_SIDEBAR,
        justify="left"
    ).pack(side="bottom", anchor="w", padx=20, pady=16)

    return nav_buttons


def build_main_content(parent):
    content = tk.Frame(parent, bg=BG_MAIN)
    content.pack(side="left", fill="both", expand=True)

    header = tk.Frame(content, bg=BG_WHITE, height=60)
    header.pack(fill="x")
    header.pack_propagate(False)

    page_title = tk.Label(
        header,
        text="Dashboard",
        font=FONT_HEADER,
        fg=FG_DARK,
        bg=BG_WHITE
    )
    page_title.pack(side="left", padx=24, pady=13)

    page_container = ScrollableFrame(content, bg=BG_MAIN)
    page_container.pack(fill="both", expand=True, padx=18, pady=12)

    return page_title, page_container
