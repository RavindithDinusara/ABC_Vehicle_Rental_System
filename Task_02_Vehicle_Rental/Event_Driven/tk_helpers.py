import tkinter as tk
from tkinter import ttk

def setup_styles():
    """Configure ttk styles shared across all pages.
    Centralises the Treeview and Income.Treeview style definitions so they
    do not need to be redefined inside every page module.
    """
    style = ttk.Style()
    style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
    style.configure("Income.Treeview", rowheight=28, font=("Segoe UI", 9))
    style.configure("Income.Treeview.Heading",font=("Segoe UI", 9, "bold"),background="#E8EEF7",)
    return style

class HoverButton(tk.Button):
    # A tk.Button that changes background on mouse hover.
    def __init__(self, parent, hover_color=None, normal_color=None, **kwargs):
        # Use the button's existing background and foreground as defaults.
        if normal_color is None:
            normal_color = kwargs.get("bg", "white")
        if hover_color is None:
            hover_color = normal_color
        # Set default button appearance without overriding supplied options.
        kwargs.setdefault("bd", 0)
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("activebackground", hover_color)
        kwargs.setdefault("activeforeground", kwargs.get("fg", "black"))

        super().__init__(parent, **kwargs)
        self._hover_color = hover_color
        self._normal_color = normal_color

        # Bind mouse events to change the button background.
        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")

    def _on_enter(self, event):
        # Apply the hover colour only when the button is enabled.
        if str(self.cget("state")) != "disabled":
            self.configure(bg=self._hover_color)

    def _on_leave(self, event):
        # Restore the original colour when the pointer leaves.
        if str(self.cget("state")) != "disabled":
            self.configure(bg=self._normal_color)

class PlaceholderEntry(tk.Entry):
    # tk.Entry with placeholder support.
    def __init__(self, parent, placeholder="", placeholder_color="#94A3B8", **kwargs):
        self._placeholder = placeholder
        self._placeholder_color = placeholder_color
        self._default_fg = kwargs.get("fg", "black")
        self._showing_placeholder = False
        kwargs.setdefault("relief", "solid")
        kwargs.setdefault("bd", 1)
        super().__init__(parent, **kwargs)

        # Display the placeholder and bind focus events when provided.
        if placeholder:
            self._show_placeholder()
            self.bind("<FocusIn>", self._on_focus_in, add="+")
            self.bind("<FocusOut>", self._on_focus_out, add="+")

    def _show_placeholder(self):
        # Display the placeholder only when the entry is empty.
        if super().get():
            return

        # Temporarily enable the entry if it is disabled.
        was_disabled = str(self.cget("state")) == "disabled"
        if was_disabled:
            self.configure(state="normal")

        self._showing_placeholder = True
        self.configure(fg=self._placeholder_color)
        super().insert(0, self._placeholder)

        if was_disabled:
            self.configure(state="disabled")

    def _on_focus_in(self, event):
        # Remove the placeholder when the entry receives focus.
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            super().delete(0, "end")

    def _on_focus_out(self, event):
        # Restore the placeholder if the entry is empty.
        if not super().get():
            self._show_placeholder()

    def get(self):
        # Return an empty string instead of the placeholder text.
        if self._showing_placeholder:
            return ""
        return super().get()

    def delete(self, first, last=None):
        # Clear the placeholder before performing a delete operation.
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            return super().delete(0, "end")

        if last is None:
            return super().delete(first)
        return super().delete(first, last)

    def insert(self, index, string):
        # Remove the placeholder before inserting actual text.
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.configure(fg=self._default_fg)
            super().delete(0, "end")
        return super().insert(index, string)

class ScrollableFrame(tk.Frame):
    # A vertically scrollable frame that mimics CTkScrollableFrame.

    def __init__(self, parent, bg="white", height=None, **kwargs):
        # Create an outer frame to contain the canvas and scrollbar.
        self._outer = tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
        self._canvas = tk.Canvas(self._outer, bg=bg, bd=0, highlightthickness=0)

        if height is not None:
            self._canvas.configure(height=height)

        # Configure the vertical scrollbar and canvas scrolling.
        self._vsb = ttk.Scrollbar(self._outer, orient="vertical",command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=self._vsb.set)
        self._vsb.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)
        super().__init__(self._canvas, bg=bg, bd=0, highlightthickness=0, **kwargs)

        # Place the frame inside the canvas.
        self._win = self._canvas.create_window((0, 0), window=self, anchor="nw")

        # Bind events to update the scroll area and mouse-wheel behaviour.
        self.bind("<Configure>", self._on_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._canvas.bind("<Enter>", self._bind_wheel)
        self._canvas.bind("<Leave>", self._unbind_wheel)

    def _on_configure(self, event):
        # Update the scrollable area to include all frame contents.
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        # Match the inner frame width to the canvas width.
        self._canvas.itemconfig(self._win, width=event.width)

    def _bind_wheel(self, event):
        # Enable mouse-wheel scrolling while the pointer is over the canvas.
        self._canvas.bind_all("<MouseWheel>", self._on_wheel)
        self._canvas.bind_all("<Button-4>", self._on_wheel_linux)
        self._canvas.bind_all("<Button-5>", self._on_wheel_linux)

    def _unbind_wheel(self, event):
        # Remove mouse-wheel bindings when the pointer leaves the canvas.
        self._canvas.unbind_all("<MouseWheel>")
        self._canvas.unbind_all("<Button-4>")
        self._canvas.unbind_all("<Button-5>")

    def _on_wheel(self, event):
        # Handle mouse-wheel scrolling on Windows and macOS.
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_wheel_linux(self, event):
        # Handle Linux mouse-wheel button events.
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")

    # Forward geometry management methods to the outer frame.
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