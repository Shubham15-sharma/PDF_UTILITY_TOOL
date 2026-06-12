"""About screen for the PDF Utility Tool."""
from __future__ import annotations

from tkinter import ttk


class AboutFrame(ttk.Frame):
    """Display project and technology information."""

    default_status = "About PDF Utility Tool"

    def __init__(self, parent: ttk.Widget, controller) -> None:
        super().__init__(parent, style="App.TFrame")
        self.controller = controller
        self._build_frame()

    def _build_frame(self) -> None:
        self.columnconfigure(0, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(header, text="About", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="A polished desktop PDF utility built for everyday document tasks.",
            style="Body.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.grid(row=1, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)

        sections = [
            (
                "Project Name",
                "PDF Utility Tool",
                "A desktop application for merging PDFs and extracting selected pages.",
            ),
            (
                "Developer Information",
                "Created as a Python mini project template by Shubham.",
                "Built with a modular architecture, logging, validation, and a responsive GUI.",
            ),
            (
                "Features",
                "Merge PDFs, extract pages, drag-and-drop file support, progress feedback, and error handling.",
                "The app also uses threaded background tasks so the interface stays responsive.",
            ),
            (
                "Technologies Used",
                "Python, Tkinter, ttk, and PyPDF2.",
                "Optional drag-and-drop support is available through tkinterdnd2.",
            ),
        ]

        for index, (title, line_one, line_two) in enumerate(sections):
            section_frame = ttk.Frame(card, style="Card.TFrame")
            section_frame.grid(row=index, column=0, sticky="ew", pady=(0, 16))
            section_frame.columnconfigure(0, weight=1)
            ttk.Label(section_frame, text=title, style="CardHeader.TLabel").grid(row=0, column=0, sticky="w")
            ttk.Label(section_frame, text=line_one, style="Body.TLabel", wraplength=650, justify="left").grid(
                row=1, column=0, sticky="w", pady=(6, 0)
            )
            ttk.Label(section_frame, text=line_two, style="Body.TLabel", wraplength=650, justify="left").grid(
                row=2, column=0, sticky="w", pady=(4, 0)
            )
