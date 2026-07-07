import tkinter as tk
import math
import json
import os

SETTINGS_FILE = "settings.json"

# Themes
dark_theme = {
    "bg": "#15161e",
    "card": "#1f2130",
    "btn": "#2a2d3f",
    "btn_hover": "#363a52",
    "op": "#7c5cff",
    "op_hover": "#9280ff",
    "muted": "#2a2d3f",
    "muted_text": "#9a9db3",
    "text": "#f2f2f7",
    "sub_text": "#6f7290",
    "special": "#ff5f6d",
    "special_hover": "#ff7b87",
    "equal": "#00d4a6",
    "equal_hover": "#33e0bb",
}

light_theme = {
    "bg": "#eef0f7",
    "card": "#ffffff",
    "btn": "#f3f4fa",
    "btn_hover": "#e4e6f5",
    "op": "#6c5ce7",
    "op_hover": "#8477ec",
    "muted": "#f3f4fa",
    "muted_text": "#6c6f8c",
    "text": "#20222f",
    "sub_text": "#8a8dab",
    "special": "#ff5f6d",
    "special_hover": "#ff7b87",
    "equal": "#00b894",
    "equal_hover": "#26cba9",
}


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"theme": "dark", "last_expression": "", "history": []}


def save_settings():
    settings = {
        "theme": "dark" if current_theme == dark_theme else "light",
        "last_expression": entry.get(),
        "history": history,
    }
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f)


# ---------- Rounded button widget (Canvas based, for a modern flat look) ----------
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, width=76, height=58,
                 radius=18, bg="#2a2d3f", hover="#363a52", fg="#ffffff",
                 font=("Segoe UI", 15), card_bg="#1f2130"):
        super().__init__(parent, width=width, height=height,
                          bg=card_bg, highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        self.bg_color = bg
        self.hover_color = hover
        self.fg = fg
        self.font = font
        self.text_val = text
        self.radius = radius
        self.width = width
        self.height = height
        self.card_bg = card_bg

        self.shape = self._round_rect(2, 2, width - 2, height - 2, radius, fill=bg, outline="")
        self.label = self.create_text(width / 2, height / 2, text=text, fill=fg, font=font)

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _on_enter(self, _e):
        self.itemconfig(self.shape, fill=self.hover_color)

    def _on_leave(self, _e):
        self.itemconfig(self.shape, fill=self.bg_color)

    def _on_click(self, _e):
        if self.command:
            self.command()

    def set_colors(self, bg, hover, fg, card_bg):
        self.bg_color = bg
        self.hover_color = hover
        self.fg = fg
        self.card_bg = card_bg
        self.configure(bg=card_bg)
        self.itemconfig(self.shape, fill=bg)
        self.itemconfig(self.label, fill=fg)


def apply_theme():
    t = current_theme
    root.configure(bg=t["bg"])
    top_frame.configure(bg=t["bg"])
    display_card.configure(bg=t["card"])
    expr_label.configure(bg=t["card"], fg=t["sub_text"])
    entry.configure(bg=t["card"], fg=t["text"], insertbackground=t["text"])
    button_area.configure(bg=t["bg"])

    theme_btn.set_colors(t["muted"], t["btn_hover"], t["muted_text"], t["bg"])
    history_btn.set_colors(t["muted"], t["btn_hover"], t["muted_text"], t["bg"])

    op_keys = {"/", "*", "-", "+", "%", "^"}
    func_keys = {"sq", "(", ")"}
    for btn, key in all_buttons:
        if key in op_keys:
            btn.set_colors(t["op"], t["op_hover"], "#ffffff", t["bg"])
        elif key in func_keys:
            btn.set_colors(t["muted"], t["btn_hover"], t["muted_text"], t["bg"])
        else:
            btn.set_colors(t["btn"], t["btn_hover"], t["text"], t["bg"])

    equal_btn.set_colors(t["equal"], t["equal_hover"], "#ffffff", t["bg"])
    clear_btn.set_colors(t["special"], t["special_hover"], "#ffffff", t["bg"])


def toggle_theme():
    global current_theme
    current_theme = light_theme if current_theme == dark_theme else dark_theme
    apply_theme()
    save_settings()


def live_preview():
    expr = entry.get()
    if not expr.strip():
        expr_label.configure(text=" ")
        return
    try:
        expression = expr.replace("^", "**").replace("sq(", "math.sqrt(")
        result = eval(expression, {"math": math, "__builtins__": {}})
        expr_label.configure(text=f"= {result}")
    except Exception:
        expr_label.configure(text=" ")


def button(num=None, event=None):
    if num is not None:
        text = "sq(" if num == "sq" else str(num)
        entry.insert(tk.END, text)
    elif event is not None:
        char = event.char
        if char.isdigit() or char in "+-*/.%":
            entry.insert(tk.END, char)
        elif char == '\r':  # Enter key
            calculate()
        elif char.lower() == 'c':  # C key
            clear()
    live_preview()
    save_settings()


def calculate():
    original = entry.get()
    try:
        expression = original.replace("^", "**").replace("sq(", "math.sqrt(")
        result = eval(expression, {"math": math, "__builtins__": {}})
        # Save to history
        add_to_history(f"{original} = {result}")
        entry.delete(0, tk.END)
        entry.insert(tk.END, str(result))
        # Keep the expression that produced this result visible up top
        expr_label.configure(text=f"{original} =")
    except Exception:
        entry.delete(0, tk.END)
        entry.insert(tk.END, "Error")
        expr_label.configure(text=" ")
    save_settings()


def clear():
    entry.delete(0, tk.END)
    live_preview()
    save_settings()


# Add to history
def add_to_history(text):
    if text not in history:
        history.insert(0, text)
    if len(history) > 10:
        history.pop()
    save_settings()


# Show history in a new window
def show_history():
    t = current_theme
    hist_win = tk.Toplevel(root)
    hist_win.title("History")
    hist_win.geometry("280x360")
    hist_win.configure(bg=t["bg"])

    tk.Label(hist_win, text="Recent operations", font=("Segoe UI", 14, "bold"),
             bg=t["bg"], fg=t["text"]).pack(pady=(16, 10))

    if not history:
        tk.Label(hist_win, text="No calculations yet", font=("Segoe UI", 11),
                 bg=t["bg"], fg=t["sub_text"]).pack(pady=10)

    for item in history:
        btn = tk.Button(hist_win, text=item, font=("Segoe UI", 11), bg=t["card"],
                         fg=t["text"], relief="flat", bd=0, anchor="w", padx=12, pady=8,
                         activebackground=t["btn_hover"], activeforeground=t["text"],
                         cursor="hand2", width=28,
                         command=lambda exp=item: load_expression(exp, hist_win))
        btn.pack(pady=3, padx=16)


# Load an expression from history
def load_expression(exp, win=None):
    expr = exp.split(" = ")[0]
    entry.delete(0, tk.END)
    entry.insert(tk.END, expr)
    live_preview()
    save_settings()
    if win is not None:
        win.destroy()


# Load settings on startup
settings = load_settings()
current_theme = dark_theme if settings["theme"] == "dark" else light_theme
history = settings.get("history", [])

# Main window
root = tk.Tk()
root.title("Calculator")
root.geometry("380x660")
root.resizable(False, False)

FONT = "Segoe UI"

# Top control row
top_frame = tk.Frame(root, bg=current_theme["bg"])
top_frame.pack(fill="x", padx=20, pady=(20, 10))

theme_btn = RoundedButton(top_frame, "Theme", command=toggle_theme, width=110, height=42,
                           radius=14, font=(FONT, 11, "bold"))
theme_btn.pack(side="left")

history_btn = RoundedButton(top_frame, "History", command=show_history, width=110, height=42,
                             radius=14, font=(FONT, 11, "bold"))
history_btn.pack(side="right")

# Display card (expression preview + main entry)
display_card = tk.Frame(root, bg=current_theme["card"])
display_card.pack(fill="x", padx=20, pady=(10, 20), ipady=10)

expr_label = tk.Label(display_card, text=" ", font=(FONT, 12), anchor="e",
                       bg=current_theme["card"], fg=current_theme["sub_text"])
expr_label.pack(fill="x", padx=18, pady=(10, 0))

entry = tk.Entry(display_card, font=(FONT, 30), justify="right", bd=0, relief="flat",
                  highlightthickness=0, bg=current_theme["card"], fg=current_theme["text"])
entry.pack(fill="x", padx=18, pady=(0, 6))
entry.insert(0, settings["last_expression"])

# Button grid area
button_area = tk.Frame(root, bg=current_theme["bg"])
button_area.pack(expand=True, fill="both", padx=16)

buttons = [
    ("sq", 0, 0), ("^", 0, 1), ("(", 0, 2), (")", 0, 3),
    ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("/", 1, 3),
    ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("*", 2, 3),
    ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("-", 3, 3),
    ("0", 4, 0), (".", 4, 1), ("%", 4, 2), ("+", 4, 3),
]

for i in range(4):
    button_area.grid_columnconfigure(i, weight=1)
for i in range(6):
    button_area.grid_rowconfigure(i, weight=1)

all_buttons = []
for (text, r, c) in buttons:
    b = RoundedButton(button_area, text, command=lambda t=text: button(num=t),
                       width=76, height=58, radius=16, font=(FONT, 15))
    b.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
    all_buttons.append((b, text))

clear_btn = RoundedButton(button_area, "C", command=clear, width=76, height=58,
                           radius=16, font=(FONT, 15, "bold"))
clear_btn.grid(row=5, column=0, columnspan=2, padx=6, pady=6, sticky="nsew")

equal_btn = RoundedButton(button_area, "=", command=calculate, width=76, height=58,
                           radius=16, font=(FONT, 15, "bold"))
equal_btn.grid(row=5, column=2, columnspan=2, padx=6, pady=6, sticky="nsew")

root.bind("<Key>", lambda event: button(event=event))

apply_theme()
live_preview()

# On close
root.protocol("WM_DELETE_WINDOW", lambda: (save_settings(), root.destroy()))

root.mainloop()
