# tk_helpers.py
# Shared styles, colors, fonts, widgets, and factory helpers.
# Every page imports from here so styling stays consistent.
import tkinter as tk
from tkinter import ttk


#  COLORS 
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


#  FONTS 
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


#  ttk STYLES 
def setup_styles():
    # Configure shared ttk styles once from Window.__init__.
    style = ttk.Style()
    style.configure("Treeview", rowheight=26, font=FONT_BODY)
    style.configure("Treeview.Heading", font=FONT_BOLD)
    style.configure("Income.Treeview", rowheight=28, font=FONT_BODY)
    style.configure("Income.Treeview.Heading", font=FONT_BOLD, background="#E8EEF7")
    return style


#  WIDGET CLASSES 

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
        self._outer = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
        self._canvas = tk.Canvas(self._outer, bg=bg, bd=0, highlightthickness=0)
        if height is not None:
            self._canvas.configure(height=height)
        self._vsb = ttk.Scrollbar(self._outer, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._vsb.set)
        self._vsb.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)
        super().__init__(self._canvas, bg=bg, bd=0, highlightthickness=0, **kwargs)
        self._win = self._canvas.create_window((0, 0), window=self, anchor="nw")
        self.bind("<Configure>", self._on_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._canvas.bind("<Enter>", self._bind_wheel)
        self._canvas.bind("<Leave>", self._unbind_wheel)

    def _on_configure(self, event):
        # Refresh the scrollable area after its child widgets change size.
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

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
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_wheel_linux(self, event):
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")

    # Forward geometry methods to the outer frame used for scrolling.
    def grid(self, **kwargs): self._outer.grid(**kwargs)
    def pack(self, **kwargs): self._outer.pack(**kwargs)
    def grid_forget(self): self._outer.grid_forget()
    def pack_forget(self): self._outer.pack_forget()
    def grid_info(self): return self._outer.grid_info()
    def pack_info(self): return self._outer.pack_info()


#  WIDGET FACTORIES 

def blue_button(parent, text, command, width=16):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_BLUE, hover_color=BTN_BLUE_HOVER,
                       fg=FG_WHITE, font=FONT_BODY, command=command)


def teal_button(parent, text, command, width=16):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_TEAL, hover_color=BTN_TEAL_HOVER,
                       fg=FG_WHITE, font=FONT_BODY, command=command)


def red_button(parent, text, command, width=14):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_RED, hover_color=BTN_RED_HOVER,
                       fg=FG_WHITE, font=FONT_BODY, command=command)


def green_button(parent, text, command, width=20):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_GREEN, hover_color=BTN_GREEN_HOVER,
                       fg=FG_WHITE, font=FONT_BOLD, command=command)


def light_button(parent, text, command, width=10):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_LIGHT, hover_color=BTN_LIGHT_HOVER,
                       fg=FG_MEDIUM, font=FONT_BODY, command=command)


def gray_button(parent, text, command, width=10):
    return HoverButton(parent, text=text, width=width,
                       bg=BTN_GRAY, hover_color=BTN_GRAY_HOVER,
                       fg=FG_WHITE, font=FONT_BODY, command=command)


def section_title(parent, text):
    # Create and pack a section title label.
    lbl = tk.Label(parent, text=text, font=FONT_TITLE,
                   fg=FG_DARK, bg=BG_WHITE, anchor="w")
    lbl.pack(fill="x", padx=18, pady=(14, 8))
    return lbl


def form_field(parent, label_text, placeholder="", side="left"):
    # Create a labeled placeholder entry and return the entry widget.
    # The container is automatically packed into the parent.
    container = tk.Frame(parent, bg=BG_WHITE)
    tk.Label(container, text=label_text, font=FONT_BOLD,
             fg=FG_MEDIUM, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 4))
    entry = PlaceholderEntry(
        container, font=FONT_BODY,
        placeholder=placeholder or f"Enter {label_text.lower()}")
    entry.pack(fill="x", ipady=5)
    container.pack(side=side, fill="x", expand=True, padx=6)
    return entry


def plain_field(parent, label_text, default_value="", side="left"):
    # Create a labeled field using a plain tk.Entry without placeholder text.
    container = tk.Frame(parent, bg=BG_WHITE)
    tk.Label(container, text=label_text, font=FONT_BOLD,
             fg=FG_MEDIUM, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 4))
    entry = tk.Entry(container, font=FONT_BODY, relief="solid", bd=1)
    entry.pack(fill="x", ipady=5)
    if default_value:
        entry.insert(0, default_value)
    container.pack(side=side, fill="x", expand=True, padx=6)
    return entry


def table_header(parent, titles):
    # Create a header row for a table inside a ScrollableFrame.
    row = tk.Frame(parent, bg=BG_HEADER_ROW)
    row.pack(fill="x", padx=3, pady=4)
    for title in titles:
        tk.Label(row, text=title, font=FONT_SMALL_BOLD,
                 fg=FG_MEDIUM, bg=BG_HEADER_ROW, anchor="w").pack(
            side="left", fill="x", expand=True, padx=8, pady=6)
    return row


def clear_children(widget):
    # Destroy all child widgets to refresh a container.
    for child in widget.winfo_children():
        child.destroy()