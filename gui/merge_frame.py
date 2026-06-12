"""Merge PDFs screen."""
from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import TYPE_CHECKING, List

from utils.pdf_merger import PDFMergeError, merge_pdfs

if TYPE_CHECKING:
    from main import PDFUtilityTool


class MergeFrame(ttk.Frame):
    """Interface for selecting multiple PDFs and merging them together."""

    default_status = "Select PDF files to merge."

    def __init__(self, parent: ttk.Widget, controller: "PDFUtilityTool") -> None:
        super().__init__(parent, style="App.TFrame")
        self.controller = controller
        self.files: list[str] = []
        self._build_frame()

    def _build_frame(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Merge PDFs", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Combine multiple PDF documents in the order they appear below.",
            style="Body.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        body = ttk.Frame(self, style="Card.TFrame", padding=18)
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        controls = ttk.Frame(body, style="Card.TFrame")
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(0, weight=1)

        ttk.Label(controls, text="Selected Files", style="CardHeader.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(controls, text="Add PDFs", style="Primary.TButton", command=self.add_files).grid(
            row=0, column=1, padx=(8, 0), sticky="e"
        )
        ttk.Button(controls, text="Clear All", style="Secondary.TButton", command=self.clear_files).grid(
            row=0, column=2, padx=(8, 0), sticky="e"
        )

        list_container = ttk.Frame(body, style="Card.TFrame")
        list_container.grid(row=1, column=0, sticky="nsew", pady=(14, 12))
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)

        self.file_listbox = tk.Listbox(
            list_container,
            selectmode=tk.EXTENDED,
            activestyle="none",
            background="white",
            foreground="#0F172A",
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            relief="flat",
            font=("Segoe UI", 10),
        )
        self.file_listbox.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.file_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.file_listbox.configure(yscrollcommand=scrollbar.set)

        drop_hint = ttk.Label(
            body,
            text="Tip: drag PDF files into the list when drag-and-drop support is available.",
            style="Body.TLabel",
        )
        drop_hint.grid(row=2, column=0, sticky="w")

        action_bar = ttk.Frame(body, style="Card.TFrame")
        action_bar.grid(row=3, column=0, sticky="ew", pady=(16, 0))
        action_bar.columnconfigure(0, weight=1)
        ttk.Button(action_bar, text="Remove Selected", style="Secondary.TButton", command=self.remove_selected).grid(
            row=0, column=0, sticky="w"
        )
        self.merge_button = ttk.Button(action_bar, text="Merge PDFs", style="Primary.TButton", command=self.merge_files)
        self.merge_button.grid(row=0, column=1, sticky="e")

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
        self.progress_label = tk.StringVar(value="Idle")
        ttk.Label(progress_container, textvariable=self.progress_label, style="Status.TLabel").grid(
            row=1, column=0, sticky="w", pady=(6, 0)
        )

        if self.controller.dnd_available:
            try:
                self.file_listbox.drop_target_register("DND_FILES")
                self.file_listbox.dnd_bind("<Drop>", self._handle_drop)  # type: ignore[attr-defined]
            except Exception:
                self.controller.log_operation("Drag-and-drop binding could not be configured for the merge list.")

    def _handle_drop(self, event: tk.Event) -> None:
        data = self.file_listbox.tk.splitlist(event.data)
        self.add_files_from_paths(list(data))

    def add_files(self) -> None:
        """Prompt the user to select one or more PDFs."""

        selected_files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        self.add_files_from_paths(list(selected_files))

    def add_files_from_paths(self, paths: List[str]) -> None:
        """Add files to the list while preventing duplicates."""

        added_count = 0
        duplicate_count = 0
        invalid_count = 0
        for raw_path in paths:
            resolved_path = str(Path(raw_path).resolve())
            if not resolved_path.lower().endswith(".pdf"):
                invalid_count += 1
                continue
            if resolved_path in self.files:
                duplicate_count += 1
                continue
            self.files.append(resolved_path)
            self.file_listbox.insert(tk.END, Path(resolved_path).name)
            added_count += 1
            self.controller.log_operation(f"Selected file for merge: {resolved_path}")

        if added_count:
            self.set_status(f"Added {added_count} file(s) for merging.")
        elif duplicate_count:
            self.set_status("Duplicate files were ignored.")
        elif invalid_count:
            self.set_status("Only PDF files can be added.")

    def remove_selected(self) -> None:
        """Remove the selected rows from the merge list."""

        selected_indexes = list(self.file_listbox.curselection())
        if not selected_indexes:
            messagebox.showinfo("Remove File", "Select one or more files to remove.")
            return

        for index in reversed(selected_indexes):
            self.file_listbox.delete(index)
            del self.files[index]
        self.set_status("Selected file(s) removed.")

    def clear_files(self) -> None:
        """Clear the merge queue."""

        self.files.clear()
        self.file_listbox.delete(0, tk.END)
        self.progress_var.set(0)
        self.progress_label.set("Idle")
        self.set_status("Merge list cleared.")

    def merge_files(self) -> None:
        """Start the merge operation in a background thread."""

        if not self.files:
            self.controller.prompt_error("Merge PDFs", "No files selected for merging.")
            return

        output_file = filedialog.asksaveasfilename(
            title="Save merged PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="merged_document.pdf",
        )
        if not output_file:
            return

        self._set_busy(True)
        self.progress_var.set(0)
        self.progress_label.set("Starting merge...")
        self.controller.set_status("Merging PDF files...")
        self.controller.log_operation(f"Merge requested for {len(self.files)} file(s).")

        def task(progress_callback):
            return merge_pdfs(self.files, output_file, progress_callback)

        def on_success(result: object) -> None:
            self._set_busy(False)
            self.progress_var.set(100)
            self.progress_label.set("Completed")
            self.controller.prompt_success("Merge PDFs", f"Merged PDF saved successfully:\n{result}")
            self.controller.set_status("Merge completed successfully.")
            self.controller.log_operation(f"Merge completed successfully: {result}")

        def on_error(exc: Exception) -> None:
            self._set_busy(False)
            self.progress_label.set("Failed")
            self.controller.prompt_error("Merge PDFs", str(exc))
            self.controller.set_status("Merge failed.")
            self.controller.log_operation(f"Merge failed: {exc}")

        self.controller.run_background_task(task, on_success, on_error)

    def _set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        self.merge_button.configure(state=state)

    def set_status(self, message: str) -> None:
        self.progress_label.set(message)
        self.controller.set_status(message)
