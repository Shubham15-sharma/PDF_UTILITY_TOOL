"""Extract pages screen."""
from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import TYPE_CHECKING

from utils.pdf_extractor import PDFExtractError, extract_pages
from PyPDF2 import PdfReader

if TYPE_CHECKING:
    from main import PDFUtilityTool


class ExtractFrame(ttk.Frame):
    """Interface for extracting selected pages from a PDF document."""

    default_status = "Select a PDF and provide page numbers or ranges."

    def __init__(self, parent: ttk.Widget, controller: "PDFUtilityTool") -> None:
        super().__init__(parent, style="App.TFrame")
        self.controller = controller
        self.selected_pdf = tk.StringVar(value="No file selected")
        self.page_spec = tk.StringVar()
        self._build_frame()

    def _build_frame(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Extract Pages", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Build a new PDF using single pages, ranges, or mixed page selections.",
            style="Body.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        body = ttk.Frame(self, style="Card.TFrame", padding=18)
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)

        selection_section = ttk.Frame(body, style="Card.TFrame")
        selection_section.grid(row=0, column=0, sticky="ew")
        selection_section.columnconfigure(0, weight=1)
        ttk.Label(selection_section, text="Source PDF", style="CardHeader.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(selection_section, text="Select PDF", style="Primary.TButton", command=self.select_pdf).grid(
            row=0, column=1, sticky="e"
        )

        self.selected_label = ttk.Label(body, textvariable=self.selected_pdf, style="Body.TLabel", wraplength=620)
        self.selected_label.grid(row=1, column=0, sticky="w", pady=(12, 18))

        input_section = ttk.Frame(body, style="Card.TFrame")
        input_section.grid(row=2, column=0, sticky="ew")
        input_section.columnconfigure(0, weight=1)
        ttk.Label(input_section, text="Pages to extract", style="CardHeader.TLabel").grid(row=0, column=0, sticky="w")

        self.page_entry = ttk.Entry(input_section, textvariable=self.page_spec, font=("Segoe UI", 11))
        self.page_entry.grid(row=1, column=0, sticky="ew", pady=(10, 6))
        ttk.Label(
            input_section,
            text="Examples: 5   |   1,3,7   |   4-10   |   1,3,5-8",
            style="Body.TLabel",
        ).grid(row=2, column=0, sticky="w")

        action_bar = ttk.Frame(body, style="Card.TFrame")
        action_bar.grid(row=3, column=0, sticky="ew", pady=(18, 0))
        action_bar.columnconfigure(0, weight=1)
        self.extract_button = ttk.Button(action_bar, text="Extract Pages", style="Primary.TButton", command=self.extract)
        self.extract_button.grid(row=0, column=1, sticky="e")

        progress_container = ttk.Frame(body, style="Card.TFrame")
        progress_container.grid(row=4, column=0, sticky="ew", pady=(18, 0))
        progress_container.columnconfigure(0, weight=1)

        self.progress_var = tk.IntVar(value=0)
        self.progress = ttk.Progressbar(
            progress_container,
            variable=self.progress_var,
            maximum=100,
            style="Blue.Horizontal.TProgressbar",
        )
        self.progress.grid(row=0, column=0, sticky="ew")
        self.status_var = tk.StringVar(value="Idle")
        ttk.Label(progress_container, textvariable=self.status_var, style="Status.TLabel").grid(
            row=1, column=0, sticky="w", pady=(6, 0)
        )

    def select_pdf(self) -> None:
        """Prompt the user to select a single PDF file."""

        selected_file = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not selected_file:
            return

        self.selected_pdf.set(Path(selected_file).name)
        self.source_path = str(Path(selected_file).resolve())
        self.controller.set_status(f"Selected {Path(selected_file).name} for extraction.")
        self.controller.log_operation(f"Selected file for extraction: {self.source_path}")

    def extract(self) -> None:
        """Start the page extraction workflow."""

        if not hasattr(self, "source_path"):
            self.controller.prompt_error("Extract Pages", "No PDF selected.")
            return
        if not self.page_spec.get().strip():
            self.controller.prompt_error("Extract Pages", "The page field cannot be empty.")
            return

        try:
            total_pages = len(PdfReader(self.source_path).pages)
        except Exception as exc:
            self.controller.prompt_error("Extract Pages", f"Could not read the selected PDF: {exc}")
            return

        output_file = filedialog.asksaveasfilename(
            title="Save extracted PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="extracted_pages.pdf",
        )
        if not output_file:
            return

        self._set_busy(True)
        self.progress_var.set(0)
        self.status_var.set("Starting extraction...")
        self.controller.set_status("Extracting PDF pages...")
        self.controller.log_operation(
            f"Extraction requested for {self.source_path} with page spec '{self.page_spec.get().strip()}'."
        )

        def task(progress_callback):
            return extract_pages(self.source_path, self.page_spec.get().strip(), output_file, progress_callback)

        def on_success(result: object) -> None:
            self._set_busy(False)
            self.progress_var.set(100)
            self.status_var.set("Completed")
            self.controller.prompt_success("Extract Pages", f"Extracted PDF saved successfully:\n{result}")
            self.controller.set_status("Extraction completed successfully.")
            self.controller.log_operation(f"Extraction completed successfully: {result}")

        def on_error(exc: Exception) -> None:
            self._set_busy(False)
            self.status_var.set("Failed")
            self.controller.prompt_error("Extract Pages", str(exc))
            self.controller.set_status("Extraction failed.")
            self.controller.log_operation(f"Extraction failed: {exc}")

        self.controller.run_background_task(task, on_success, on_error)

    def _set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        self.extract_button.configure(state=state)

