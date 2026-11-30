import tkinter as tk
from tkinter import font, messagebox, filedialog, ttk
from pathlib import Path
from fungovani import Fungovani

# TEMA

BG = "#f1f5f9"          # POZADI
WHITE = "#ffffff"
PRIMARY = "#6366f1"     # FIALKA
PRIMARY_DARK = "#4f46e5"
DARK = "#0f172a"
TEXT = "#334155"
MUTED = "#64748b"
SOFT = "#94a3b8"
BORDER = "#e2e8f0"
PHOTO_BG = "#e8ecf4"
DANGER = "#dc2626"

# NEJAKE BARVICKY A JMENA
BLUE = PRIMARY_DARK

HEALTH_COLORS = {
    "Healthy": ("#dcfce7", "#166534"),
    "Under treatment": ("#fef3c7", "#92400e"),
    "Special care": ("#fee2e2", "#991b1b"),
    "Unknown": ("#e2e8f0", "#475569"),
}

TYPE_EMOJI = {"Dog": "🐶", "Cat": "🐱", "Other": "🐾", "Unknown": "🐾"}

root = tk.Tk()
root.title("Paws Home - Dashboard")

W, H = 1100, 760
root.geometry(
    f"{W}x{H}+{(root.winfo_screenwidth()-W)//2}+"
    f"{(root.winfo_screenheight()-H)//2}"
)
root.minsize(760, 520)
root.configure(bg=BG)
root.resizable(True, True)

font_title = font.Font(family="Segoe UI", size=24, weight="bold")
font_brand = font.Font(family="Segoe UI", size=15, weight="bold")
font_heading = font.Font(family="Segoe UI", size=14, weight="bold")
font_sub = font.Font(family="Segoe UI", size=10)
font_small = font.Font(family="Segoe UI", size=8, weight="bold")
font_ui = font.Font(family="Segoe UI", size=10)
font_ui_bold = font.Font(family="Segoe UI", size=10, weight="bold")
font_card = font.Font(family="Segoe UI", size=12, weight="bold")
font_emoji = font.Font(family="Segoe UI Emoji", size=34)

form_canvases = []
scroll_amounts = {}

# STYLING

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure(
    "TCombobox",
    fieldbackground=WHITE, background=WHITE,
    foreground=TEXT, bordercolor=BORDER,
    lightcolor=WHITE, darkcolor=WHITE,
    arrowcolor=MUTED, padding=5, relief="flat"
)
style.map(
    "TCombobox",
    fieldbackground=[("readonly", WHITE)],
    foreground=[("readonly", TEXT)],
    bordercolor=[("focus", PRIMARY)],
    arrowcolor=[("hover", PRIMARY)]
)

root.option_add("*TCombobox*Listbox.font", font_ui)
root.option_add("*TCombobox*Listbox.background", WHITE)
root.option_add("*TCombobox*Listbox.foreground", TEXT)
root.option_add("*TCombobox*Listbox.selectBackground", PRIMARY)
root.option_add("*TCombobox*Listbox.selectForeground", WHITE)


# HELPERY

def shade(color, factor):
    """Darken (factor < 0) or lighten (factor > 0) any Tk color."""
    r, g, b = (c // 256 for c in root.winfo_rgb(color))

    if factor < 0:
        r, g, b = (int(c * (1 + factor)) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * factor) for c in (r, g, b))

    return f"#{r:02x}{g:02x}{b:02x}"


def button(parent, text, command, bg=PRIMARY, fg="white", **kwargs):
    kwargs.setdefault("padx", 14)
    kwargs.setdefault("pady", 6)

    btn = tk.Button(
        parent, text=text, command=command, font=font_ui_bold,
        bg=bg, fg=fg, relief="flat", bd=0, cursor="hand2",
        activebackground=shade(bg, -0.1), activeforeground=fg,
        highlightthickness=0, **kwargs
    )

    hover = shade(bg, -0.08)
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))

    return btn


def dropdown(parent, variable, values):
    return ttk.Combobox(
        parent,
        textvariable=variable,
        values=values,
        state="readonly",
        font=font_ui
    )


def styled_entry(parent, **kwargs):
    return tk.Entry(
        parent, font=font_ui, bg=WHITE, fg=TEXT,
        insertbackground=TEXT, relief="flat", bd=0,
        highlightthickness=1, highlightbackground=BORDER,
        highlightcolor=PRIMARY, **kwargs
    )


def badge(parent, text, bg, fg):
    return tk.Label(
        parent, text=text, font=font_small,
        bg=bg, fg=fg, padx=9, pady=3
    )


def card_frame(parent, **kwargs):
    return tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=1, **kwargs
    )


class ModernScrollbar(tk.Canvas):
    """Tenký moderní scrollbar se zaobleným posuvníkem."""

    def __init__(self, parent, command=None, width=12,
                 trough=BG, thumb="#cbd5e1",
                 thumb_hover=SOFT, thumb_active=PRIMARY, **kwargs):
        super().__init__(
            parent, width=width, bg=trough,
            highlightthickness=0, bd=0, **kwargs
        )
        self.command = command
        self.thumb_w = width - 6
        self.colors = (thumb, thumb_hover, thumb_active)
        self.min_len = 36
        self.pad = 3
        self.lo, self.hi = 0.0, 1.0
        self.hover = False
        self.dragging = False
        self.drag_offset = 0

        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Enter>", self._on_motion)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    # API A SCROLL
    def set(self, lo, hi):
        self.lo, self.hi = float(lo), float(hi)
        self._draw()

    # GEOMETRIE?? TAK JO
    def _geometry(self):
        h = self.winfo_height()
        track = max(1, h - 2 * self.pad)
        frac = self.hi - self.lo
        length = max(self.min_len, frac * track)
        movable = max(1, track - length)
        rest = 1 - frac
        y0 = self.pad + (self.lo / rest * movable if rest > 0 else 0)
        return y0, y0 + length, movable, rest

    def _draw(self):
        self.delete("thumb")

        # KMO NEVIM NECO TO DELA
        if self.hi - self.lo >= 1.0:
            return

        y0, y1, _, _ = self._geometry()
        r = self.thumb_w / 2
        x = self.winfo_width() / 2

        if self.dragging:
            color = self.colors[2]
        elif self.hover:
            color = self.colors[1]
        else:
            color = self.colors[0]

        self.create_line(
            x, y0 + r, x, y1 - r,
            width=self.thumb_w, capstyle="round",
            fill=color, tags="thumb"
        )

    def _over_thumb(self, y):
        y0, y1, _, _ = self._geometry()
        return y0 <= y <= y1

    # STO- IDK BEZ TEHO TO NEFACHA
    def _on_motion(self, event):
        hover = self._over_thumb(event.y) and self.hi - self.lo < 1.0
        if hover != self.hover:
            self.hover = hover
            self._draw()

    def _on_leave(self, event):
        if not self.dragging:
            self.hover = False
            self._draw()

    def _on_press(self, event):
        if self.hi - self.lo >= 1.0 or not self.command:
            return

        y0, y1, _, _ = self._geometry()

        if y0 <= event.y <= y1:
            self.dragging = True
            self.drag_offset = event.y - y0
            self._draw()
        else:
            # klik do dráhy = posun o stránku
            direction = -1 if event.y < y0 else 1
            self.command("scroll", direction, "pages")

    def _on_drag(self, event):
        if not self.dragging:
            return

        _, _, movable, rest = self._geometry()
        new_y0 = event.y - self.drag_offset - self.pad
        fraction = (new_y0 / movable) * rest
        fraction = max(0.0, min(rest, fraction))
        self.command("moveto", fraction)

    def _on_release(self, event):
        self.dragging = False
        self._on_motion(event)
        self._draw()


def is_logged_in():
    return auth.prihlaseny_uzivatel is not None


def update_account_ui():
    if is_logged_in():
        login_btn.pack_forget()
        signup_btn.pack_forget()

        username_btn.config(
            text="👤  " + auth.prihlaseny_uzivatel["username"]
        )

        if not username_btn.winfo_manager():
            username_btn.pack(side="left")

        if not add_dog_btn.winfo_manager():
            add_dog_btn.pack(side="right")

    else:
        username_btn.pack_forget()

        if not login_btn.winfo_manager():
            login_btn.pack(side="left", padx=(0, 8))

        if not signup_btn.winfo_manager():
            signup_btn.pack(side="left")

        add_dog_btn.pack_forget()


def center_window(win, width, height):
    x = (win.winfo_screenwidth() - width) // 2
    y = (win.winfo_screenheight() - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")


# PROSLO TOOO

def login_success(username):
    update_account_ui()
    refresh_dogs()


auth = Fungovani(on_login_success=login_success)


# HEADER

header = tk.Frame(root, bg=WHITE)
header.pack(fill="x")

tk.Frame(root, bg=BORDER, height=1).pack(fill="x")

header_inner = tk.Frame(header, bg=WHITE)
header_inner.pack(fill="x", padx=35, pady=14)

tk.Label(
    header_inner, text="🐾 Paws Home",
    font=font_brand, bg=WHITE, fg=PRIMARY_DARK
).pack(side="left", padx=(0, 25))


# UCET BUTTONY

auth_frame = tk.Frame(header_inner, bg=WHITE)
auth_frame.pack(side="right")

login_btn = button(
    auth_frame, "Log In", lambda: None,
    bg=WHITE, fg=PRIMARY_DARK, padx=14, pady=8
)
login_btn.pack(side="left", padx=(0, 8))

signup_btn = button(
    auth_frame, "Create Account", lambda: None,
    padx=16, pady=8
)
signup_btn.pack(side="left")

username_btn = button(
    auth_frame, "", lambda: open_account_menu(),
    bg="#eef2ff", fg=PRIMARY_DARK, padx=14, pady=8
)


# VYHLEDAVANI

search_frame = tk.Frame(
    header_inner, bg="#f8fafc",
    highlightbackground=BORDER,
    highlightthickness=1
)
search_frame.pack(side="left", fill="x", expand=True, padx=(0, 20))

search_entry = tk.Entry(
    search_frame, font=font_ui,
    bg="#f8fafc", fg=SOFT, bd=0, relief="flat",
    insertbackground=TEXT
)
search_entry.pack(side="left", fill="both", expand=True, padx=12, ipady=8)

PLACEHOLDER = "Search for an animal..."
search_entry.insert(0, PLACEHOLDER)


def focus_in(event):
    search_frame.config(highlightbackground=PRIMARY)

    if search_entry.get() == PLACEHOLDER:
        search_entry.delete(0, "end")
        search_entry.config(fg=TEXT)


def focus_out(event):
    search_frame.config(highlightbackground=BORDER)

    if not search_entry.get().strip():
        search_entry.delete(0, "end")
        search_entry.insert(0, PLACEHOLDER)
        search_entry.config(fg=SOFT)


search_entry.bind("<FocusIn>", focus_in)
search_entry.bind("<FocusOut>", focus_out)


# UCET MENU

def open_account_menu():
    if not is_logged_in():
        return

    menu = tk.Toplevel(root)
    menu.title("Account")
    center_window(menu, 300, 240)
    menu.configure(bg=BG)
    menu.resizable(False, False)
    menu.transient(root)
    menu.grab_set()

    tk.Label(
        menu, text="👤", font=font.Font(size=28), bg=BG
    ).pack(pady=(18, 0))

    tk.Label(
        menu, text="Logged in as",
        font=font_sub, bg=BG, fg=MUTED
    ).pack(pady=(4, 0))

    tk.Label(
        menu,
        text=auth.prihlaseny_uzivatel["username"],
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(0, 14))

    def logout():
        auth.logout()
        menu.destroy()
        update_account_ui()
        refresh_dogs()

    def delete_account():
        confirm = messagebox.askyesno(
            "Delete Account",
            "Are you sure you want to permanently delete your account?",
            parent=menu
        )

        if not confirm:
            return

        ok, msg = auth.delete_account()

        if ok:
            menu.destroy()
            update_account_ui()
            refresh_dogs()

            messagebox.showinfo(
                "Delete Account", msg, parent=root
            )
        else:
            messagebox.showerror(
                "Delete Account", msg, parent=menu
            )

    button(
        menu, "Log Out", logout,
        bg=BORDER, fg=DARK
    ).pack(fill="x", padx=30, pady=(0, 8), ipady=4)

    button(
        menu, "Delete Account", delete_account,
        bg="#fee2e2", fg="#b91c1c"
    ).pack(fill="x", padx=30, pady=(0, 12), ipady=4)


# LOGIN A ZALOZENI

def auth_window(register=False):
    win = tk.Toplevel(root)
    win.title("Create Account" if register else "Log In")
    center_window(win, 380, 400)
    win.configure(bg=BG)
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    tk.Label(
        win, text="🐾", font=font.Font(size=30), bg=BG
    ).pack(pady=(22, 0))

    tk.Label(
        win,
        text="Create Account" if register else "Welcome Back",
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(4, 2))

    tk.Label(
        win,
        text=("Join us to manage animals" if register
              else "Log in to manage animals"),
        font=font_sub, bg=BG, fg=MUTED
    ).pack(pady=(0, 18))

    entries = {}

    for label, key, show in (
        ("Username", "user", ""),
        ("Password", "pass", "*")
    ):
        tk.Label(
            win, text=label, font=font_ui,
            bg=BG, fg=TEXT
        ).pack(anchor="w", padx=35)

        entry = styled_entry(win, show=show)
        entry.pack(
            fill="x", padx=35,
            pady=(5, 12 if key == "user" else 22), ipady=7
        )
        entries[key] = entry

    def submit():
        if register:
            ok, msg = auth.register(
                entries["user"].get(),
                entries["pass"].get()
            )
        else:
            ok, msg = auth.login(
                entries["user"].get(),
                entries["pass"].get()
            )

        if ok:
            win.destroy()
            update_account_ui()
            refresh_dogs()

            messagebox.showinfo(
                "Create Account" if register else "Log In",
                msg, parent=root
            )
        else:
            messagebox.showerror(
                "Create Account" if register else "Log In",
                msg, parent=win
            )

    button(
        win, "Create Account" if register else "Log In",
        submit
    ).pack(fill="x", padx=35, ipady=8)

    win.bind("<Return>", lambda event: submit())
    entries["user"].focus_set()


login_btn.config(command=lambda: auth_window(False))
signup_btn.config(command=lambda: auth_window(True))


# HLAVNI CAST

main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=35, pady=(20, 15))

hero = tk.Frame(main, bg=PRIMARY_DARK)
hero.pack(fill="x", pady=(0, 18))

hero_inner = tk.Frame(hero, bg=PRIMARY_DARK)
hero_inner.pack(fill="x", padx=28, pady=22)

hero_text = tk.Frame(hero_inner, bg=PRIMARY_DARK)
hero_text.pack(side="left")

tk.Label(
    hero_text, text="Animals looking for a home",
    font=font_title, bg=PRIMARY_DARK, fg="white"
).pack(anchor="w")

tk.Label(
    hero_text, text="Find your new best friend. 🐕 🐈",
    font=font_ui, bg=PRIMARY_DARK, fg="#c7d2fe"
).pack(anchor="w", pady=(4, 0))

add_dog_btn = button(
    hero_inner, "+  Add Animal", lambda: None,
    bg="white", fg=PRIMARY_DARK, padx=18, pady=10
)

# ZACATEK ADMINISTRACE


# FILTRY

filter_type = tk.StringVar(value="All")
filter_gender = tk.StringVar(value="All")
filter_breed = tk.StringVar(value="All")
filter_health = tk.StringVar(value="All")
age_min = tk.StringVar()
age_max = tk.StringVar()

filter_header = tk.Frame(main, bg=BG)
filter_header.pack(fill="x", pady=(0, 10))

filter_panel = card_frame(main)

filters_visible = False


def toggle_filters():
    global filters_visible

    if filters_visible:
        filter_panel.pack_forget()
        filter_btn.config(text="⚙  Filters  ▼")
        filters_visible = False
    else:
        filter_panel.pack(fill="x", pady=(0, 12), after=filter_header)
        filter_btn.config(text="⚙  Filters  ▲")
        filters_visible = True


filter_btn = button(
    filter_header, "⚙  Filters  ▼", toggle_filters,
    bg=WHITE, fg=DARK, padx=15, pady=7
)
filter_btn.config(
    highlightthickness=1, highlightbackground=BORDER
)
filter_btn.pack(side="left")


def add_filter(parent, label, variable, values, width=12):
    frame = tk.Frame(parent, bg=WHITE)
    frame.pack(side="left", padx=8, pady=12)

    tk.Label(
        frame, text=label,
        font=font_sub, bg=WHITE, fg=MUTED
    ).pack(anchor="w")

    box = dropdown(frame, variable, values)
    box.configure(width=width)
    box.pack(pady=(3, 0))
    box.bind("<<ComboboxSelected>>", lambda event: apply_filters())

    return box


add_filter(
    filter_panel, "Type", filter_type,
    ["All", "Dog", "Cat", "Other"]
)

add_filter(
    filter_panel, "Gender", filter_gender,
    ["All", "Male", "Female"]
)

breed_filter = add_filter(
    filter_panel, "Breed", filter_breed,
    ["All"], width=14
)

add_filter(
    filter_panel, "Health status", filter_health,
    ["All", "Healthy", "Under treatment", "Special care"],
    width=18
)

age_frame = tk.Frame(filter_panel, bg=WHITE)
age_frame.pack(side="left", padx=8, pady=12)

tk.Label(
    age_frame, text="Age range",
    font=font_sub, bg=WHITE, fg=MUTED
).pack(anchor="w")

age_inputs = tk.Frame(age_frame, bg=WHITE)
age_inputs.pack(pady=(3, 0))

min_entry = styled_entry(age_inputs, textvariable=age_min, width=5)
min_entry.pack(side="left", ipady=5)

tk.Label(
    age_inputs, text="  –  ",
    bg=WHITE, fg=MUTED, font=font_ui
).pack(side="left")

max_entry = styled_entry(age_inputs, textvariable=age_max, width=5)
max_entry.pack(side="left", ipady=5)

min_entry.bind("<KeyRelease>", lambda event: apply_filters())
max_entry.bind("<KeyRelease>", lambda event: apply_filters())


# KARTY

list_header = tk.Frame(main, bg=BG)
list_header.pack(fill="x", pady=(0, 8))

tk.Label(
    list_header, text="Our animals",
    font=font_heading, bg=BG, fg=DARK
).pack(side="left")

count_label = tk.Label(
    list_header, text="",
    font=font_sub, bg=BG, fg=MUTED
)
count_label.pack(side="left", padx=(10, 0), pady=(3, 0))

# STRANKOVANI IG MOC NEFACHZA
pager_frame = tk.Frame(main, bg=BG)
pager_frame.pack(side="bottom", fill="x", pady=(8, 0))

scroll_frame = tk.Frame(main, bg=BG)
scroll_frame.pack(fill="both", expand=True)

canvas = tk.Canvas(scroll_frame, bg=BG, highlightthickness=0)

scrollbar = ModernScrollbar(scroll_frame, command=canvas.yview, width=14)

canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

cards = tk.Frame(canvas, bg=BG)

canvas_window = canvas.create_window(
    (0, 0), window=cards, anchor="nw"
)

cards.bind(
    "<Configure>",
    lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
)

current_animals = []
current_cols = 3
current_page = 1
MAX_COLS = 4
MIN_CARD_WIDTH = 290
ROWS_PER_PAGE = 3   # KOLKO KARET V ROW


def on_canvas_resize(event):
    global current_cols

    canvas.itemconfig(canvas_window, width=event.width)

    cols = max(1, min(MAX_COLS, event.width // MIN_CARD_WIDTH))

    if cols != current_cols:
        current_cols = cols
        display_dogs(current_animals, reset_scroll=False)


canvas.bind("<Configure>", on_canvas_resize)


# SCROLL TOUCHPAD?? NEFUNGUJE

def global_mousewheel(event):
    widget = root.winfo_containing(event.x_root, event.y_root)

    if widget is None:
        return

    current = widget
    target_canvas = None

    while current is not None:
        if current == canvas:
            target_canvas = canvas
            break

        if current in form_canvases:
            target_canvas = current
            break

        current = getattr(current, "master", None)

    if target_canvas is None:
        return

    event_num = getattr(event, "num", None)

    if event_num == 4:
        target_canvas.yview_scroll(-1, "units")
        return

    if event_num == 5:
        target_canvas.yview_scroll(1, "units")
        return

    delta = getattr(event, "delta", 0)

    if delta == 0:
        return

    if abs(delta) >= 120:
        movement = -delta / 120 * 3
    else:
        movement = -delta / 3

    scroll_amounts[target_canvas] = (
        scroll_amounts.get(target_canvas, 0) + movement
    )

    amount = int(scroll_amounts[target_canvas])

    if amount:
        target_canvas.yview_scroll(amount, "units")
        scroll_amounts[target_canvas] -= amount


root.bind_all("<MouseWheel>", global_mousewheel)
root.bind_all("<Button-4>", global_mousewheel)
root.bind_all("<Button-5>", global_mousewheel)


# NACTI FOTKY

def load_photo(path, label, max_size=(320, 220), kind=None):
    emoji = TYPE_EMOJI.get(kind or "Unknown", "🐾")

    if not path:
        label.config(
            image="", text=f"{emoji}\nNo photo",
            font=font_ui, compound="center",
            bg=PHOTO_BG, fg=SOFT
        )
        label.image = None
        return

    if not Path(path).exists():
        label.config(
            image="", text="Photo not found",
            font=font_ui, bg=PHOTO_BG, fg=SOFT
        )
        label.image = None
        return

    try:
        from PIL import Image, ImageTk

        img = Image.open(path)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)

    except ImportError:
        try:
            photo = tk.PhotoImage(file=path)
        except Exception:
            label.config(
                image="", text="Install Pillow for this photo format",
                font=font_ui, bg=PHOTO_BG, fg=MUTED
            )
            label.image = None
            return

    except Exception:
        label.config(
            image="", text="Unable to load photo",
            font=font_ui, bg=PHOTO_BG, fg=MUTED
        )
        label.image = None
        return

    label.config(
        image=photo,
        text="",
        bg=PHOTO_BG,
        compound="center"
    )
    label.image = photo

# DETAIL

def open_animal_details(dog):
    win = tk.Toplevel(root)
    win.title(f"{dog.get('name', 'Animal')} - Details")
    center_window(win, 560, 720)
    win.configure(bg=BG)
    win.resizable(True, True)
    win.transient(root)
    win.grab_set()

    content = tk.Frame(win, bg=BG)
    content.pack(fill="both", expand=True, padx=25, pady=20)

    tk.Label(
        content,
        text=dog.get("name", "Unknown animal"),
        font=font_title, bg=BG, fg=DARK
    ).pack(anchor="w", pady=(0, 8))

    # Badges
    badges = tk.Frame(content, bg=BG)
    badges.pack(anchor="w", pady=(0, 14))

    health = dog.get("health_status") or "Unknown"
    health_bg, health_fg = HEALTH_COLORS.get(
        health, HEALTH_COLORS["Unknown"]
    )

    dog_type = dog.get("type") or "Unknown"

    badge(
        badges, f"{TYPE_EMOJI.get(dog_type, '🐾')}  {dog_type.upper()}",
        "#e0e7ff", "#3730a3"
    ).pack(side="left", padx=(0, 6))

    badge(
        badges, health.upper(), health_bg, health_fg
    ).pack(side="left")

    photo_frame = tk.Frame(
        content, bg=PHOTO_BG, height=230
    )
    photo_frame.pack(fill="x", pady=(0, 16))
    photo_frame.pack_propagate(False)

    photo = tk.Label(
        photo_frame, text="No photo",
        font=font_ui, bg=PHOTO_BG, fg=SOFT
    )
    photo.pack(fill="both", expand=True)

    load_photo(dog.get("image_path"), photo, kind=dog_type)

    details = card_frame(content)
    details.pack(fill="both", expand=True)

    def detail_row(label, value, last=False):
        row = tk.Frame(details, bg=WHITE)
        row.pack(fill="x", padx=18, pady=(10, 0))

        tk.Label(
            row, text=label,
            font=font_ui, bg=WHITE, fg=MUTED,
            width=14, anchor="w"
        ).pack(side="left", anchor="n")

        tk.Label(
            row, text=str(value),
            font=font_ui_bold, bg=WHITE, fg=DARK,
            justify="left", wraplength=320, anchor="w"
        ).pack(side="left", fill="x", expand=True)

        if not last:
            tk.Frame(details, bg="#f1f5f9", height=1).pack(
                fill="x", padx=18, pady=(10, 0)
            )

    if dog.get("age") is not None:
        age_text = f"{dog['age']} {dog.get('age_unit') or 'Years'}"
    else:
        age_text = "Unknown"

    detail_row("Type", dog.get("type") or "Unknown")
    detail_row("Gender", dog.get("gender") or "Unknown")
    detail_row("Breed", dog.get("breed") or "Unknown")
    detail_row("Age", age_text)
    detail_row("Health status", dog.get("health_status") or "Unknown",
               last=True)

    tk.Label(
        details, text="About",
        font=font_card, bg=WHITE, fg=DARK
    ).pack(anchor="w", padx=18, pady=(18, 4))

    tk.Label(
        details,
        text=dog.get("description") or "No description yet.",
        font=font_ui, bg=WHITE, fg="#475569",
        justify="left", wraplength=450
    ).pack(fill="x", padx=18, pady=(0, 18))

    button(
        content, "Close", win.destroy,
        bg=BORDER, fg=DARK
    ).pack(fill="x", pady=(14, 0), ipady=7)

# ADD / EDIT 

def open_dog_form(dog=None):
    if not is_logged_in():
        messagebox.showwarning(
            "Log In Required",
            "You must log in to add or edit animals.",
            parent=root
        )
        return

    editing = dog is not None

    win = tk.Toplevel(root)
    win.title("Edit Animal" if editing else "Add Animal")
    center_window(win, 470, 700)

    win.configure(bg=BG)
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    tk.Label(
        win,
        text="Edit Animal" if editing else "Add Animal",
        font=font_heading,
        bg=BG, fg=DARK
    ).pack(pady=(18, 8))

    # SCROLL FORMULAR

    area = tk.Frame(win, bg=BG)
    area.pack(fill="both", expand=True, padx=(0, 4))

    form_canvas = tk.Canvas(
        area,
        bg=BG,
        highlightthickness=0,
        bd=0
    )

    form_scroll = ModernScrollbar(
        area, command=form_canvas.yview, width=12
    )

    form_scroll.pack(side="right", fill="y")
    form_canvas.pack(side="left", fill="both", expand=True)

    form_canvas.configure(
        yscrollcommand=form_scroll.set
    )

    form_canvases.append(form_canvas)

    form_wrapper = tk.Frame(form_canvas, bg=BG)

    form_id = form_canvas.create_window(
        (0, 0),
        window=form_wrapper,
        anchor="nw"
    )

    form = tk.Frame(form_wrapper, bg=BG)
    form.pack(fill="both", expand=True, padx=30, pady=10)

    def update_form_scroll(event=None):
        form_canvas.configure(
            scrollregion=form_canvas.bbox("all")
        )

    def resize_form(event):
        form_canvas.itemconfig(
            form_id,
            width=event.width
        )
        form_canvas.after_idle(update_form_scroll)

    form_wrapper.bind(
        "<Configure>",
        update_form_scroll
    )

    form.bind(
        "<Configure>",
        update_form_scroll
    )

    form_canvas.bind(
        "<Configure>",
        resize_form
    )

    def remove_form_canvas(event):
        if event.widget == win:
            if form_canvas in form_canvases:
                form_canvases.remove(form_canvas)

            scroll_amounts.pop(form_canvas, None)

    win.bind("<Destroy>", remove_form_canvas)

    # AKTUALIZACE
    win.after(100, update_form_scroll)

    # FOTKA

    selected_image = dog.get("image_path") if editing else None

    photo_frame = tk.Frame(
        form, bg=PHOTO_BG, height=200
    )
    photo_frame.pack(fill="x", pady=(0, 8))
    photo_frame.pack_propagate(False)

    photo = tk.Label(
        photo_frame,
        text="📷\nNo photo selected",
        bg=PHOTO_BG,
        fg=SOFT,
        font=font_ui
    )
    photo.pack(fill="both", expand=True)

    if selected_image:
        load_photo(selected_image, photo, (380, 200))

    image_text = tk.Label(
        form,
        text=selected_image or "No photo selected",
        font=font_sub, bg=BG, fg=MUTED,
        wraplength=380
    )
    image_text.pack(fill="x", pady=(0, 6))

    def choose_photo():
        nonlocal selected_image

        path = filedialog.askopenfilename(
            parent=win,
            title="Choose Animal Photo",
            filetypes=[
                ("Image files", "*.png *.gif *.jpg *.jpeg *.bmp"),
                ("All files", "*.*")
            ]
        )

        if path:
            selected_image = path
            image_text.config(text=path)
            load_photo(path, photo, (380, 200))
            form_canvas.after_idle(update_form_scroll)

    button(
        form, "📁  Choose Photo", choose_photo,
        bg=WHITE, fg=DARK
    ).pack(fill="x", pady=(0, 14), ipady=2)

    # DOPLNOVACKA

    def field(label, value=""):
        tk.Label(
            form, text=label,
            font=font_ui, bg=BG, fg=TEXT
        ).pack(anchor="w")

        entry = styled_entry(form)
        entry.pack(fill="x", ipady=7, pady=(4, 12))

        if value is not None:
            entry.insert(0, value)

        return entry

    def choice_field(label, values, selected):
        tk.Label(
            form, text=label,
            font=font_ui, bg=BG, fg=TEXT
        ).pack(anchor="w")

        variable = tk.StringVar(value=selected)

        box = dropdown(form, variable, values)
        box.pack(fill="x", pady=(4, 12), ipady=3)

        return variable

    name = field(
        "Name *",
        dog.get("name", "") if editing else ""
    )

    animal_type = choice_field(
        "Type",
        ["Unknown", "Dog", "Cat", "Other"],
        (dog.get("type") or "Unknown") if editing else "Unknown"
    )

    gender = choice_field(
        "Gender",
        ["Male", "Female", "Unknown"],
        (dog.get("gender") or "Unknown") if editing else "Unknown"
    )

    breed = field(
        "Breed",
        dog.get("breed", "") if editing else ""
    )

    # VEK A VYBER

    tk.Label(
        form, text="Age",
        font=font_ui, bg=BG, fg=TEXT
    ).pack(anchor="w")

    age_row = tk.Frame(form, bg=BG)
    age_row.pack(fill="x", pady=(4, 12))

    age = styled_entry(age_row)
    age.pack(side="left", fill="x", expand=True, ipady=7)

    if editing and dog.get("age") is not None:
        age.insert(0, str(dog["age"]))

    age_unit = tk.StringVar(
        value=(dog.get("age_unit") or "Years") if editing else "Years"
    )

    age_unit_box = ttk.Combobox(
        age_row,
        textvariable=age_unit,
        values=["Days", "Months", "Years"],
        state="readonly",
        font=font_ui,
        width=10
    )
    age_unit_box.pack(side="left", padx=(8, 0), ipady=3)

    health_status = choice_field(
        "Health status",
        ["Healthy", "Under treatment", "Special care", "Unknown"],
        (dog.get("health_status") or "Unknown")
        if editing else "Unknown"
    )

    tk.Label(
        form, text="Description",
        font=font_ui, bg=BG, fg=TEXT
    ).pack(anchor="w")

    desc = tk.Text(
        form, height=4, font=font_ui, bd=0, relief="flat",
        bg=WHITE, fg=TEXT, insertbackground=TEXT,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=PRIMARY,
        wrap="word", padx=6, pady=6
    )
    desc.pack(fill="x", pady=(4, 14))

    if editing:
        desc.insert("1.0", dog.get("description") or "")

    # SAVE

    def save():
        if not is_logged_in():
            messagebox.showwarning(
                "Log In Required",
                "You must log in to save animal profiles.",
                parent=win
            )
            win.destroy()
            return

        n = name.get().strip()
        b = breed.get().strip()
        age_text = age.get().strip()
        d = desc.get("1.0", "end").strip()

        if not n:
            messagebox.showerror(
                "Error", "Animal name is required.", parent=win
            )
            return

        if age_text:
            try:
                a = int(age_text)

                if a < 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Error",
                    "Age must be a non-negative whole number.",
                    parent=win
                )
                return
        else:
            a = None

        try:
            if editing:
                success = auth.edit_dog(
                    dog["id"],
                    n,
                    animal_type.get(),
                    gender.get(),
                    b,
                    a,
                    age_unit.get(),
                    health_status.get(),
                    d,
                    selected_image
                )

                if not success:
                    messagebox.showerror(
                        "Error",
                        "Animal could not be updated.",
                        parent=win
                    )
                    return

                msg = "Animal profile updated successfully!"

            else:
                auth.add_dog(
                    n,
                    animal_type.get(),
                    gender.get(),
                    b,
                    a,
                    age_unit.get(),
                    health_status.get(),
                    d,
                    selected_image
                )

                msg = "Animal added successfully!"

            win.destroy()
            refresh_dogs()

            messagebox.showinfo(
                "Success", msg, parent=root
            )

        except Exception as err:
            messagebox.showerror(
                "Error", str(err), parent=win
            )

    button(
        form,
        "Save Changes" if editing else "Add Animal",
        save
    ).pack(fill="x", ipady=8, pady=(0, 15))


# MAZANI ZVIRAT

def delete_dog(dog):
    if not is_logged_in():
        messagebox.showwarning(
            "Log In Required",
            "You must log in to delete animals.",
            parent=root
        )
        return

    confirm = messagebox.askyesno(
        "Delete Animal",
        f"Are you sure you want to delete {dog['name']}?",
        parent=root
    )

    if not confirm:
        return

    if auth.delete_dog(dog["id"]):
        refresh_dogs()
        messagebox.showinfo(
            "Delete Animal",
            f"{dog['name']} was deleted.",
            parent=root
        )
    else:
        messagebox.showerror(
            "Error", "Animal could not be deleted.", parent=root
        )


# KARTICKYY

def bind_card_hover(card):
    """Highlight the card border while the mouse is over it."""

    def on_enter(event):
        card.config(highlightbackground=PRIMARY)

    def on_leave(event):
        x, y = card.winfo_pointerxy()
        widget = card.winfo_containing(x, y)

        while widget is not None:
            if widget == card:
                return
            widget = getattr(widget, "master", None)

        card.config(highlightbackground=BORDER)

    def bind_all_children(widget):
        widget.bind("<Enter>", on_enter, add="+")
        widget.bind("<Leave>", on_leave, add="+")

        for child in widget.winfo_children():
            bind_all_children(child)

    bind_all_children(card)


def create_card(dog, row, col):
    card = tk.Frame(
        cards, bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=2
    )

    card.grid(
        row=row, column=col,
        padx=10, pady=10, sticky="nsew"
    )

    img_frame = tk.Frame(
        card, bg=PHOTO_BG, height=190
    )
    img_frame.pack(fill="x", padx=8, pady=(8, 0))
    img_frame.pack_propagate(False)

    photo = tk.Label(
        img_frame, text="No photo",
        font=font_sub, bg=PHOTO_BG, fg=SOFT
    )
    photo.pack(fill="both", expand=True)

    load_photo(
        dog.get("image_path"), photo, (300, 190),
        kind=dog.get("type") or "Unknown"
    )

    info = tk.Frame(card, bg=WHITE)
    info.pack(fill="both", expand=True, padx=14, pady=(12, 14))

    # Pouze jméno na kartě
    tk.Label(
        info,
        text=dog.get("name", "Unknown animal"),
        font=font_card, bg=WHITE, fg=DARK, anchor="w"
    ).pack(fill="x")

    actions = tk.Frame(info, bg=WHITE)
    actions.pack(fill="x", pady=(12, 0))

    button(
        actions, "Details",
        lambda d=dog: open_animal_details(d),
        bg=PRIMARY, fg="white"
    ).pack(
        side="left", fill="x", expand=True,
        padx=(0, 5), ipady=3
    )

    if is_logged_in():
        button(
            actions, "Edit",
            lambda d=dog: open_dog_form(d),
            bg=BORDER, fg=TEXT
        ).pack(
            side="left", fill="x", expand=True,
            padx=5, ipady=3
        )

        button(
            actions, "Delete",
            lambda d=dog: delete_dog(d),
            bg="#fee2e2", fg="#b91c1c"
        ).pack(
            side="left", fill="x", expand=True,
            padx=(5, 0), ipady=3
        )

    bind_card_hover(card)


# FILTER A VYHLED

def apply_filters(reset_page=True):
    global current_page

    if reset_page:
        current_page = 1

    animals = auth.get_dogs()

    search_text = search_entry.get().strip().lower()

    if search_text == PLACEHOLDER.lower():
        search_text = ""

    if search_text:
        animals = [
            animal for animal in animals
            if any(
                search_text in str(animal.get(key) or "").lower()
                for key in (
                    "name", "type", "gender", "breed",
                    "health_status", "description"
                )
            )
        ]

    if filter_type.get() != "All":
        animals = [
            animal for animal in animals
            if (animal.get("type") or "Unknown") == filter_type.get()
        ]

    if filter_gender.get() != "All":
        animals = [
            animal for animal in animals
            if (animal.get("gender") or "Unknown") == filter_gender.get()
        ]

    if filter_breed.get() != "All":
        animals = [
            animal for animal in animals
            if (animal.get("breed") or "").lower()
            == filter_breed.get().lower()
        ]

    if filter_health.get() != "All":
        animals = [
            animal for animal in animals
            if (animal.get("health_status") or "Unknown")
            == filter_health.get()
        ]

    minimum = age_min.get().strip()
    maximum = age_max.get().strip()

    if minimum.isdigit():
        animals = [
            animal for animal in animals
            if animal.get("age") is not None
            and animal["age"] >= int(minimum)
        ]

    if maximum.isdigit():
        animals = [
            animal for animal in animals
            if animal.get("age") is not None
            and animal["age"] <= int(maximum)
        ]

    display_dogs(animals)


def search_dogs():
    apply_filters()


def clear_filters():
    filter_type.set("All")
    filter_gender.set("All")
    filter_breed.set("All")
    filter_health.set("All")
    age_min.set("")
    age_max.set("")

    search_entry.delete(0, "end")
    search_entry.insert(0, PLACEHOLDER)
    search_entry.config(fg=SOFT)

    apply_filters()


search_btn = button(
    search_frame, "🔍", search_dogs,
    bg="#f8fafc", fg=MUTED, padx=8, pady=2
)
search_btn.pack(side="right", padx=8)

search_entry.bind("<Return>", lambda event: search_dogs())
search_entry.bind("<KeyRelease>", lambda event: apply_filters())

clear_btn = button(
    filter_panel, "Clear",
    clear_filters, bg=BORDER, fg=DARK, padx=14, pady=6
)
clear_btn.pack(side="left", padx=10, pady=(19, 0))


# UKAZUJE ZVIRATKA

def go_to_page(page):
    global current_page

    current_page = page
    display_dogs(current_animals)


def page_numbers(current, total):
    """Čísla stránek k zobrazení; None = tři tečky."""
    pages = sorted(
        p for p in {1, total, current - 1, current, current + 1}
        if 1 <= p <= total
    )

    result = []

    for p in pages:
        if result:
            gap = p - result[-1]

            if gap == 2:
                result.append(result[-1] + 1)
            elif gap > 2:
                result.append(None)

        result.append(p)

    return result


def build_pager(total_pages):
    for widget in pager_frame.winfo_children():
        widget.destroy()

    if total_pages <= 1:
        return

    inner = tk.Frame(pager_frame, bg=BG)
    inner.pack()

    def nav_button(text, page, enabled):
        btn = button(
            inner, text,
            (lambda: go_to_page(page)) if enabled else (lambda: None),
            bg=WHITE, fg=DARK if enabled else SOFT,
            padx=12, pady=5
        )
        btn.config(
            highlightthickness=1, highlightbackground=BORDER,
            cursor="hand2" if enabled else "arrow"
        )

        if not enabled:
            btn.unbind("<Enter>")
            btn.unbind("<Leave>")

        btn.pack(side="left", padx=3)

    nav_button("‹  Prev", current_page - 1, current_page > 1)

    for p in page_numbers(current_page, total_pages):
        if p is None:
            tk.Label(
                inner, text="…", font=font_ui_bold,
                bg=BG, fg=MUTED
            ).pack(side="left", padx=4)
            continue

        if p == current_page:
            btn = button(
                inner, str(p), lambda: None,
                bg=PRIMARY, fg="white", padx=10, pady=5, width=3
            )
            btn.unbind("<Enter>")
            btn.unbind("<Leave>")
            btn.config(cursor="arrow")
        else:
            btn = button(
                inner, str(p), lambda page=p: go_to_page(page),
                bg=WHITE, fg=DARK, padx=10, pady=5, width=3
            )
            btn.config(
                highlightthickness=1, highlightbackground=BORDER
            )

        btn.pack(side="left", padx=3)

    nav_button("Next  ›", current_page + 1, current_page < total_pages)


def display_dogs(animals, reset_scroll=True):
    global current_animals, current_page

    current_animals = animals

    for widget in cards.winfo_children():
        widget.destroy()

    total = len(animals)
    per_page = current_cols * ROWS_PER_PAGE
    total_pages = max(1, -(-total // per_page))
    current_page = max(1, min(current_page, total_pages))

    start = (current_page - 1) * per_page
    page_items = animals[start:start + per_page]

    if total > per_page:
        count_label.config(
            text=(f"{total} animals  ·  showing "
                  f"{start + 1}–{start + len(page_items)}")
        )
    else:
        count_label.config(
            text=f"{total} animal{'s' if total != 1 else ''}"
        )

    build_pager(total_pages)

    if not animals:
        empty = tk.Frame(cards, bg=BG)
        empty.grid(
            row=0, column=0, columnspan=current_cols, pady=50
        )

        tk.Label(
            empty, text="🐾", font=font_emoji, bg=BG, fg=SOFT
        ).pack()

        tk.Label(
            empty, text="No animals found.",
            font=font_ui_bold, bg=BG, fg=MUTED
        ).pack(pady=(6, 0))

        tk.Label(
            empty, text="Try changing your search or filters.",
            font=font_sub, bg=BG, fg=SOFT
        ).pack()

    else:
        for i, animal in enumerate(page_items):
            create_card(animal, i // current_cols, i % current_cols)

    for col in range(MAX_COLS):
        if col < current_cols:
            cards.columnconfigure(col, weight=1, uniform="cards")
        else:
            cards.columnconfigure(col, weight=0, uniform="")

    if reset_scroll:
        canvas.yview_moveto(0)


def refresh_dogs():
    animals = auth.get_dogs()

    breeds = sorted({
        animal.get("breed").strip()
        for animal in animals
        if animal.get("breed") and animal.get("breed").strip()
    }, key=str.lower)

    current_breed = filter_breed.get()
    breed_filter["values"] = ["All"] + breeds

    if current_breed not in ["All"] + breeds:
        filter_breed.set("All")

    apply_filters(reset_page=False)


# ZAPNI SE

add_dog_btn.config(command=open_dog_form)

update_account_ui()
refresh_dogs()

root.mainloop()
