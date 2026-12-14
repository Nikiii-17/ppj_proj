import tkinter as tk
from tkinter import font, messagebox, filedialog, ttk
from pathlib import Path
from datetime import date
import shutil
import secrets
from fungovani import Fungovani

# slozka pro nahrane fotky
PHOTOS_DIR = Path(__file__).resolve().parent / "photos"
PHOTOS_DIR.mkdir(exist_ok=True)


def save_photo_copy(source_path):
    """Ulozi kopii fotky do photos/ s nahodnym nazvem."""
    if not source_path:
        return None

    src = Path(source_path)
    if not src.exists() or not src.is_file():
        return source_path

    # uz je v photos slozce
    try:
        if src.resolve().parent == PHOTOS_DIR.resolve():
            return str(src)
    except Exception:
        pass

    ext = src.suffix.lower() or ".jpg"
    if ext not in (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"):
        ext = ".jpg"

    name = secrets.token_hex(12) + ext
    dest = PHOTOS_DIR / name

    try:
        shutil.copy2(src, dest)
        return str(dest)
    except Exception:
        return source_path


# TEMA

THEMES = {
    "light": {
        "BG": "#f1f5f9",
        "WHITE": "#ffffff",
        "PRIMARY": "#6366f1",
        "PRIMARY_DARK": "#4f46e5",
        "DARK": "#0f172a",
        "TEXT": "#334155",
        "MUTED": "#64748b",
        "SOFT": "#94a3b8",
        "BORDER": "#e2e8f0",
        "PHOTO_BG": "#e8ecf4",
        "DANGER": "#dc2626",
        "SIDEBAR_BG": "#0f172a",
        "SIDEBAR_ACTIVE": "#312e81",
        "SIDEBAR_HOVER": "#1e293b",
        "HERO_SUB": "#c7d2fe",
        "SEARCH_BG": "#f8fafc",
    },
    "dark": {
        "BG": "#0b1220",
        "WHITE": "#151c2c",
        "PRIMARY": "#a5b4fc",
        "PRIMARY_DARK": "#c4b5fd",
        "DARK": "#f8fafc",
        "TEXT": "#f1f5f9",
        "MUTED": "#cbd5e1",
        "SOFT": "#94a3b8",
        "BORDER": "#2a3548",
        "PHOTO_BG": "#1e293b",
        "DANGER": "#fca5a5",
        "SIDEBAR_BG": "#020617",
        "SIDEBAR_ACTIVE": "#4c1d95",
        "SIDEBAR_HOVER": "#1e1b4b",
        "HERO_SUB": "#ddd6fe",
        "SEARCH_BG": "#1e293b",
    },
}


current_theme = "light"

BG = THEMES["light"]["BG"]
WHITE = THEMES["light"]["WHITE"]
PRIMARY = THEMES["light"]["PRIMARY"]
PRIMARY_DARK = THEMES["light"]["PRIMARY_DARK"]
DARK = THEMES["light"]["DARK"]
TEXT = THEMES["light"]["TEXT"]
MUTED = THEMES["light"]["MUTED"]
SOFT = THEMES["light"]["SOFT"]
BORDER = THEMES["light"]["BORDER"]
PHOTO_BG = THEMES["light"]["PHOTO_BG"]
DANGER = THEMES["light"]["DANGER"]
SIDEBAR_BG = THEMES["light"]["SIDEBAR_BG"]
SIDEBAR_ACTIVE = THEMES["light"]["SIDEBAR_ACTIVE"]
SIDEBAR_HOVER = THEMES["light"]["SIDEBAR_HOVER"]
HERO_SUB = THEMES["light"]["HERO_SUB"]
SEARCH_BG = THEMES["light"]["SEARCH_BG"]

# NEJAKE BARVICKY A JMENA
BLUE = PRIMARY_DARK

HEALTH_COLORS = {
    "Healthy": ("#dcfce7", "#166534"),
    "Under treatment": ("#fef3c7", "#92400e"),
    "Special care": ("#fee2e2", "#991b1b"),
    "Unknown": ("#e2e8f0", "#475569"),
}

ADOPTION_COLORS = {
    "Waiting": ("#e0e7ff", "#3730a3"),
    "Waitlist": ("#fef3c7", "#92400e"),
    "In Progress": ("#dbeafe", "#1e40af"),
    "Completed": ("#dcfce7", "#166534"),
    "Rejected": ("#fee2e2", "#991b1b"),
}

TYPE_EMOJI = {"Dog": "🐶", "Cat": "🐱", "Other": "🐾", "Unknown": "🐾"}

NAV_ITEMS = [
    ("dashboard", "📊", "Dashboard"),
    ("animals", "🐾", "Animals"),
    ("adoptions", "🏠", "Adoptions"),
    ("veterinary", "🩺", "Veterinary Records"),
    ("statistics", "📈", "Statistics"),
    ("settings", "⚙", "Settings"),
]


root = tk.Tk()
root.title("Paws Home - Dashboard")

W, H = 1280, 800
root.geometry(
    f"{W}x{H}+{(root.winfo_screenwidth()-W)//2}+"
    f"{(root.winfo_screenheight()-H)//2}"
)
root.minsize(980, 600)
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
font_nav = font.Font(family="Segoe UI", size=11)
font_nav_bold = font.Font(family="Segoe UI", size=11, weight="bold")

form_canvases = []
scroll_amounts = {}
photo_cache = {}
nav_buttons = {}
page_frames = {}
current_page_name = "dashboard"
chart_widgets = []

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


def center_window(win, width, height):
    x = (win.winfo_screenwidth() - width) // 2
    y = (win.winfo_screenheight() - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")


def apply_theme(name):
    """Prepne light/dark – nastavi paletu a znovu obarvi hlavni layout."""
    global current_theme, BG, WHITE, PRIMARY, PRIMARY_DARK, DARK
    global TEXT, MUTED, SOFT, BORDER, PHOTO_BG, DANGER
    global SIDEBAR_BG, SIDEBAR_ACTIVE, SIDEBAR_HOVER, HERO_SUB, SEARCH_BG, BLUE

    if name not in THEMES:
        return

    new = THEMES[name]
    current_theme = name

    BG = new["BG"]
    WHITE = new["WHITE"]
    PRIMARY = new["PRIMARY"]
    PRIMARY_DARK = new["PRIMARY_DARK"]
    DARK = new["DARK"]
    TEXT = new["TEXT"]
    MUTED = new["MUTED"]
    SOFT = new["SOFT"]
    BORDER = new["BORDER"]
    PHOTO_BG = new["PHOTO_BG"]
    DANGER = new["DANGER"]
    SIDEBAR_BG = new["SIDEBAR_BG"]
    SIDEBAR_ACTIVE = new["SIDEBAR_ACTIVE"]
    SIDEBAR_HOVER = new["SIDEBAR_HOVER"]
    HERO_SUB = new["HERO_SUB"]
    SEARCH_BG = new["SEARCH_BG"]
    BLUE = PRIMARY_DARK

    # hlavni layout – vzdy primo z palety
    try:
        root.configure(bg=BG)
        shell.configure(bg=BG)
        content_wrap.configure(bg=BG)
        pages_host.configure(bg=BG)
        header.configure(bg=WHITE)
        header_inner.configure(bg=WHITE)
        auth_frame.configure(bg=WHITE)

        for key, frame in page_frames.items():
            frame.configure(bg=BG)

        sidebar.configure(bg=SIDEBAR_BG)
        nav_frame.configure(bg=SIDEBAR_BG)
        for child in sidebar.winfo_children():
            try:
                if isinstance(child, (tk.Label, tk.Frame)):
                    child.configure(bg=SIDEBAR_BG)
                    if isinstance(child, tk.Label):
                        child.configure(fg="white")
            except tk.TclError:
                pass

        set_nav_active(current_page_name)
    except Exception:
        pass

    try:
        login_btn.configure(
            bg=WHITE, fg=PRIMARY_DARK,
            activebackground=WHITE, activeforeground=PRIMARY_DARK
        )
        signup_btn.configure(
            bg=PRIMARY,
            fg="white" if name == "light" else "#0f172a",
            activebackground=PRIMARY
        )
        username_btn.configure(
            bg="#eef2ff" if name == "light" else "#2e1065",
            fg=PRIMARY_DARK,
            activebackground="#eef2ff" if name == "light" else "#2e1065",
            activeforeground=PRIMARY_DARK,
        )
        notif_btn.configure(
            bg="#eef2ff" if name == "light" else "#2e1065",
            fg=PRIMARY_DARK,
        )
    except Exception:
        pass

    try:
        style.configure(
            "TCombobox",
            fieldbackground=WHITE, background=WHITE,
            foreground=TEXT, bordercolor=BORDER,
            lightcolor=WHITE, darkcolor=WHITE,
            arrowcolor=MUTED
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", WHITE)],
            foreground=[("readonly", TEXT)],
            bordercolor=[("focus", PRIMARY)],
            arrowcolor=[("hover", PRIMARY)]
        )
    except Exception:
        pass

    if current_page_name == "animals":
        refresh_dogs()
    elif current_page_name == "adoptions":
        refresh_adoptions()
    elif current_page_name == "statistics":
        refresh_statistics()
    elif current_page_name == "dashboard":
        refresh_dashboard()
    elif current_page_name == "settings":
        refresh_settings()
    elif current_page_name == "veterinary":
        refresh_veterinary()



def update_account_ui():
    if auth.is_logged_in():
        login_btn.pack_forget()
        signup_btn.pack_forget()

        role_tag = ""
        if auth.is_admin():
            role_tag = " · Admin"
        elif auth.is_viewer():
            role_tag = " · Viewer"

        username_btn.config(
            text="👤  " + auth.username + role_tag
        )

        if not username_btn.winfo_manager():
            username_btn.pack(side="left")

        if auth.can_manage_animals():
            if not add_dog_btn.winfo_manager():
                add_dog_btn.pack(side="right")
        else:
            add_dog_btn.pack_forget()

        update_notif_badge()
    else:
        username_btn.pack_forget()
        notif_btn.pack_forget()

        if not login_btn.winfo_manager():
            login_btn.pack(side="left", padx=(0, 8))

        if not signup_btn.winfo_manager():
            signup_btn.pack(side="left")

        add_dog_btn.pack_forget()


def update_notif_badge():
    if not auth.is_admin():
        notif_btn.pack_forget()
        return

    count = auth.pending_count()
    if count > 0:
        notif_btn.config(text=f"🔔  {count}")
        if not notif_btn.winfo_manager():
            notif_btn.pack(side="left", padx=(0, 8))
    else:
        notif_btn.config(text="🔔")
        if not notif_btn.winfo_manager():
            notif_btn.pack(side="left", padx=(0, 8))


# PROSLO TOOO

def login_success(username):
    update_account_ui()
    refresh_dogs()
    if current_page_name == "adoptions":
        refresh_adoptions()
    if current_page_name == "statistics":
        refresh_statistics()
    if current_page_name == "dashboard":
        refresh_dashboard()
    if auth.is_admin() and auth.pending_count() > 0:
        messagebox.showinfo(
            "Pending Applications",
            f"You have {auth.pending_count()} pending adoption application(s).",
            parent=root
        )


auth = Fungovani(on_login_success=login_success)


# LAYOUT: SIDEBAR + MAIN

shell = tk.Frame(root, bg=BG)
shell.pack(fill="both", expand=True)

sidebar = tk.Frame(shell, bg=SIDEBAR_BG, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar, text="🐾  Paws Home",
    font=font_brand, bg=SIDEBAR_BG, fg="white"
).pack(anchor="w", padx=20, pady=(22, 18))

nav_frame = tk.Frame(sidebar, bg=SIDEBAR_BG)
nav_frame.pack(fill="x", padx=10)


def set_nav_active(name):
    for key, btn in nav_buttons.items():
        if key == name:
            btn.config(bg=SIDEBAR_ACTIVE, fg="white", font=font_nav_bold)
        else:
            btn.config(bg=SIDEBAR_BG, fg="#cbd5e1", font=font_nav)


def show_page(name):
    global current_page_name
    current_page_name = name
    set_nav_active(name)

    for key, frame in page_frames.items():
        frame.pack_forget()

    page_frames[name].pack(fill="both", expand=True)

    if name == "animals":
        refresh_dogs()
    elif name == "adoptions":
        refresh_adoptions()
    elif name == "statistics":
        refresh_statistics()
    elif name == "dashboard":
        refresh_dashboard()
    elif name == "settings":
        refresh_settings()
    elif name == "veterinary":
        refresh_veterinary()




def make_nav_btn(key, icon, label):
    btn = tk.Button(
        nav_frame,
        text=f"  {icon}   {label}",
        font=font_nav,
        bg=SIDEBAR_BG, fg="#cbd5e1",
        relief="flat", bd=0, anchor="w",
        cursor="hand2", padx=12, pady=11,
        activebackground=SIDEBAR_HOVER,
        activeforeground="white",
        command=lambda k=key: show_page(k)
    )
    btn.pack(fill="x", pady=2)

    def on_enter(e, b=btn, k=key):
        if current_page_name != k:
            b.config(bg=SIDEBAR_HOVER)

    def on_leave(e, b=btn, k=key):
        if current_page_name != k:
            b.config(bg=SIDEBAR_BG)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    nav_buttons[key] = btn


for key, icon, label in NAV_ITEMS:
    make_nav_btn(key, icon, label)


# CONTENT AREA

content_wrap = tk.Frame(shell, bg=BG)
content_wrap.pack(side="left", fill="both", expand=True)

# HEADER

header = tk.Frame(content_wrap, bg=WHITE)
header.pack(fill="x")

tk.Frame(content_wrap, bg=BORDER, height=1).pack(fill="x")

header_inner = tk.Frame(header, bg=WHITE)
header_inner.pack(fill="x", padx=28, pady=12)

# UCET BUTTONY

auth_frame = tk.Frame(header_inner, bg=WHITE)
auth_frame.pack(side="right")

notif_btn = button(
    auth_frame, "🔔", lambda: open_pending_list(),
    bg="#eef2ff", fg=PRIMARY_DARK, padx=12, pady=8
)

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


# VYHLEDAVANI (jen na Animals – přesunuto do animals page)

# UCET MENU

def open_account_menu():
    if not auth.is_logged_in():
        return

    menu = tk.Toplevel(root)
    menu.title("Account")
    center_window(menu, 300, 260)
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

    role_txt = auth.role or "user"
    tk.Label(
        menu,
        text=f"{auth.username} ({role_txt})",
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(0, 14))

    def logout():
        auth.logout()
        menu.destroy()
        update_account_ui()
        refresh_dogs()
        if current_page_name == "adoptions":
            refresh_adoptions()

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
            messagebox.showinfo("Delete Account", msg, parent=root)
        else:
            messagebox.showerror("Delete Account", msg, parent=menu)

    button(
        menu, "Log Out", logout,
        bg=BORDER, fg=DARK
    ).pack(fill="x", padx=30, pady=(0, 8), ipady=4)

    if not auth.is_admin():
        button(
            menu, "Delete Account", delete_account,
            bg="#fee2e2", fg="#b91c1c"
        ).pack(fill="x", padx=30, pady=(0, 12), ipady=4)


# LOGIN A ZALOZENI

def auth_window(register=False):
    win = tk.Toplevel(root)
    win.title("Create Account" if register else "Log In")
    center_window(win, 380, 440 if register else 400)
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
            pady=(5, 12 if key == "user" else 8), ipady=7
        )
        entries[key] = entry

    role_var = tk.StringVar(value="user")
    if register:
        tk.Label(
            win, text="Account type", font=font_ui, bg=BG, fg=TEXT
        ).pack(anchor="w", padx=35)
        role_box = dropdown(
            win, role_var, ["user", "viewer"]
        )
        role_box.pack(fill="x", padx=35, pady=(5, 18), ipady=3)

    def submit():
        if register:
            ok, msg = auth.register(
                entries["user"].get(),
                entries["pass"].get(),
                role_var.get()
            )
        else:
            ok, msg = auth.login(
                entries["user"].get(),
                entries["pass"].get()
            )

        if ok:
            win.destroy()
            if register:
                messagebox.showinfo("Create Account", msg, parent=root)
            else:
                messagebox.showinfo("Log In", msg, parent=root)
        else:
            messagebox.showerror(
                "Create Account" if register else "Log In",
                msg, parent=win
            )

    button(
        win, "Create Account" if register else "Log In",
        submit
    ).pack(fill="x", padx=35, ipady=8, pady=(8, 0))

    win.bind("<Return>", lambda event: submit())
    entries["user"].focus_set()


login_btn.config(command=lambda: auth_window(False))
signup_btn.config(command=lambda: auth_window(True))


# PAGE CONTAINERS

pages_host = tk.Frame(content_wrap, bg=BG)
pages_host.pack(fill="both", expand=True)

for key, _, _ in NAV_ITEMS:
    page_frames[key] = tk.Frame(pages_host, bg=BG)


# ========== DASHBOARD ==========

dash = page_frames["dashboard"]

dash_scroll_frame = tk.Frame(dash, bg=BG)
dash_scroll_frame.pack(fill="both", expand=True, padx=28, pady=20)

dash_hero = tk.Frame(dash_scroll_frame, bg=PRIMARY_DARK)
dash_hero.pack(fill="x", pady=(0, 18))

dash_hero_inner = tk.Frame(dash_hero, bg=PRIMARY_DARK)
dash_hero_inner.pack(fill="x", padx=28, pady=22)

tk.Label(
    dash_hero_inner, text="Welcome to Paws Home",
    font=font_title, bg=PRIMARY_DARK, fg="white"
).pack(anchor="w")

tk.Label(
    dash_hero_inner, text="Manage animals, adoptions and shelter statistics.",
    font=font_ui, bg=PRIMARY_DARK, fg="#c7d2fe"
).pack(anchor="w", pady=(4, 0))

dash_cards = tk.Frame(dash_scroll_frame, bg=BG)
dash_cards.pack(fill="x", pady=(0, 16))

dash_stat_labels = {}


def make_stat_card(parent, title, key, accent):
    f = card_frame(parent)
    f.pack(side="left", fill="x", expand=True, padx=(0, 10))
    inner = tk.Frame(f, bg=WHITE)
    inner.pack(fill="both", expand=True, padx=18, pady=16)
    tk.Label(inner, text=title, font=font_sub, bg=WHITE, fg=MUTED).pack(anchor="w")
    lbl = tk.Label(inner, text="0", font=font_title, bg=WHITE, fg=accent)
    lbl.pack(anchor="w", pady=(4, 0))
    dash_stat_labels[key] = lbl


make_stat_card(dash_cards, "Total Animals", "total", PRIMARY_DARK)
make_stat_card(dash_cards, "Available", "available", "#166534")
make_stat_card(dash_cards, "Adopted", "adopted", "#1e40af")
make_stat_card(dash_cards, "Under Treatment", "under_treatment", "#92400e")

dash_quick = card_frame(dash_scroll_frame)
dash_quick.pack(fill="x")

dq = tk.Frame(dash_quick, bg=WHITE)
dq.pack(fill="x", padx=20, pady=16)

tk.Label(
    dq, text="Quick actions", font=font_heading, bg=WHITE, fg=DARK
).pack(anchor="w", pady=(0, 10))

qa_row = tk.Frame(dq, bg=WHITE)
qa_row.pack(fill="x")

button(qa_row, "View Animals", lambda: show_page("animals")).pack(side="left", padx=(0, 8))
button(qa_row, "Adoptions", lambda: show_page("adoptions"), bg=BORDER, fg=DARK).pack(side="left", padx=(0, 8))
button(qa_row, "Statistics", lambda: show_page("statistics"), bg=BORDER, fg=DARK).pack(side="left")


def refresh_dashboard():
    stats = auth.get_statistics()
    for key, lbl in dash_stat_labels.items():
        lbl.config(text=str(stats.get(key, 0)))
    update_notif_badge()


# ========== ANIMALS PAGE ==========

animals_page = page_frames["animals"]

main = tk.Frame(animals_page, bg=BG)
main.pack(fill="both", expand=True, padx=28, pady=(16, 12))

hero = tk.Frame(main, bg=PRIMARY_DARK)
hero.pack(fill="x", pady=(0, 14))

hero_inner = tk.Frame(hero, bg=PRIMARY_DARK)
hero_inner.pack(fill="x", padx=28, pady=18)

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

# search v animals header
search_row = tk.Frame(main, bg=BG)
search_row.pack(fill="x", pady=(0, 10))

search_frame = tk.Frame(
    search_row, bg="#f8fafc",
    highlightbackground=BORDER,
    highlightthickness=1
)
search_frame.pack(side="left", fill="x", expand=True)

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

# FILTRY

filter_type = tk.StringVar(value="All")
filter_gender = tk.StringVar(value="All")
filter_breed = tk.StringVar(value="All")
filter_health = tk.StringVar(value="All")
age_min = tk.StringVar()
age_max = tk.StringVar()

filter_header = tk.Frame(main, bg=BG)
filter_header.pack(fill="x", pady=(0, 8))

filter_panel = card_frame(main)

filters_visible = False


def toggle_filters():
    global filters_visible

    if filters_visible:
        filter_panel.pack_forget()
        filter_btn.config(text="⚙  Filters  ▼")
        filters_visible = False
    else:
        filter_panel.pack(fill="x", pady=(0, 10), after=filter_header)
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
list_header.pack(fill="x", pady=(0, 6))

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
pager_frame.pack(side="bottom", fill="x", pady=(6, 0))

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

        if hasattr(current, "_is_page_canvas"):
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

        # fotky se cachuji, aby se pri kazdem filtrovani nenacitaly z disku
        key = (path, max_size, Path(path).stat().st_mtime)
        photo = photo_cache.get(key)

        if photo is None:
            img = Image.open(path)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)

            if len(photo_cache) > 200:
                photo_cache.clear()

            photo_cache[key] = photo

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

    # SCROLL DETAIL
    outer = tk.Frame(win, bg=BG)
    outer.pack(fill="both", expand=True)

    detail_canvas = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
    detail_scroll = ModernScrollbar(outer, command=detail_canvas.yview, width=12)
    detail_scroll.pack(side="right", fill="y")
    detail_canvas.pack(side="left", fill="both", expand=True)
    detail_canvas.configure(yscrollcommand=detail_scroll.set)

    form_canvases.append(detail_canvas)

    content = tk.Frame(detail_canvas, bg=BG)
    content_id = detail_canvas.create_window((0, 0), window=content, anchor="nw")

    def update_detail_scroll(event=None):
        detail_canvas.configure(scrollregion=detail_canvas.bbox("all"))

    def resize_detail(event):
        detail_canvas.itemconfig(content_id, width=event.width)
        detail_canvas.after_idle(update_detail_scroll)

    content.bind("<Configure>", update_detail_scroll)
    detail_canvas.bind("<Configure>", resize_detail)

    def remove_detail_canvas(event):
        if event.widget == win:
            if detail_canvas in form_canvases:
                form_canvases.remove(detail_canvas)
            scroll_amounts.pop(detail_canvas, None)

    win.bind("<Destroy>", remove_detail_canvas)

    pad = tk.Frame(content, bg=BG)
    pad.pack(fill="both", expand=True, padx=25, pady=20)

    tk.Label(
        pad,
        text=dog.get("name", "Unknown animal"),
        font=font_title, bg=BG, fg=DARK
    ).pack(anchor="w", pady=(0, 8))

    # Badges
    badges = tk.Frame(pad, bg=BG)
    badges.pack(anchor="w", pady=(0, 14))

    health = dog.get("health_status") or "Unknown"
    health_bg, health_fg = HEALTH_COLORS.get(
        health, HEALTH_COLORS["Unknown"]
    )

    dog_type = dog.get("type") or "Unknown"
    adop = dog.get("adoption_status") or "Waiting"
    adop_bg, adop_fg = ADOPTION_COLORS.get(adop, ADOPTION_COLORS["Waiting"])

    badge(
        badges, f"{TYPE_EMOJI.get(dog_type, '🐾')}  {dog_type.upper()}",
        "#e0e7ff", "#3730a3"
    ).pack(side="left", padx=(0, 6))

    badge(
        badges, health.upper(), health_bg, health_fg
    ).pack(side="left", padx=(0, 6))

    badge(
        badges, adop.upper(), adop_bg, adop_fg
    ).pack(side="left")

    photo_frame = tk.Frame(
        pad, bg=PHOTO_BG, height=230
    )
    photo_frame.pack(fill="x", pady=(0, 16))
    photo_frame.pack_propagate(False)

    photo = tk.Label(
        photo_frame, text="No photo",
        font=font_ui, bg=PHOTO_BG, fg=SOFT
    )
    photo.pack(fill="both", expand=True)

    load_photo(dog.get("image_path"), photo, kind=dog_type)

    details = card_frame(pad)
    details.pack(fill="both", expand=True)

    def detail_row(label, value, last=False):
        row = tk.Frame(details, bg=WHITE)
        row.pack(fill="x", padx=18, pady=(10, 0))

        tk.Label(
            row, text=label,
            font=font_ui, bg=WHITE, fg=MUTED,
            width=16, anchor="w"
        ).pack(side="left", anchor="n")

        tk.Label(
            row, text=str(value),
            font=font_ui_bold, bg=WHITE, fg=DARK,
            justify="left", wraplength=300, anchor="w"
        ).pack(side="left", fill="x", expand=True)

        if not last:
            tk.Frame(details, bg="#f1f5f9", height=1).pack(
                fill="x", padx=18, pady=(10, 0)
            )

    detail_row("Type", dog.get("type") or "Unknown")
    detail_row("Gender", dog.get("gender") or "Unknown")
    detail_row("Breed", dog.get("breed") or "Unknown")
    detail_row("Age", auth.format_age(dog))
    detail_row("Health status", dog.get("health_status") or "Unknown")
    detail_row("Vaccination", dog.get("vaccination_status") or "Unknown")
    detail_row("Adoption status", dog.get("adoption_status") or "Waiting")
    detail_row("Arrival date", dog.get("arrival_date") or "Unknown", last=True)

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
        pad, "Close", win.destroy,
        bg=BORDER, fg=DARK
    ).pack(fill="x", pady=(14, 0), ipady=7)

    win.after(100, update_detail_scroll)



# ADD / EDIT

def open_dog_form(dog=None):
    if not auth.can_manage_animals():
        messagebox.showwarning(
            "Permission Denied",
            "Only administrator can add or edit animals.",
            parent=root
        )
        return

    editing = dog is not None

    win = tk.Toplevel(root)
    win.title("Edit Animal" if editing else "Add Animal")
    center_window(win, 490, 760)

    win.configure(bg=BG)
    win.resizable(True, True)
    win.minsize(420, 500)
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
        form, bg=PHOTO_BG, height=180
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
        load_photo(selected_image, photo, (380, 180))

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
            # kopie do photos/ s nahodnym nazvem
            selected_image = save_photo_copy(path)
            image_text.config(text=selected_image or path)
            load_photo(selected_image, photo, (380, 180))
            form_canvas.after_idle(update_form_scroll)


    button(
        form, "📁  Choose Photo", choose_photo,
        bg=WHITE, fg=DARK
    ).pack(fill="x", pady=(0, 12), ipady=2)

    # DOPLNOVACKA

    def field(label, value=""):
        tk.Label(
            form, text=label,
            font=font_ui, bg=BG, fg=TEXT
        ).pack(anchor="w")

        entry = styled_entry(form)
        entry.pack(fill="x", ipady=7, pady=(4, 10))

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
        box.pack(fill="x", pady=(4, 10), ipady=3)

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
    age_row.pack(fill="x", pady=(4, 10))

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

    vaccination_status = choice_field(
        "Vaccination status",
        ["Vaccinated", "Not Vaccinated", "Partially Vaccinated"],
        (dog.get("vaccination_status") or "Not Vaccinated")
        if editing else "Not Vaccinated"
    )

    adoption_status = choice_field(
        "Adoption status",
        list(auth.ADOPTION_STATUSES),
        (dog.get("adoption_status") or "Waiting")
        if editing else "Waiting"
    )

    # Arrival date
    tk.Label(
        form, text="Arrival date (YYYY-MM-DD)",
        font=font_ui, bg=BG, fg=TEXT
    ).pack(anchor="w")

    arrival_row = tk.Frame(form, bg=BG)
    arrival_row.pack(fill="x", pady=(4, 10))

    default_arrival = (
        (dog.get("arrival_date") if editing else None)
        or date.today().isoformat()
    )
    arrival_var = tk.StringVar(value=default_arrival)
    arrival_entry = styled_entry(arrival_row, textvariable=arrival_var)
    arrival_entry.pack(side="left", fill="x", expand=True, ipady=7)

    def set_today():
        arrival_var.set(date.today().isoformat())

    button(
        arrival_row, "Today", set_today,
        bg=BORDER, fg=DARK, padx=10, pady=4
    ).pack(side="left", padx=(8, 0))

    tk.Label(
        form, text="Description",
        font=font_ui, bg=BG, fg=TEXT
    ).pack(anchor="w")

    desc = tk.Text(
        form, height=3, font=font_ui, bd=0, relief="flat",
        bg=WHITE, fg=TEXT, insertbackground=TEXT,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=PRIMARY,
        wrap="word", padx=6, pady=6
    )
    desc.pack(fill="x", pady=(4, 12))

    if editing:
        desc.insert("1.0", dog.get("description") or "")

    # SAVE

    def save():
        if not auth.can_manage_animals():
            messagebox.showwarning(
                "Permission Denied",
                "Only administrator can save animal profiles.",
                parent=win
            )
            win.destroy()
            return

        ok, msg = auth.save_animal(
            dog["id"] if editing else None,
            name.get(),
            animal_type.get(),
            gender.get(),
            breed.get(),
            age.get(),
            age_unit.get(),
            health_status.get(),
            desc.get("1.0", "end"),
            selected_image,
            arrival_var.get().strip(),
            adoption_status.get(),
            vaccination_status.get(),
        )

        if not ok:
            messagebox.showerror("Error", msg, parent=win)
            return

        win.destroy()
        refresh_dogs()
        if current_page_name == "adoptions":
            refresh_adoptions()
        if current_page_name == "statistics":
            refresh_statistics()
        if current_page_name == "dashboard":
            refresh_dashboard()

        messagebox.showinfo("Success", msg, parent=root)

    button(
        form,
        "Save Changes" if editing else "Add Animal",
        save
    ).pack(fill="x", ipady=8, pady=(0, 15))


# MAZANI ZVIRAT

def delete_dog(dog):
    if not auth.can_manage_animals():
        messagebox.showwarning(
            "Permission Denied",
            "Only administrator can delete animals.",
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
        if current_page_name == "adoptions":
            refresh_adoptions()
        if current_page_name == "statistics":
            refresh_statistics()
        if current_page_name == "dashboard":
            refresh_dashboard()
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
        card, bg=PHOTO_BG, height=180
    )
    img_frame.pack(fill="x", padx=8, pady=(8, 0))
    img_frame.pack_propagate(False)

    photo = tk.Label(
        img_frame, text="No photo",
        font=font_sub, bg=PHOTO_BG, fg=SOFT
    )
    photo.pack(fill="both", expand=True)

    load_photo(
        dog.get("image_path"), photo, (300, 180),
        kind=dog.get("type") or "Unknown"
    )

    info = tk.Frame(card, bg=WHITE)
    info.pack(fill="both", expand=True, padx=14, pady=(10, 12))

    # Pouze jméno na kartě
    tk.Label(
        info,
        text=dog.get("name", "Unknown animal"),
        font=font_card, bg=WHITE, fg=DARK, anchor="w"
    ).pack(fill="x")

    meta = tk.Frame(info, bg=WHITE)
    meta.pack(fill="x", pady=(4, 0))

    adop = dog.get("adoption_status") or "Waiting"
    adop_bg, adop_fg = ADOPTION_COLORS.get(adop, ADOPTION_COLORS["Waiting"])
    badge(meta, adop, adop_bg, adop_fg).pack(side="left")

    actions = tk.Frame(info, bg=WHITE)
    actions.pack(fill="x", pady=(10, 0))

    button(
        actions, "Details",
        lambda d=dog: open_animal_details(d),
        bg=PRIMARY, fg="white"
    ).pack(
        side="left", fill="x", expand=True,
        padx=(0, 5), ipady=3
    )

    if auth.can_manage_animals():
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

    search_text = search_entry.get().strip()

    if search_text.lower() == PLACEHOLDER.lower():
        search_text = ""

    animals = auth.filter_animals(
        auth.get_dogs(),
        search=search_text,
        animal_type=filter_type.get(),
        gender=filter_gender.get(),
        breed=filter_breed.get(),
        health=filter_health.get(),
        age_min=age_min.get(),
        age_max=age_max.get()
    )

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

    for p in auth.page_numbers(current_page, total_pages):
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

    page_items, current_page, total_pages, start = auth.paginate(
        animals, current_page, per_page
    )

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
    breeds = ["All"] + auth.get_breeds(auth.get_dogs(refresh=True))

    breed_filter["values"] = breeds

    if filter_breed.get() not in breeds:
        filter_breed.set("All")

    apply_filters(reset_page=False)
    update_account_ui()


# ========== ADOPTIONS PAGE ==========

adoptions_page = page_frames["adoptions"]

ad_main = tk.Frame(adoptions_page, bg=BG)
ad_main.pack(fill="both", expand=True, padx=28, pady=16)

ad_header = tk.Frame(ad_main, bg=BG)
ad_header.pack(fill="x", pady=(0, 12))

tk.Label(
    ad_header, text="Adoptions",
    font=font_title, bg=BG, fg=DARK
).pack(side="left")

def show_status_help():
    help_win = tk.Toplevel(root)
    help_win.title("Adoption statuses")
    center_window(help_win, 520, 420)
    help_win.configure(bg=BG)
    help_win.transient(root)
    help_win.resizable(True, True)
    help_win.grab_set()

    tk.Label(
        help_win, text="Adoption status guide",
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(18, 14))

    texts = [
        ("Waiting", "The animal is eligible for adoption but has not received an application yet."),
        ("Waitlist", "An application has been submitted and is waiting for administrator review."),
        ("In Progress", "The adoption application has been approved and the adoption process is ongoing."),
        ("Completed", "The administrator has confirmed that the adoption is finalized."),
        ("Rejected", "The administrator has rejected the adoption application."),
    ]

    body = tk.Frame(help_win, bg=BG)
    body.pack(fill="both", expand=True, padx=28)

    # grid = spolehlive zarovnani bez orezu badge
    body.columnconfigure(1, weight=1)

    for i, (title, desc) in enumerate(texts):
        bg_c, fg_c = ADOPTION_COLORS.get(title, ("#e2e8f0", "#475569"))

        lbl = tk.Label(
            body,
            text=title,
            font=font_small,
            bg=bg_c,
            fg=fg_c,
            padx=10,
            pady=5,
            width=12,
            anchor="center",
        )
        lbl.grid(row=i, column=0, sticky="nw", pady=6, padx=(0, 14))

        tk.Label(
            body,
            text=desc,
            font=font_sub,
            bg=BG,
            fg=TEXT,
            wraplength=320,
            justify="left",
            anchor="w",
        ).grid(row=i, column=1, sticky="ew", pady=6)

    button(help_win, "Close", help_win.destroy, bg=BORDER, fg=DARK).pack(
        fill="x", padx=28, pady=18, ipady=6
    )




button(
    ad_header, "?", show_status_help,
    bg=BORDER, fg=DARK, padx=10, pady=4
).pack(side="left", padx=(12, 0), pady=(8, 0))

tk.Label(
    ad_header,
    text="Only healthy animals eligible for adoption",
    font=font_sub, bg=BG, fg=MUTED
).pack(side="left", padx=(14, 0), pady=(10, 0))

ad_scroll_frame = tk.Frame(ad_main, bg=BG)
ad_scroll_frame.pack(fill="both", expand=True)

ad_canvas = tk.Canvas(ad_scroll_frame, bg=BG, highlightthickness=0)
ad_canvas._is_page_canvas = True
ad_scroll = ModernScrollbar(ad_scroll_frame, command=ad_canvas.yview, width=14)
ad_canvas.configure(yscrollcommand=ad_scroll.set)
ad_scroll.pack(side="right", fill="y")
ad_canvas.pack(side="left", fill="both", expand=True)

ad_cards = tk.Frame(ad_canvas, bg=BG)
ad_window = ad_canvas.create_window((0, 0), window=ad_cards, anchor="nw")

ad_cards.bind(
    "<Configure>",
    lambda e: ad_canvas.configure(scrollregion=ad_canvas.bbox("all"))
)


def on_ad_resize(event):
    ad_canvas.itemconfig(ad_window, width=event.width)


ad_canvas.bind("<Configure>", on_ad_resize)


def open_application_form(dog):
    if not auth.can_apply_adoption():
        if not auth.is_logged_in():
            messagebox.showwarning(
                "Log In Required",
                "Please log in as a registered user to apply for adoption.",
                parent=root
            )
        else:
            messagebox.showwarning(
                "Permission Denied",
                "Viewers cannot submit adoption applications.",
                parent=root
            )
        return

    win = tk.Toplevel(root)
    win.title("Adoption Application")
    center_window(win, 460, 620)
    win.configure(bg=BG)
    win.resizable(True, True)
    win.minsize(400, 480)
    win.transient(root)
    win.grab_set()

    tk.Label(
        win, text="Adoption Application",
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(16, 4))


    tk.Label(
        win, text=f"Animal: {dog.get('name', '')}",
        font=font_ui_bold, bg=BG, fg=PRIMARY_DARK
    ).pack(pady=(0, 12))

    form = tk.Frame(win, bg=BG)
    form.pack(fill="both", expand=True, padx=30)

    def ffield(label):
        tk.Label(form, text=label, font=font_ui, bg=BG, fg=TEXT).pack(anchor="w")
        e = styled_entry(form)
        e.pack(fill="x", ipady=6, pady=(3, 8))
        return e

    first = ffield("First Name *")
    last = ffield("Last Name *")
    email = ffield("Email *")
    phone = ffield("Phone Number *")
    address = ffield("Address *")

    tk.Label(form, text="Reason / Additional info", font=font_ui, bg=BG, fg=TEXT).pack(anchor="w")
    reason = tk.Text(
        form, height=3, font=font_ui, bd=0, relief="flat",
        bg=WHITE, fg=TEXT, insertbackground=TEXT,
        highlightthickness=1, highlightbackground=BORDER,
        highlightcolor=PRIMARY, wrap="word", padx=6, pady=6
    )
    reason.pack(fill="x", pady=(3, 12))

    def submit():
        ok, msg = auth.submit_adoption_application(
            dog["id"],
            first.get(), last.get(), email.get(),
            phone.get(), address.get(),
            reason.get("1.0", "end")
        )
        if not ok:
            messagebox.showerror("Error", msg, parent=win)
            return
        win.destroy()
        refresh_adoptions()
        refresh_dogs()
        update_notif_badge()
        messagebox.showinfo("Success", msg, parent=root)

    button(form, "Submit Application", submit).pack(fill="x", ipady=8, pady=(0, 16))


def create_adoption_card(parent, dog, row, col):
    card = tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=2
    )
    card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

    img_frame = tk.Frame(card, bg=PHOTO_BG, height=200)
    img_frame.pack(fill="x", padx=8, pady=(8, 0))
    img_frame.pack_propagate(False)

    photo = tk.Label(img_frame, text="No photo", font=font_sub, bg=PHOTO_BG, fg=SOFT)
    photo.pack(fill="both", expand=True)
    load_photo(dog.get("image_path"), photo, (320, 200), kind=dog.get("type") or "Unknown")

    info = tk.Frame(card, bg=WHITE)
    info.pack(fill="both", expand=True, padx=14, pady=(12, 14))

    tk.Label(
        info, text=dog.get("name", "Unknown"),
        font=font_card, bg=WHITE, fg=DARK, anchor="w"
    ).pack(fill="x")

    tk.Label(
        info,
        text=f"{dog.get('breed') or 'Unknown breed'}  ·  {auth.format_age(dog)}",
        font=font_sub, bg=WHITE, fg=MUTED, anchor="w"
    ).pack(fill="x", pady=(2, 0))

    badges_row = tk.Frame(info, bg=WHITE)
    badges_row.pack(fill="x", pady=(8, 0))

    gender = dog.get("gender") or "Unknown"
    badge(badges_row, gender, "#f1f5f9", TEXT).pack(side="left", padx=(0, 6))

    health = dog.get("health_status") or "Unknown"
    hbg, hfg = HEALTH_COLORS.get(health, HEALTH_COLORS["Unknown"])
    badge(badges_row, health, hbg, hfg).pack(side="left", padx=(0, 6))

    adop = dog.get("adoption_status") or "Waiting"
    abg, afg = ADOPTION_COLORS.get(adop, ADOPTION_COLORS["Waiting"])
    badge(badges_row, adop, abg, afg).pack(side="left")

    tk.Label(
        info,
        text=f"Arrived: {dog.get('arrival_date') or '—'}",
        font=font_sub, bg=WHITE, fg=SOFT, anchor="w"
    ).pack(fill="x", pady=(8, 0))

    actions = tk.Frame(info, bg=WHITE)
    actions.pack(fill="x", pady=(12, 0))

    button(
        actions, "Details",
        lambda d=dog: open_animal_details(d),
        bg=BORDER, fg=DARK
    ).pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=3)

    if adop in ("Waiting", "Waitlist") and auth.can_apply_adoption():
        button(
            actions, "Apply",
            lambda d=dog: open_application_form(d),
            bg=PRIMARY, fg="white"
        ).pack(side="left", fill="x", expand=True, ipady=3)

    bind_card_hover(card)


def refresh_adoptions():
    for w in ad_cards.winfo_children():
        w.destroy()

    animals = auth.get_adoptable_dogs(refresh=True)

    if not animals:
        empty = tk.Frame(ad_cards, bg=BG)
        empty.grid(row=0, column=0, pady=60)
        tk.Label(empty, text="🏠", font=font_emoji, bg=BG, fg=SOFT).pack()
        tk.Label(
            empty, text="No animals currently available for adoption.",
            font=font_ui_bold, bg=BG, fg=MUTED
        ).pack(pady=(8, 0))
        tk.Label(
            empty, text="Healthy animals will appear here automatically.",
            font=font_sub, bg=BG, fg=SOFT
        ).pack()
        return

    cols = 3
    for i, animal in enumerate(animals):
        create_adoption_card(ad_cards, animal, i // cols, i % cols)

    for c in range(cols):
        ad_cards.columnconfigure(c, weight=1, uniform="ad")

    ad_canvas.yview_moveto(0)
    update_notif_badge()


# ========== PENDING / ADMIN REVIEW ==========

def open_pending_list():
    if not auth.can_review_applications():
        return

    apps = auth.get_pending_applications()

    win = tk.Toplevel(root)
    win.title("Pending Applications")
    center_window(win, 520, 480)
    win.configure(bg=BG)
    win.transient(root)
    win.grab_set()

    tk.Label(
        win, text="Pending adoption applications",
        font=font_heading, bg=BG, fg=DARK
    ).pack(pady=(16, 8))

    if not apps:
        tk.Label(
            win, text="No pending applications.",
            font=font_ui, bg=BG, fg=MUTED
        ).pack(pady=30)
        button(win, "Close", win.destroy, bg=BORDER, fg=DARK).pack(
            fill="x", padx=30, pady=16, ipady=6
        )
        return

    list_frame = tk.Frame(win, bg=BG)
    list_frame.pack(fill="both", expand=True, padx=20)

    for app in apps:
        row = card_frame(list_frame)
        row.pack(fill="x", pady=6)
        inner = tk.Frame(row, bg=WHITE)
        inner.pack(fill="x", padx=14, pady=12)

        tk.Label(
            inner,
            text=f"{app.get('first_name', '')} {app.get('last_name', '')}",
            font=font_ui_bold, bg=WHITE, fg=DARK
        ).pack(anchor="w")
        tk.Label(
            inner,
            text=f"Animal: {app.get('dog_name') or '—'}  ·  {app.get('created_at', '')[:16]}",
            font=font_sub, bg=WHITE, fg=MUTED
        ).pack(anchor="w", pady=(2, 6))

        button(
            inner, "Review",
            lambda a=app: (win.destroy(), open_application_review(a["id"])),
            bg=PRIMARY, fg="white", padx=12, pady=4
        ).pack(anchor="e")

    button(win, "Close", win.destroy, bg=BORDER, fg=DARK).pack(
        fill="x", padx=30, pady=12, ipady=6
    )


def open_application_review(app_id):
    if not auth.can_review_applications():
        return

    app = auth.get_application(app_id)
    if not app:
        messagebox.showerror("Error", "Application not found.", parent=root)
        return

    win = tk.Toplevel(root)
    win.title("Review Application")
    center_window(win, 560, 760)
    win.configure(bg=BG)
    win.resizable(True, True)
    win.minsize(480, 500)
    win.transient(root)
    win.grab_set()

    # SCROLL REVIEW

    outer = tk.Frame(win, bg=BG)
    outer.pack(fill="both", expand=True)

    rev_canvas = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
    rev_scroll = ModernScrollbar(outer, command=rev_canvas.yview, width=12)
    rev_scroll.pack(side="right", fill="y")
    rev_canvas.pack(side="left", fill="both", expand=True)
    rev_canvas.configure(yscrollcommand=rev_scroll.set)
    form_canvases.append(rev_canvas)

    content = tk.Frame(rev_canvas, bg=BG)
    content_id = rev_canvas.create_window((0, 0), window=content, anchor="nw")

    def update_rev_scroll(event=None):
        rev_canvas.configure(scrollregion=rev_canvas.bbox("all"))

    def resize_rev(event):
        rev_canvas.itemconfig(content_id, width=event.width)
        rev_canvas.after_idle(update_rev_scroll)

    content.bind("<Configure>", update_rev_scroll)
    rev_canvas.bind("<Configure>", resize_rev)

    def remove_rev(event):
        if event.widget == win:
            if rev_canvas in form_canvases:
                form_canvases.remove(rev_canvas)
            scroll_amounts.pop(rev_canvas, None)

    win.bind("<Destroy>", remove_rev)

    pad = tk.Frame(content, bg=BG)
    pad.pack(fill="both", expand=True, padx=24, pady=16)

    tk.Label(
        pad, text="Application review",
        font=font_heading, bg=BG, fg=DARK
    ).pack(anchor="w")

    # profil zvirete
    animal_box = card_frame(pad)
    animal_box.pack(fill="x", pady=(12, 10))
    ab = tk.Frame(animal_box, bg=WHITE)
    ab.pack(fill="x", padx=12, pady=12)

    photo = tk.Label(ab, text="🐾", font=font_emoji, bg=PHOTO_BG)
    photo.pack(side="left", padx=(0, 14))
    load_photo(
        app.get("dog_image"), photo, (140, 140),
        kind=app.get("dog_type")
    )

    right = tk.Frame(ab, bg=WHITE)
    right.pack(side="left", fill="both", expand=True)

    tk.Label(
        right, text=app.get("dog_name") or "Unknown animal",
        font=font_card, bg=WHITE, fg=DARK
    ).pack(anchor="w")

    dog_age = None
    if app.get("dog_age") is not None:
        dog_age = f"{app['dog_age']} {app.get('dog_age_unit') or 'Years'}"

    meta_lines = [
        f"Type: {app.get('dog_type') or 'Unknown'}",
        f"Breed: {app.get('dog_breed') or 'Unknown'}",
        f"Gender: {app.get('dog_gender') or 'Unknown'}",
        f"Age: {dog_age or 'Unknown'}",
        f"Health: {app.get('dog_health') or 'Unknown'}",
        f"Vaccination: {app.get('dog_vaccination') or 'Unknown'}",
        f"Adoption status: {app.get('dog_adoption_status') or 'Waiting'}",
        f"Arrival: {app.get('dog_arrival') or '—'}",
    ]
    for line in meta_lines:
        tk.Label(
            right, text=line, font=font_sub, bg=WHITE, fg=MUTED, anchor="w"
        ).pack(anchor="w")

    if app.get("dog_description"):
        tk.Label(
            right,
            text=app.get("dog_description"),
            font=font_sub, bg=WHITE, fg=TEXT,
            wraplength=280, justify="left", anchor="w"
        ).pack(anchor="w", pady=(6, 0))

    tk.Label(
        right, text=f"Application status: {app.get('status')}",
        font=font_ui_bold, bg=WHITE, fg=PRIMARY_DARK
    ).pack(anchor="w", pady=(8, 0))

    info_card = card_frame(pad)
    info_card.pack(fill="x", pady=(0, 10))
    ic = tk.Frame(info_card, bg=WHITE)
    ic.pack(fill="x", padx=16, pady=12)

    def row(lbl, val):
        r = tk.Frame(ic, bg=WHITE)
        r.pack(fill="x", pady=3)
        tk.Label(r, text=lbl, font=font_ui, bg=WHITE, fg=MUTED, width=14, anchor="w").pack(side="left")
        tk.Label(r, text=str(val or "—"), font=font_ui_bold, bg=WHITE, fg=DARK, anchor="w", wraplength=320).pack(side="left", fill="x", expand=True)

    row("Applicant", f"{app.get('first_name', '')} {app.get('last_name', '')}")
    row("Email", app.get("email"))
    row("Phone", app.get("phone"))
    row("Address", app.get("address"))
    row("Reason", app.get("reason"))

    tk.Label(
        pad, text="Admin comment / reason",
        font=font_ui, bg=BG, fg=TEXT
    ).pack(anchor="w", pady=(4, 2))

    comment = tk.Text(
        pad, height=3, font=font_ui, bd=0, relief="flat",
        bg=WHITE, fg=TEXT, insertbackground=TEXT,
        highlightthickness=1, highlightbackground=BORDER,
        highlightcolor=PRIMARY, wrap="word", padx=6, pady=6
    )
    comment.pack(fill="x")
    if app.get("admin_comment"):
        comment.insert("1.0", app["admin_comment"])

    btns = tk.Frame(pad, bg=BG)
    btns.pack(fill="x", pady=(14, 0))


    def do_approve():
        ok, msg = auth.approve_application(app_id, comment.get("1.0", "end").strip())
        if ok:
            win.destroy()
            update_notif_badge()
            refresh_adoptions()
            refresh_dogs()
            messagebox.showinfo("Approved", msg, parent=root)
        else:
            messagebox.showerror("Error", msg, parent=win)

    def do_reject():
        ok, msg = auth.reject_application(app_id, comment.get("1.0", "end").strip())
        if ok:
            win.destroy()
            update_notif_badge()
            refresh_adoptions()
            refresh_dogs()
            messagebox.showinfo("Rejected", msg, parent=root)
        else:
            messagebox.showerror("Error", msg, parent=win)

    def do_complete():
        ok, msg = auth.complete_adoption(app_id, comment.get("1.0", "end").strip())
        if ok:
            win.destroy()
            update_notif_badge()
            refresh_adoptions()
            refresh_dogs()
            if current_page_name == "statistics":
                refresh_statistics()
            if current_page_name == "dashboard":
                refresh_dashboard()
            messagebox.showinfo("Completed", msg, parent=root)
        else:
            messagebox.showerror("Error", msg, parent=win)

    status = app.get("status")
    if status == "Waitlist":
        button(btns, "Approve", do_approve).pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=6)
        button(btns, "Reject", do_reject, bg="#fee2e2", fg="#b91c1c").pack(side="left", fill="x", expand=True, ipady=6)
    elif status == "In Progress":
        button(btns, "Mark Completed", do_complete).pack(side="left", fill="x", expand=True, padx=(0, 6), ipady=6)
        button(btns, "Reject", do_reject, bg="#fee2e2", fg="#b91c1c").pack(side="left", fill="x", expand=True, ipady=6)

    button(pad, "Close", win.destroy, bg=BORDER, fg=DARK).pack(
        fill="x", pady=(10, 0), ipady=6
    )

    win.after(100, update_rev_scroll)


# ========== VETERINARY ==========


vet_page = page_frames["veterinary"]

vet_inner = tk.Frame(vet_page, bg=BG)
vet_inner.pack(fill="both", expand=True)

vet_card = card_frame(vet_inner)
vet_card.place(relx=0.5, rely=0.45, anchor="center")

vc = tk.Frame(vet_card, bg=WHITE)
vc.pack(padx=60, pady=50)

vet_emoji = tk.Label(vc, text="🩺", font=font.Font(size=48), bg=WHITE)
vet_emoji.pack()
vet_title = tk.Label(
    vc, text="Veterinary Records",
    font=font_title, bg=WHITE, fg=DARK
)
vet_title.pack(pady=(12, 4))
vet_under = tk.Label(
    vc, text="Under Construction",
    font=font_heading, bg=WHITE, fg=PRIMARY_DARK
)
vet_under.pack()
vet_desc = tk.Label(
    vc,
    text="This section is currently being developed.\nCheck back soon for medical records and treatments.",
    font=font_ui, bg=WHITE, fg=MUTED, justify="center"
)
vet_desc.pack(pady=(12, 0))


def refresh_veterinary():
    page_bg = BG
    card_bg = WHITE
    title_fg = DARK
    accent = PRIMARY_DARK
    muted = MUTED

    vet_page.configure(bg=page_bg)
    vet_inner.configure(bg=page_bg)
    vet_card.configure(bg=card_bg, highlightbackground=BORDER)
    vc.configure(bg=card_bg)
    vet_emoji.configure(bg=card_bg)
    vet_title.configure(bg=card_bg, fg=title_fg)
    vet_under.configure(bg=card_bg, fg=accent)
    vet_desc.configure(bg=card_bg, fg=muted)



# ========== STATISTICS ==========

stats_page = page_frames["statistics"]

# scrollovatelna statistika
stats_scroll_outer = tk.Frame(stats_page, bg=BG)
stats_scroll_outer.pack(fill="both", expand=True)

stats_canvas = tk.Canvas(stats_scroll_outer, bg=BG, highlightthickness=0, bd=0)
stats_canvas._is_page_canvas = True
stats_scrollbar = ModernScrollbar(
    stats_scroll_outer, command=stats_canvas.yview, width=14
)
stats_scrollbar.pack(side="right", fill="y")
stats_canvas.pack(side="left", fill="both", expand=True)
stats_canvas.configure(yscrollcommand=stats_scrollbar.set)

stats_inner = tk.Frame(stats_canvas, bg=BG)
stats_window_id = stats_canvas.create_window(
    (0, 0), window=stats_inner, anchor="nw"
)


def _stats_update_scroll(event=None):
    stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))


def _stats_resize(event):
    stats_canvas.itemconfig(stats_window_id, width=event.width)
    stats_canvas.after_idle(_stats_update_scroll)


stats_inner.bind("<Configure>", _stats_update_scroll)
stats_canvas.bind("<Configure>", _stats_resize)

stats_main = tk.Frame(stats_inner, bg=BG)
stats_main.pack(fill="both", expand=True, padx=28, pady=16)

tk.Label(
    stats_main, text="Statistics",
    font=font_title, bg=BG, fg=DARK
).pack(anchor="w", pady=(0, 12))

stats_cards_row = tk.Frame(stats_main, bg=BG)
stats_cards_row.pack(fill="x", pady=(0, 14))

stat_value_labels = {}


def make_top_stat(parent, title, key, color):
    f = card_frame(parent)
    f.pack(side="left", fill="x", expand=True, padx=(0, 10))
    inner = tk.Frame(f, bg=WHITE)
    inner.pack(fill="x", padx=16, pady=14)
    tk.Label(inner, text=title, font=font_sub, bg=WHITE, fg=MUTED).pack(anchor="w")
    lbl = tk.Label(inner, text="0", font=font_title, bg=WHITE, fg=color)
    lbl.pack(anchor="w")
    stat_value_labels[key] = lbl


make_top_stat(stats_cards_row, "Total Animals", "total", PRIMARY_DARK)
make_top_stat(stats_cards_row, "Available", "available", "#166534")
make_top_stat(stats_cards_row, "Adopted", "adopted", "#1e40af")
make_top_stat(stats_cards_row, "Under Treatment", "under_treatment", "#92400e")

charts_host = tk.Frame(stats_main, bg=BG)
charts_host.pack(fill="both", expand=True)


def clear_charts():
    global chart_widgets
    for w in chart_widgets:
        try:
            w.destroy()
        except Exception:
            pass
    chart_widgets = []
    for w in charts_host.winfo_children():
        w.destroy()


def embed_figure(fig, parent):
    try:
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    except ImportError:
        tk.Label(
            parent, text="Install matplotlib to see charts: pip install matplotlib",
            font=font_ui, bg=WHITE, fg=MUTED
        ).pack(pady=20)
        return None

    canvas_widget = FigureCanvasTkAgg(fig, master=parent)
    canvas_widget.draw()
    widget = canvas_widget.get_tk_widget()
    widget.pack(fill="x", expand=False, padx=8, pady=8)
    chart_widgets.append(widget)
    return canvas_widget


def refresh_statistics():
    clear_charts()
    data = auth.get_statistics()

    for key, lbl in stat_value_labels.items():
        lbl.config(text=str(data.get(key, 0)))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        tk.Label(
            charts_host,
            text="Install matplotlib: pip install matplotlib",
            font=font_ui, bg=BG, fg=MUTED
        ).pack(pady=40)
        stats_canvas.after_idle(_stats_update_scroll)
        return

    grid = tk.Frame(charts_host, bg=BG)
    grid.pack(fill="x", expand=False)

    # row 1
    row1 = tk.Frame(grid, bg=BG)
    row1.pack(fill="x", expand=False, pady=(0, 10))

    # Animals by Type – bar
    c1 = card_frame(row1)
    c1.pack(side="left", fill="both", expand=True, padx=(0, 8))
    tk.Label(c1, text="Animals by Type", font=font_ui_bold, bg=WHITE, fg=DARK).pack(anchor="w", padx=12, pady=(10, 0))

    fig1, ax1 = plt.subplots(figsize=(4.5, 2.8), dpi=100)
    fig1.patch.set_facecolor("white")
    ax1.set_facecolor("white")
    types = data.get("by_type") or []
    if types:
        labels = [t["label"] for t in types]
        vals = [t["c"] for t in types]
        ax1.bar(labels, vals, color=PRIMARY)
    else:
        ax1.text(0.5, 0.5, "No data", ha="center", va="center", transform=ax1.transAxes, color=MUTED)
    ax1.tick_params(colors=TEXT, labelsize=8)
    for spine in ax1.spines.values():
        spine.set_color(BORDER)
    fig1.tight_layout()
    embed_figure(fig1, c1)
    plt.close(fig1)

    # Health – pie
    c2 = card_frame(row1)
    c2.pack(side="left", fill="both", expand=True)
    tk.Label(c2, text="Health Status", font=font_ui_bold, bg=WHITE, fg=DARK).pack(anchor="w", padx=12, pady=(10, 0))

    fig2, ax2 = plt.subplots(figsize=(4.5, 2.8), dpi=100)
    fig2.patch.set_facecolor("white")
    health = data.get("by_health") or []
    if health and sum(h["c"] for h in health) > 0:
        labels = [h["label"] for h in health]
        vals = [h["c"] for h in health]
        colors = ["#22c55e", "#f59e0b", "#ef4444", "#94a3b8", PRIMARY]
        ax2.pie(vals, labels=labels, autopct="%1.0f%%", colors=colors[:len(vals)], textprops={"fontsize": 8})
    else:
        ax2.text(0.5, 0.5, "No data", ha="center", va="center", transform=ax2.transAxes, color=MUTED)
        ax2.set_axis_off()
    fig2.tight_layout()
    embed_figure(fig2, c2)
    plt.close(fig2)

    # row 2
    row2 = tk.Frame(grid, bg=BG)
    row2.pack(fill="x", expand=False, pady=(0, 10))

    # Monthly adoptions – line
    c3 = card_frame(row2)
    c3.pack(side="left", fill="both", expand=True, padx=(0, 8))
    tk.Label(c3, text="Monthly Adoptions", font=font_ui_bold, bg=WHITE, fg=DARK).pack(anchor="w", padx=12, pady=(10, 0))

    fig3, ax3 = plt.subplots(figsize=(4.5, 2.8), dpi=100)
    fig3.patch.set_facecolor("white")
    ax3.set_facecolor("white")
    monthly = data.get("monthly") or []
    if monthly:
        months = [m["month"] for m in monthly]
        vals = [m["c"] for m in monthly]
        ax3.plot(months, vals, marker="o", color=PRIMARY_DARK, linewidth=2)
        ax3.fill_between(range(len(vals)), vals, alpha=0.15, color=PRIMARY)
        ax3.set_xticks(range(len(months)))
        ax3.set_xticklabels(months, rotation=30, ha="right", fontsize=7)
    else:
        ax3.text(0.5, 0.5, "No completed adoptions yet", ha="center", va="center", transform=ax3.transAxes, color=MUTED)
    ax3.tick_params(colors=TEXT, labelsize=8)
    for spine in ax3.spines.values():
        spine.set_color(BORDER)
    fig3.tight_layout()
    embed_figure(fig3, c3)
    plt.close(fig3)

    # Adoption status – bar
    c4 = card_frame(row2)
    c4.pack(side="left", fill="both", expand=True)
    tk.Label(c4, text="Adoption Status", font=font_ui_bold, bg=WHITE, fg=DARK).pack(anchor="w", padx=12, pady=(10, 0))

    fig4, ax4 = plt.subplots(figsize=(4.5, 2.8), dpi=100)
    fig4.patch.set_facecolor("white")
    ax4.set_facecolor("white")
    adop = data.get("by_adoption") or []
    if adop:
        labels = [a["label"] for a in adop]
        vals = [a["c"] for a in adop]
        bar_colors = [ADOPTION_COLORS.get(l, (PRIMARY, PRIMARY))[1] for l in labels]
        ax4.barh(labels, vals, color=bar_colors)
    else:
        ax4.text(0.5, 0.5, "No data", ha="center", va="center", transform=ax4.transAxes, color=MUTED)
    ax4.tick_params(colors=TEXT, labelsize=8)
    for spine in ax4.spines.values():
        spine.set_color(BORDER)
    fig4.tight_layout()
    embed_figure(fig4, c4)
    plt.close(fig4)

    stats_canvas.after_idle(_stats_update_scroll)
    stats_canvas.yview_moveto(0)



# ========== SETTINGS ==========

settings_page = page_frames["settings"]

settings_main = tk.Frame(settings_page, bg=BG)
settings_main.pack(fill="both", expand=True, padx=28, pady=20)

settings_title = tk.Label(
    settings_main, text="Settings",
    font=font_title, bg=BG, fg=DARK
)
settings_title.pack(anchor="w", pady=(0, 6))

settings_sub = tk.Label(
    settings_main, text="Appearance",
    font=font_heading, bg=BG, fg=DARK
)
settings_sub.pack(anchor="w", pady=(12, 10))

theme_row = tk.Frame(settings_main, bg=BG)
theme_row.pack(fill="x")

theme_card_refs = {}


def _build_theme_card(parent, key, title, subtitle, preview_colors):
    card = tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=2
    )
    card.pack(side="left", fill="both", expand=True, padx=(0, 14))

    inner = tk.Frame(card, bg=WHITE)
    inner.pack(fill="both", expand=True, padx=18, pady=16)

    # mini preview
    prev = tk.Frame(inner, bg=preview_colors[0], height=70)
    prev.pack(fill="x", pady=(0, 12))
    prev.pack_propagate(False)

    bar = tk.Frame(prev, bg=preview_colors[1], width=28)
    bar.pack(side="left", fill="y")
    body = tk.Frame(prev, bg=preview_colors[0])
    body.pack(side="left", fill="both", expand=True, padx=10, pady=10)
    tk.Frame(body, bg=preview_colors[2], height=10).pack(fill="x", pady=(0, 6))
    tk.Frame(body, bg=preview_colors[2], height=10).pack(fill="x")

    title_lbl = tk.Label(
        inner, text=title, font=font_card, bg=WHITE, fg=DARK, anchor="w"
    )
    title_lbl.pack(fill="x")

    sub_lbl = tk.Label(
        inner, text=subtitle, font=font_sub, bg=WHITE, fg=MUTED, anchor="w"
    )
    sub_lbl.pack(fill="x", pady=(2, 12))

    status = tk.Label(
        inner, text="", font=font_small, bg=WHITE, fg=PRIMARY_DARK, anchor="w"
    )
    status.pack(fill="x", pady=(0, 8))

    def select_theme(k=key):
        apply_theme(k)
        refresh_settings()

    btn = button(
        inner,
        "Select",
        select_theme,
        bg=PRIMARY, fg="white"
    )
    btn.pack(fill="x", ipady=4)

    theme_card_refs[key] = {
        "card": card,
        "status": status,
        "btn": btn,
        "inner": inner,
        "title_lbl": title_lbl,
        "sub_lbl": sub_lbl,
        "prev": prev,
    }
    return card


_build_theme_card(
    theme_row,
    "light",
    "Light mode",
    "Bright background, dark text – default look.",
    ("#f1f5f9", "#0f172a", "#ffffff"),
)

_build_theme_card(
    theme_row,
    "dark",
    "Dark mode",
    "Dark background, light text – easier on the eyes.",
    ("#0b1220", "#020617", "#111827"),
)


# pevne barvy preview (nesmi se menit tematem)
THEME_PREVIEWS = {
    "light": ("#f1f5f9", "#0f172a", "#ffffff"),
    "dark": ("#0b1220", "#020617", "#111827"),
}


def refresh_settings():
    # nadpisy – vzdy kontrastni
    title_fg = "#f8fafc" if current_theme == "dark" else "#0f172a"
    sub_fg = "#c4b5fd" if current_theme == "dark" else "#4f46e5"
    muted_fg = "#cbd5e1" if current_theme == "dark" else "#64748b"
    card_bg = "#1e293b" if current_theme == "dark" else "#ffffff"
    page_bg = BG
    btn_text_on_primary = "#0f172a" if current_theme == "dark" else "#ffffff"
    selected_btn_bg = "#334155" if current_theme == "dark" else "#e2e8f0"
    selected_btn_fg = "#f8fafc" if current_theme == "dark" else "#0f172a"

    settings_page.configure(bg=page_bg)
    settings_main.configure(bg=page_bg)
    theme_row.configure(bg=page_bg)

    settings_title.configure(bg=page_bg, fg=title_fg)
    settings_sub.configure(bg=page_bg, fg=sub_fg)

    for key, refs in theme_card_refs.items():
        active = (key == current_theme)
        border_c = PRIMARY if active else BORDER

        refs["card"].config(
            bg=card_bg,
            highlightbackground=border_c,
            highlightthickness=2
        )
        refs["inner"].config(bg=card_bg)

        refs["title_lbl"].config(bg=card_bg, fg=title_fg)
        refs["sub_lbl"].config(bg=card_bg, fg=muted_fg)
        refs["status"].config(
            text="●  Active" if active else "",
            bg=card_bg,
            fg="#c4b5fd" if current_theme == "dark" else "#4f46e5"
        )

        # obnov pevne preview barvy
        prev_colors = THEME_PREVIEWS[key]
        try:
            refs["prev"].config(bg=prev_colors[0])
            for child in refs["prev"].winfo_children():
                # levy pruh / body
                kids = child.winfo_children()
                if not kids:
                    # sidebar bar
                    child.config(bg=prev_colors[1])
                else:
                    child.config(bg=prev_colors[0])
                    for line in kids:
                        line.config(bg=prev_colors[2])
        except Exception:
            pass

        if active:
            refs["btn"].config(
                text="Selected",
                bg=selected_btn_bg,
                fg=selected_btn_fg,
                activebackground=selected_btn_bg,
                activeforeground=selected_btn_fg,
            )
        else:
            refs["btn"].config(
                text="Select",
                bg=PRIMARY,
                fg=btn_text_on_primary,
                activebackground=PRIMARY,
                activeforeground=btn_text_on_primary,
            )




# ZAPNI SE

add_dog_btn.config(command=open_dog_form)

update_account_ui()
show_page("dashboard")
refresh_dashboard()
refresh_dogs()
refresh_settings()

root.mainloop()