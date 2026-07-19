"""
Main application UI for Image Optimizer.
Built with CustomTkinter for a modern dark-themed interface.
"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional
from datetime import timedelta
import time

import customtkinter as ctk

from processor import ImageProcessor, ProcessingState, ProcessingStats
from settings import Settings

# Configure CustomTkinter appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ImageOptimizerApp:
    """Main application window for Image Optimizer."""

    def __init__(self) -> None:
        """Initialize the application window and components."""
        self.settings: Settings = Settings()
        self.processor: Optional[ImageProcessor] = None

        # Folder paths
        self.input_folder: str = ""
        self.output_folder: str = ""

        # Processing thread reference
        self._processing_thread: Optional[threading.Thread] = None

        # Build UI
        self._build_ui()

    def _build_ui(self) -> None:
        """Construct the main user interface."""
        self.root = ctk.CTk()
        self.root.title("Image Optimizer")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # Configure grid layout
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(3, weight=1)

        # ===== Header =====
        self._create_header()

        # ===== Folder Selection =====
        self._create_folder_selection()

        # ===== Control Buttons =====
        self._create_control_buttons()

        # ===== Progress Section =====
        self._create_progress_section()

        # ===== Status & Stats =====
        self._create_status_section()

        # ===== Error Log =====
        self._create_error_log()

        # Bind keyboard shortcuts
        self.root.bind("<Control-o>", lambda e: self._select_input_folder())
        self.root.bind("<Control-s>", lambda e: self._select_output_folder())
        self.root.bind("<Control-p>", lambda e: self._start_processing())
        self.root.bind("<Control-Escape>", lambda e: self._cancel_processing())

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_header(self) -> None:
        """Create the application header."""
        header_frame = ctk.CTkFrame(self.root, corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="Image Optimizer",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("#1a73e8", "#4a9eff"),
        ).grid(row=0, column=0, pady=(15, 5))

        ctk.CTkLabel(
            header_frame,
            text="Optimize thousands of images in one click",
            font=ctk.CTkFont(size=13),
            text_color=("gray40", "gray60"),
        ).grid(row=1, column=0, pady=(0, 15))

        # Separator
        ctk.CTkFrame(header_frame, height=2, fg_color=("#1a73e8", "#4a9eff")).grid(
            row=2, column=0, sticky="ew", padx=20
        )

    def _create_folder_selection(self) -> None:
        """Create input/output folder selection section."""
        folder_frame = ctk.CTkFrame(self.root)
        folder_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(15, 5))
        folder_frame.grid_columnconfigure(1, weight=1)

        # ===== Input Folder =====
        ctk.CTkLabel(
            folder_frame,
            text="Input Folder",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=(15, 10), pady=(15, 5))

        input_row = ctk.CTkFrame(folder_frame, fg_color="transparent")
        input_row.grid(row=1, column=0, columnspan=3, sticky="ew", padx=15, pady=(0, 10))
        input_row.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(
            input_row,
            placeholder_text="Select input folder containing images...",
            height=38,
        )
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.input_button = ctk.CTkButton(
            input_row,
            text="Browse",
            width=100,
            height=38,
            command=self._select_input_folder,
        )
        self.input_button.grid(row=0, column=1, padx=0)

        # ===== Output Folder =====
        ctk.CTkLabel(
            folder_frame,
            text="Output Folder",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=2, column=0, sticky="w", padx=(15, 10), pady=(5, 5))

        output_row = ctk.CTkFrame(folder_frame, fg_color="transparent")
        output_row.grid(row=3, column=0, columnspan=3, sticky="ew", padx=15, pady=(0, 15))
        output_row.grid_columnconfigure(0, weight=1)

        self.output_entry = ctk.CTkEntry(
            output_row,
            placeholder_text="Select output folder for optimized images...",
            height=38,
        )
        self.output_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.output_button = ctk.CTkButton(
            output_row,
            text="Browse",
            width=100,
            height=38,
            command=self._select_output_folder,
        )
        self.output_button.grid(row=0, column=1, padx=0)

    def _create_control_buttons(self) -> None:
        """Create the main control buttons and settings button."""
        button_frame = ctk.CTkFrame(self.root)
        button_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=5)
        button_frame.grid_columnconfigure(tuple(range(7)), weight=1)

        # Start / Process button
        self.start_button = ctk.CTkButton(
            button_frame,
            text="▶ Start Processing",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#2e7d32", "#1b5e20"),
            hover_color=("#1b5e20", "#0d3b0d"),
            command=self._start_processing,
        )
        self.start_button.grid(row=0, column=0, columnspan=2, padx=5, pady=10, sticky="ew")

        # Pause / Resume button
        self.pause_button = ctk.CTkButton(
            button_frame,
            text="⏸ Pause",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#f57c00", "#e65100"),
            hover_color=("#e65100", "#bf360c"),
            command=self._toggle_pause,
            state="disabled",
        )
        self.pause_button.grid(row=0, column=2, columnspan=2, padx=5, pady=10, sticky="ew")

        # Cancel button
        self.cancel_button = ctk.CTkButton(
            button_frame,
            text="✖ Cancel",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#c62828", "#b71c1c"),
            hover_color=("#b71c1c", "#8e0000"),
            command=self._cancel_processing,
            state="disabled",
        )
        self.cancel_button.grid(row=0, column=4, columnspan=2, padx=5, pady=10, sticky="ew")

        # Settings button
        self.settings_button = ctk.CTkButton(
            button_frame,
            text="⚙ Settings",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#455a64", "#37474f"),
            hover_color=("#37474f", "#263238"),
            command=self._open_settings,
        )
        self.settings_button.grid(row=0, column=6, padx=5, pady=10, sticky="ew")

    def _create_progress_section(self) -> None:
        """Create the progress bar and current file display."""
        progress_frame = ctk.CTkFrame(self.root)
        progress_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=5)
        progress_frame.grid_columnconfigure(0, weight=1)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            progress_frame,
            height=22,
            corner_radius=8,
        )
        self.progress_bar.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        self.progress_bar.set(0)

        # Current file label
        self.current_file_label = ctk.CTkLabel(
            progress_frame,
            text="Ready to optimize",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray60"),
            anchor="w",
        )
        self.current_file_label.grid(row=1, column=0, sticky="w", padx=15, pady=(0, 15))

    def _create_status_section(self) -> None:
        """Create the status/stats information section."""
        self.stats_frame = ctk.CTkFrame(self.root)
        self.stats_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=5)
        self.stats_frame.grid_columnconfigure(tuple(range(4)), weight=1)

        # Stats labels
        self.stats_labels = {}
        stats_config = [
            ("processed", "Processed", "0 / 0"),
            ("elapsed", "Elapsed", "00:00"),
            ("remaining", "Remaining", "--:--"),
            ("saved", "Saved", "0 B"),
        ]

        stat_font = ctk.CTkFont(size=13)
        value_font = ctk.CTkFont(size=16, weight="bold")

        for i, (key, label, default) in enumerate(stats_config):
            frame = ctk.CTkFrame(self.stats_frame, fg_color=("gray90", "gray20"))
            frame.grid(row=0, column=i, padx=8, pady=12, sticky="nsew")
            frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                frame,
                text=label,
                font=stat_font,
                text_color=("gray40", "gray60"),
            ).grid(row=0, column=0, pady=(8, 2))

            value_label = ctk.CTkLabel(
                frame,
                text=default,
                font=value_font,
            )
            value_label.grid(row=1, column=0, pady=(0, 8))
            self.stats_labels[key] = value_label

    def _create_error_log(self) -> None:
        """Create the error log panel."""
        log_frame = ctk.CTkFrame(self.root)
        log_frame.grid(row=5, column=0, sticky="nsew", padx=20, pady=(5, 15))
        log_frame.grid_rowconfigure(1, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)

        # Log header
        log_header = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 0))
        log_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            log_header,
            text="Error Log",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.clear_log_button = ctk.CTkButton(
            log_header,
            text="Clear",
            width=60,
            height=24,
            font=ctk.CTkFont(size=11),
            command=self._clear_error_log,
        )
        self.clear_log_button.grid(row=0, column=1, padx=5)

        # Log text area
        self.log_text = ctk.CTkTextbox(
            log_frame,
            height=120,
            font=ctk.CTkFont(size=11, family="Consolas"),
            wrap="word",
        )
        self.log_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.log_text.insert("1.0", "No errors yet.\n")
        self.log_text.configure(state="disabled")

    # ===== Event Handlers =====

    def _select_input_folder(self) -> None:
        """Open folder dialog to select input folder."""
        folder = filedialog.askdirectory(title="Select Input Folder with Images")
        if folder:
            self.input_folder = folder
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, folder)

    def _select_output_folder(self) -> None:
        """Open folder dialog to select output folder."""
        folder = filedialog.askdirectory(title="Select Output Folder for Optimized Images")
        if folder:
            self.output_folder = folder
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, folder)

    def _start_processing(self) -> None:
        """Start the image processing operation."""
        input_folder = self.input_entry.get().strip()
        output_folder = self.output_entry.get().strip()

        # Validate inputs
        if not input_folder:
            messagebox.showerror("Error", "Please select an input folder.")
            return
        if not output_folder:
            messagebox.showerror("Error", "Please select an output folder.")
            return
        if not os.path.isdir(input_folder):
            messagebox.showerror("Error", "Input folder does not exist.")
            return
        if input_folder == output_folder:
            messagebox.showerror("Error", "Input and output folders must be different.")
            return

        # Check if output folder is inside input folder (would cause recursive issues)
        try:
            if os.path.commonpath([input_folder, output_folder]) == input_folder:
                if not messagebox.askyesno(
                    "Warning",
                    "Output folder is inside the input folder. "
                    "This may cause unexpected results. Continue?"
                ):
                    return
        except ValueError:
            pass  # Different drives on Windows

        # Create output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)

        # Update UI state
        self._set_processing_state(True)

        # Clear error log
        self._clear_error_log()

        # Reset progress
        self.progress_bar.set(0)
        self.current_file_label.configure(text="Scanning images...")
        self._update_stats(0, 0, 0, 0, 0)

        # Create processor with current settings
        self.processor = ImageProcessor(
            max_resolution=self.settings.max_resolution,
            jpeg_quality=self.settings.jpeg_quality,
            worker_threads=self.settings.worker_threads,
            output_format=self.settings.output_format,
            create_webp_copy=self.settings.create_webp_copy,
        )

        # Run processing in a separate thread
        self._processing_thread = threading.Thread(
            target=self.processor.process_folder,
            args=(
                input_folder,
                output_folder,
                self._on_progress_update,
                self._on_processing_complete,
            ),
            daemon=True,
        )
        self._processing_thread.start()

    def _on_progress_update(self, stats: ProcessingStats) -> None:
        """Callback for processing progress updates."""
        # Schedule UI update on main thread
        self.root.after(0, self._update_ui_from_stats, stats)

    def _update_ui_from_stats(self, stats: ProcessingStats) -> None:
        """Update UI elements from processing stats (called on main thread)."""
        total = stats.total_images
        processed = stats.processed_images
        failed = stats.failed_images

        # Update progress bar
        if total > 0:
            progress = processed / total
        else:
            progress = 0
        self.progress_bar.set(progress)

        # Update current file label
        if stats.current_file:
            self.current_file_label.configure(text=f"Processing: {stats.current_file}")

        # Update stats
        elapsed_str = str(timedelta(seconds=int(stats.elapsed_seconds)))
        remaining_str = stats.estimated_remaining

        # Format bytes saved
        saved_bytes = stats.total_bytes_saved
        if saved_bytes < 1024:
            saved_str = f"{saved_bytes} B"
        elif saved_bytes < 1024 * 1024:
            saved_str = f"{saved_bytes / 1024:.1f} KB"
        else:
            saved_str = f"{saved_bytes / (1024 * 1024):.1f} MB"

        self._update_stats(processed, total, elapsed_str, remaining_str, saved_str)

        # Update error log if there are errors
        if stats.errors:
            for file_path, error_msg in stats.errors:
                self._append_error(f"[{file_path}] {error_msg}")
            stats.errors.clear()

        # Update button states if processing was cancelled externally
        if stats.processed_images >= stats.total_images and self.start_button.cget("state") == "disabled":
            # Auto-completed check
            pass

    def _update_stats(
        self,
        processed: int,
        total: int,
        elapsed: str,
        remaining: str,
        saved: str,
    ) -> None:
        """Update the statistics display labels."""
        self.stats_labels["processed"].configure(text=f"{processed} / {total}")
        self.stats_labels["elapsed"].configure(text=elapsed)
        self.stats_labels["remaining"].configure(text=remaining)
        self.stats_labels["saved"].configure(text=saved)

    def _on_processing_complete(self) -> None:
        """Callback when processing completes."""
        self.root.after(0, self._handle_completion)

    def _handle_completion(self) -> None:
        """Handle processing completion on the main thread."""
        if self.processor:
            stats = self.processor.stats
            self._update_ui_from_stats(stats)

        # Update button states
        self._set_processing_state(False)
        self.current_file_label.configure(text="Processing complete!")

        # Show completion message
        if self.processor:
            stats = self.processor.stats
            if stats.processed_images > 0:
                saved_bytes = stats.total_bytes_saved
                if saved_bytes < 1024:
                    saved_str = f"{saved_bytes} B"
                elif saved_bytes < 1024 * 1024:
                    saved_str = f"{saved_bytes / 1024:.1f} KB"
                else:
                    saved_str = f"{saved_bytes / (1024 * 1024):.1f} MB"

                messagebox.showinfo(
                    "Complete",
                    f"Successfully processed {stats.processed_images} images.\n"
                    f"Failed: {stats.failed_images}\n"
                    f"Space saved: {saved_str}"
                )
            else:
                messagebox.showinfo(
                    "Complete",
                    "No images were processed. Check that the input folder "
                    "contains supported image files (JPG, PNG, WEBP)."
                )

    def _toggle_pause(self) -> None:
        """Toggle between pause and resume."""
        if not self.processor:
            return

        if self.processor.state == ProcessingState.RUNNING:
            self.processor.pause()
            self.pause_button.configure(text="▶ Resume", fg_color=("#2e7d32", "#1b5e20"))
            self.current_file_label.configure(text="⏸ Paused")
        elif self.processor.state == ProcessingState.PAUSED:
            self.processor.resume()
            self.pause_button.configure(text="⏸ Pause", fg_color=("#f57c00", "#e65100"))
            self.current_file_label.configure(text="Resuming...")

    def _cancel_processing(self) -> None:
        """Cancel the current processing operation."""
        if self.processor:
            self.processor.cancel()
            self._set_processing_state(False)
            self.current_file_label.configure(text="Cancelled")
            self.progress_bar.set(0)

    def _set_processing_state(self, is_processing: bool) -> None:
        """Update UI element states based on processing status."""
        if is_processing:
            self.start_button.configure(state="disabled", text="■ Processing...")
            self.pause_button.configure(state="normal", text="⏸ Pause")
            self.cancel_button.configure(state="normal")
            self.settings_button.configure(state="disabled")
            self.input_button.configure(state="disabled")
            self.output_button.configure(state="disabled")
        else:
            self.start_button.configure(state="normal", text="▶ Start Processing")
            self.pause_button.configure(state="disabled", text="⏸ Pause")
            self.cancel_button.configure(state="disabled")
            self.settings_button.configure(state="normal")
            self.input_button.configure(state="normal")
            self.output_button.configure(state="normal")

    def _open_settings(self) -> None:
        """Open the settings dialog."""
        SettingsDialog(self.root, self.settings)

    def _clear_error_log(self) -> None:
        """Clear the error log text area."""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.insert("1.0", "No errors yet.\n")
        self.log_text.configure(state="disabled")

    def _append_error(self, message: str) -> None:
        """Append an error message to the log."""
        self.log_text.configure(state="normal")
        # Remove "No errors yet." if present
        if self.log_text.get("1.0", "1.15").strip() == "No errors yet.":
            self.log_text.delete("1.0", "end")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _on_close(self) -> None:
        """Handle window close event."""
        if self.processor and self.processor.state == ProcessingState.RUNNING:
            if messagebox.askyesno("Quit", "Processing is still running. Are you sure you want to quit?"):
                self.processor.cancel()
                self.root.destroy()
        else:
            self.root.destroy()

    def run(self) -> None:
        """Start the application main loop."""
        self.root.mainloop()


class SettingsDialog:
    """Settings dialog window."""

    def __init__(self, parent: ctk.CTkToplevel, settings: Settings) -> None:
        """
        Initialize the settings dialog.

        Args:
            parent: Parent window.
            settings: Settings instance to modify.
        """
        self.settings = settings

        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x580")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center on parent
        self.dialog.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_w = parent.winfo_width()
        parent_h = parent.winfo_height()
        x = parent_x + (parent_w - 500) // 2
        y = parent_y + (parent_h - 580) // 2
        self.dialog.geometry(f"+{x}+{y}")

        self._build_ui()

    def _build_ui(self) -> None:
        """Build the settings dialog UI."""
        main_frame = ctk.CTkScrollableFrame(
            self.dialog,
            width=460,
            height=480,
        )
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)
        main_frame.grid_columnconfigure(1, weight=1)

        row = 0

        # ===== Maximum Resolution =====
        ctk.CTkLabel(
            main_frame,
            text="Maximum Resolution (px)",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=row, column=0, sticky="w", pady=(10, 5))
        row += 1

        resolution_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        resolution_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        resolution_frame.grid_columnconfigure(0, weight=1)

        self.resolution_var = ctk.StringVar(value=str(self.settings.max_resolution))
        ctk.CTkEntry(
            resolution_frame,
            textvariable=self.resolution_var,
            height=35,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkLabel(
            resolution_frame,
            text="(100 - 10000)",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray60"),
        ).grid(row=0, column=1, sticky="w")
        row += 1

        # ===== JPEG Quality =====
        ctk.CTkLabel(
            main_frame,
            text="JPEG Quality",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=row, column=0, sticky="w", pady=(15, 5))
        row += 1

        self.quality_var = ctk.IntVar(value=self.settings.jpeg_quality)
        quality_slider = ctk.CTkSlider(
            main_frame,
            from_=1,
            to=100,
            number_of_steps=99,
            variable=self.quality_var,
            height=20,
        )
        quality_slider.grid(row=row, column=0, sticky="ew", padx=(0, 10))

        self.quality_label = ctk.CTkLabel(
            main_frame,
            text=str(self.settings.jpeg_quality),
            font=ctk.CTkFont(size=13),
            width=40,
        )
        self.quality_label.grid(row=row, column=1, sticky="w")

        def update_quality_label(value):
            self.quality_label.configure(text=str(int(value)))

        quality_slider.configure(command=update_quality_label)
        row += 1

        # ===== Worker Threads =====
        ctk.CTkLabel(
            main_frame,
            text="Worker Threads",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=row, column=0, sticky="w", pady=(15, 5))
        row += 1

        threads_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        threads_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        threads_frame.grid_columnconfigure(0, weight=1)

        self.threads_var = ctk.StringVar(value=str(self.settings.worker_threads))
        ctk.CTkEntry(
            threads_frame,
            textvariable=self.threads_var,
            height=35,
            width=80,
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))

        ctk.CTkLabel(
            threads_frame,
            text="(1 - 16)",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray60"),
        ).grid(row=0, column=1, sticky="w")
        row += 1

        # ===== Output Format =====
        ctk.CTkLabel(
            main_frame,
            text="Output Format",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=row, column=0, sticky="w", pady=(15, 5))
        row += 1

        formats = ["original", "jpeg", "png", "webp"]
        current_fmt = self.settings.output_format
        initial_idx = formats.index(current_fmt) if current_fmt in formats else 0

        self.format_var = ctk.StringVar(value=current_fmt)
        self.format_combo = ctk.CTkOptionMenu(
            main_frame,
            values=formats,
            variable=self.format_var,
            height=35,
        )
        self.format_combo.grid(row=row, column=0, sticky="w", padx=(0, 10))
        row += 1

        # ===== Create WEBP Copy =====
        self.webp_copy_var = ctk.BooleanVar(value=self.settings.create_webp_copy)
        self.webp_check = ctk.CTkCheckBox(
            main_frame,
            text="Create WEBP Copy (saves additional .webp file for each image)",
            variable=self.webp_copy_var,
            font=ctk.CTkFont(size=12),
        )
        self.webp_check.grid(row=row, column=0, columnspan=2, sticky="w", pady=(15, 5))
        row += 1

        # ===== Buttons =====
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.grid(row=row, column=0, columnspan=2, pady=(20, 5))
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            button_frame,
            text="Save",
            height=38,
            command=self._save_settings,
        ).grid(row=0, column=0, padx=5)

        ctk.CTkButton(
            button_frame,
            text="Reset Defaults",
            height=38,
            fg_color=("#455a64", "#37474f"),
            hover_color=("#37474f", "#263238"),
            command=self._reset_defaults,
        ).grid(row=0, column=1, padx=5)

        ctk.CTkButton(
            button_frame,
            text="Cancel",
            height=38,
            fg_color=("#c62828", "#b71c1c"),
            hover_color=("#b71c1c", "#8e0000"),
            command=self.dialog.destroy,
        ).grid(row=0, column=2, padx=5)

    def _save_settings(self) -> None:
        """Validate and save settings."""
        try:
            # Validate resolution
            resolution = int(self.resolution_var.get())
            if resolution < 100 or resolution > 10000:
                messagebox.showerror("Invalid", "Resolution must be between 100 and 10000.")
                return

            # Validate threads
            threads = int(self.threads_var.get())
            if threads < 1 or threads > 16:
                messagebox.showerror("Invalid", "Threads must be between 1 and 16.")
                return

            # Save all settings
            self.settings.max_resolution = resolution
            self.settings.jpeg_quality = int(self.quality_var.get())
            self.settings.worker_threads = threads
            self.settings.output_format = self.format_var.get()
            self.settings.create_webp_copy = bool(self.webp_copy_var.get())

            self.dialog.destroy()

        except ValueError:
            messagebox.showerror("Invalid", "Please enter valid numeric values.")

    def _reset_defaults(self) -> None:
        """Reset settings to factory defaults."""
        if messagebox.askyesno("Reset", "Reset all settings to default values?"):
            self.settings.reset_to_defaults()
            # Update UI
            self.resolution_var.set(str(self.settings.max_resolution))
            self.quality_var.set(self.settings.jpeg_quality)
            self.quality_label.configure(text=str(self.settings.jpeg_quality))
            self.threads_var.set(str(self.settings.worker_threads))
            self.format_var.set(self.settings.output_format)
            self.webp_copy_var.set(self.settings.create_webp_copy)