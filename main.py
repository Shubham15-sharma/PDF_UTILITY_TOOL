"""PDF Utility Tool application entry point."""
from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Callable, Optional

from gui.about_frame import AboutFrame
from gui.extract_frame import ExtractFrame
from gui.merge_frame import MergeFrame
from utils.logger import get_logger

try:
    from tkinterdnd2 import TkinterDnD  # type: ignore

    BASE_TK = TkinterDnD.Tk
    DND_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency
    BASE_TK = tk.Tk
    DND_AVAILABLE = False


APP_TITLE = "PDF Utility Tool"
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
BLUE = "#2563EB"
BLUE_DARK = "#1D4ED8"
BG = "#F8FAFC"
CARD = "#FFFFFF"
TEXT = "#0F172A"
MUTED = "#475569"
SIDEBAR = "#0F172A"
SIDEBAR_TEXT = "#E2E8F0"
SIDEBAR_ACTIVE = "#1E293B"


class PDFUtilityTool(BASE_TK):
    """Top-level application window for the PDF utility suite."""

    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.configure(background=BG)
        self.resizable(True, True)

        self.base_dir = Path(__file__).resolve().parent
        self.logger = get_logger(self.base_dir)
        self.dnd_available = DND_AVAILABLE
        self._active_navigation: Optional[str] = None

        self._setup_window()
        self._setup_styles()
        self._build_layout()
        self._load_default_frame()

    def _setup_window(self) -> None:
        """Center the window and apply the application icon if available."""
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x_coordinate = (screen_width // 2) - (WINDOW_WIDTH // 2)
        y_coordinate = (screen_height // 2) - (WINDOW_HEIGHT // 2)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x_coordinate}+{y_coordinate}")

        icon_path = self.base_dir / "assets" / "icon.ico"
        if icon_path.exists() and icon_path.is_file() and icon_path.stat().st_size > 0:
            try:
                self.iconbitmap(str(icon_path))
            except tk.TclError:
                self.logger.warning("Could not load application icon: %s", icon_path)

    def _setup_styles(self) -> None:
        """Configure a clean, blue-accented ttk theme."""
        style = ttk.Style(self)
        available_themes = style.theme_names()
        if "clam" in available_themes:
            style.theme_use("clam")

        style.configure("App.TFrame", background=BG)
        style.configure("Sidebar.TFrame", background=SIDEBAR)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 20, "bold"))
        style.configure("Section.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 13, "bold"))
        style.configure("Body.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 10))
        style.configure("SidebarTitle.TLabel", background=SIDEBAR, foreground=SIDEBAR_TEXT, font=("Segoe UI", 18, "bold"))
        style.configure("SidebarBody.TLabel", background=SIDEBAR, foreground=SIDEBAR_TEXT, font=("Segoe UI", 10))
        style.configure(
            "Sidebar.TButton",
            background=SIDEBAR,
            foreground=SIDEBAR_TEXT,
            borderwidth=0,
            focusthickness=0,
            padding=(16, 12),
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Sidebar.TButton",
            background=[("active", SIDEBAR_ACTIVE), ("pressed", SIDEBAR_ACTIVE)],
            foreground=[("disabled", "#94A3B8")],
        )
        style.configure(
            "Primary.TButton",
            background=BLUE,
            foreground="white",
            borderwidth=0,
            focusthickness=0,
            padding=(18, 10),
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("active", BLUE_DARK), ("pressed", BLUE_DARK)],
            foreground=[("disabled", "#E2E8F0")],
        )
        style.configure(
            "Secondary.TButton",
            background="#E2E8F0",
            foreground=TEXT,
            borderwidth=0,
            focusthickness=0,
            padding=(18, 10),
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#CBD5E1"), ("pressed", "#CBD5E1")],
        )
        style.configure("Status.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 10))
        style.configure("CardHeader.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 12, "bold"))
        style.configure("Blue.Horizontal.TProgressbar", troughcolor="#E2E8F0", background=BLUE, bordercolor="#E2E8F0")

    def _build_layout(self) -> None:
        """Create the sidebar, navigation, and content containers."""
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=220)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.rowconfigure(4, weight=1)

        ttk.Label(self.sidebar, text=APP_TITLE, style="SidebarTitle.TLabel", wraplength=180).grid(
            row=0, column=0, padx=20, pady=(22, 8), sticky="w"
        )
        ttk.Label(
            self.sidebar,
            text="Merge, extract, and organize PDF files with a fast, focused interface.",
            style="SidebarBody.TLabel",
            wraplength=180,
            justify="left",
        ).grid(row=1, column=0, padx=20, pady=(0, 18), sticky="w")

        self.navigation_buttons: dict[str, ttk.Button] = {}
        self._add_sidebar_button("Merge PDFs", "merge", 2)
        self._add_sidebar_button("Extract Pages", "extract", 3)
        self._add_sidebar_button("About", "about", 4)

        self.main_container = ttk.Frame(self, style="App.TFrame")
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.columnconfigure(0, weight=1)
        self.main_container.rowconfigure(0, weight=1)

        self.content_frame = ttk.Frame(self.main_container, style="App.TFrame")
        self.content_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(0, weight=1)

        self.frames = {
            "merge": MergeFrame(self.content_frame, self),
            "extract": ExtractFrame(self.content_frame, self),
            "about": AboutFrame(self.content_frame, self),
        }
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        self.footer = ttk.Frame(self.main_container, style="App.TFrame")
        self.footer.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        self.footer.columnconfigure(0, weight=1)
        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(self.footer, textvariable=self.status_var, style="Status.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            self.footer,
            text=f"Drag-and-drop support: {'enabled' if self.dnd_available else 'optional package not installed'}",
            style="Status.TLabel",
        ).grid(row=0, column=1, sticky="e")

    def _add_sidebar_button(self, label: str, key: str, row: int) -> None:
        button = ttk.Button(self.sidebar, text=label, style="Sidebar.TButton", command=lambda: self.show_frame(key))
        button.grid(row=row, column=0, padx=14, pady=6, sticky="ew")
        self.navigation_buttons[key] = button

    def _load_default_frame(self) -> None:
        self.show_frame("merge")

    def show_frame(self, key: str) -> None:
        """Raise a frame and refresh the sidebar state."""
        frame = self.frames[key]
        frame.tkraise()
        self._active_navigation = key
        self._refresh_sidebar_selection()
        self.set_status(frame.default_status)
        self.logger.info("Navigated to %s view", key)

    def _refresh_sidebar_selection(self) -> None:
        style = ttk.Style(self)
        for key, button in self.navigation_buttons.items():
            button.configure(style="Primary.TButton" if key == self._active_navigation else "Sidebar.TButton")
        # Restore the sidebar button palette after switching styles.
        style.configure("Primary.TButton", background=BLUE, foreground="white")

    def set_status(self, text: str) -> None:
        self.status_var.set(text)

    def run_background_task(
        self,
        task: Callable[[Callable[[int, str], None]], object],
        on_success: Callable[[object], None],
        on_error: Callable[[Exception], None],
    ) -> None:
        """Run a potentially slow operation in a worker thread."""

        def progress_callback(percent: int, message: str) -> None:
            self.after(0, lambda: self.set_status(f"{message} ({percent}%)"))

        def worker() -> None:
            try:
                result = task(progress_callback)
            except Exception as exc:  # pragma: no cover - routed to UI
                self.logger.exception("Background task failed")
                self.after(0, lambda: on_error(exc))
                return
            self.after(0, lambda: on_success(result))

        threading.Thread(target=worker, daemon=True).start()

    def prompt_success(self, title: str, message: str) -> None:
        messagebox.showinfo(title, message)

    def prompt_error(self, title: str, message: str) -> None:
        messagebox.showerror(title, message)

    def log_operation(self, message: str) -> None:
        self.logger.info(message)


def main() -> None:
    """Launch the application."""
    app = PDFUtilityTool()
    app.mainloop()


if __name__ == "__main__":
    main()
