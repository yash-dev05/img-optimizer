"""
Image processor for Image Optimizer.
Handles all image optimization operations using Pillow with multithreading.
"""

import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import traceback

import threading

from PIL import Image, ImageOps

# Supported image extensions
SUPPORTED_EXTENSIONS: Set[str] = {".jpg", ".jpeg", ".png", ".webp"}


class ProcessingState(Enum):
    """Processing state flags."""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


@dataclass
class ProcessingStats:
    """Statistics for the current processing session."""
    total_images: int = 0
    processed_images: int = 0
    skipped_images: int = 0
    failed_images: int = 0
    total_bytes_saved: int = 0
    elapsed_seconds: float = 0.0
    current_file: str = ""
    estimated_remaining: str = "Calculating..."
    errors: List[Tuple[str, str]] = field(default_factory=list)  # (file, error_message)


class ImageProcessor:
    """Core image optimization engine."""

    def __init__(
        self,
        max_resolution: int = 2000,
        jpeg_quality: int = 88,
        worker_threads: int = 4,
        output_format: str = "original",
        create_webp_copy: bool = False,
    ) -> None:
        """
        Initialize the image processor.

        Args:
            max_resolution: Maximum pixel dimension for the longest edge.
            jpeg_quality: JPEG quality (1-100).
            worker_threads: Number of concurrent worker threads.
            output_format: Output format ('original', 'jpeg', 'png', 'webp').
            create_webp_copy: Whether to also generate a WEBP copy.
        """
        self.max_resolution: int = max(max_resolution, 100)
        self.jpeg_quality: int = max(1, min(100, jpeg_quality))
        self.worker_threads: int = max(1, min(16, worker_threads))
        self.output_format: str = output_format
        self.create_webp_copy: bool = create_webp_copy

        self.state: ProcessingState = ProcessingState.IDLE
        self.stats: ProcessingStats = ProcessingStats()
        self._start_time: float = 0.0
        self._futures: List = []
        self._executor: Optional[ThreadPoolExecutor] = None
        self._pause_event = threading.Event()
        self._pause_event.set()  # Not paused initially

    def _scan_images(self, input_folder: str) -> List[Tuple[str, str, str]]:
        """
        Recursively scan input folder for supported images.

        Returns:
            List of tuples: (source_path, relative_path, filename)
        """
        images: List[Tuple[str, str, str]] = []
        input_path = Path(input_folder)

        if not input_path.exists():
            return images

        for file_path in input_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                relative = file_path.relative_to(input_path)
                images.append((
                    str(file_path),
                    str(relative.parent) if str(relative.parent) != "." else "",
                    file_path.name,
                ))

        # Sort for consistent ordering
        images.sort(key=lambda x: x[1] + "/" + x[2])
        return images

    def _get_output_path(
        self,
        relative_dir: str,
        filename: str,
        output_folder: str,
        input_folder: str,
    ) -> Tuple[str, Optional[str]]:
        """
        Determine output paths for an image.

        Returns:
            Tuple of (primary_output_path, webp_output_path or None)
        """
        stem, ext = os.path.splitext(filename)
        ext = ext.lower()

        # Build the output directory preserving folder structure
        if relative_dir:
            out_dir = Path(output_folder) / relative_dir
        else:
            out_dir = Path(output_folder)

        os.makedirs(str(out_dir), exist_ok=True)

        # Determine output format
        fmt = self.output_format
        if fmt == "original":
            fmt_map = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
            out_ext = ext
        else:
            fmt_map = {"jpeg": "jpeg", "png": "png", "webp": "webp"}
            out_ext = f".{fmt}"

        primary_path = str(out_dir / f"{stem}{out_ext}")
        webp_path = None

        if self.create_webp_copy and fmt_map.get(ext.replace(".", ""), "jpeg") != "webp":
            webp_path = str(out_dir / f"{stem}.webp")

        return primary_path, webp_path

    def _optimize_image(self, source_path: str, output_path: str) -> Tuple[int, int, Optional[str]]:
        """
        Optimize a single image.

        Args:
            source_path: Path to source image.
            output_path: Path for the optimized output.

        Returns:
            Tuple of (original_size, new_size, error_message_or_None)
        """
        try:
            original_size = os.path.getsize(source_path)

            with Image.open(source_path) as img:
                # Auto-rotate using EXIF
                try:
                    img = ImageOps.exif_transpose(img)
                except Exception:
                    pass  # Ignore EXIF errors

                # Convert to RGB if saving as JPEG
                out_ext = os.path.splitext(output_path)[1].lower()
                if out_ext in (".jpg", ".jpeg") and img.mode in ("RGBA", "P", "LA"):
                    # Create white background for transparency
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode == "RGBA":
                        background.paste(img, mask=img.split()[3])
                    elif img.mode == "P":
                        img = img.convert("RGBA")
                        background.paste(img, mask=img.split()[3])
                    elif img.mode == "LA":
                        background.paste(img.convert("RGBA"), mask=img.split()[1])
                    img = background

                # Resize if needed
                if max(img.width, img.height) > self.max_resolution:
                    ratio = self.max_resolution / max(img.width, img.height)
                    new_width = int(img.width * ratio)
                    new_height = int(img.height * ratio)
                    img = img.resize((new_width, new_height), Image.LANCZOS)

                # Strip metadata by re-saving without EXIF
                save_kwargs: Dict = {}

                if out_ext in (".jpg", ".jpeg"):
                    save_kwargs["quality"] = self.jpeg_quality
                    save_kwargs["optimize"] = True
                    # Save as JPEG
                    if img.mode != "RGB":
                        img = img.convert("RGB")
                    img.save(output_path, "JPEG", **save_kwargs)
                elif out_ext == ".png":
                    save_kwargs["optimize"] = True
                    img.save(output_path, "PNG", **save_kwargs)
                elif out_ext == ".webp":
                    save_kwargs["quality"] = self.jpeg_quality
                    img.save(output_path, "WEBP", **save_kwargs)
                else:
                    img.save(output_path)

            new_size = os.path.getsize(output_path)
            return original_size, new_size, None

        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            return 0, 0, error_msg

    def process_folder(
        self,
        input_folder: str,
        output_folder: str,
        progress_callback: Optional[Callable[[ProcessingStats], None]] = None,
        completion_callback: Optional[Callable[[], None]] = None,
    ) -> None:
        """
        Process all images in the input folder recursively.

        Args:
            input_folder: Input directory path.
            output_folder: Output directory path.
            progress_callback: Called after each image with current stats.
            completion_callback: Called when processing completes.
        """
        if self.state == ProcessingState.RUNNING:
            return

        # Reset state
        self.state = ProcessingState.RUNNING
        self.stats = ProcessingStats()
        self._pause_event.set()
        self._start_time = time.time()

        # Scan for images
        images = self._scan_images(input_folder)
        self.stats.total_images = len(images)

        if not images:
            self.state = ProcessingState.COMPLETED
            if progress_callback:
                progress_callback(self.stats)
            if completion_callback:
                completion_callback()
            return

        # Report initial state
        if progress_callback:
            progress_callback(self.stats)

        # Process with thread pool
        self._executor = ThreadPoolExecutor(max_workers=self.worker_threads)
        futures = []

        for source_path, relative_dir, filename in images:
            primary_path, webp_path = self._get_output_path(
                relative_dir, filename, output_folder, input_folder
            )

            # Submit primary optimization task
            future = self._executor.submit(
                self._process_single_image,
                source_path,
                primary_path,
                webp_path,
                filename,
                relative_dir,
            )
            futures.append(future)

        self._futures = futures

        try:
            for future in as_completed(futures):
                if self.state == ProcessingState.CANCELLED:
                    break

                # Wait if paused
                self._pause_event.wait()

                if self.state == ProcessingState.CANCELLED:
                    break

                try:
                    result = future.result()
                    if result:
                        orig_size, new_size, error = result
                        if error:
                            self.stats.failed_images += 1
                            self.stats.errors.append((f"{relative_dir}/{filename}", error))
                        else:
                            self.stats.processed_images += 1
                            if orig_size > new_size:
                                self.stats.total_bytes_saved += (orig_size - new_size)
                except Exception as e:
                    self.stats.failed_images += 1
                    self.stats.errors.append(("unknown", str(e)))

                # Update elapsed time
                self.stats.elapsed_seconds = time.time() - self._start_time

                # Calculate estimated remaining time
                if self.stats.processed_images > 0 and self.stats.processed_images < self.stats.total_images:
                    avg_time = self.stats.elapsed_seconds / self.stats.processed_images
                    remaining = avg_time * (self.stats.total_images - self.stats.processed_images)
                    if remaining < 60:
                        self.stats.estimated_remaining = f"{remaining:.0f}s"
                    else:
                        self.stats.estimated_remaining = f"{remaining / 60:.1f}m"
                elif self.stats.processed_images >= self.stats.total_images:
                    self.stats.estimated_remaining = "0s"
                else:
                    self.stats.estimated_remaining = "Calculating..."

                if progress_callback:
                    progress_callback(self.stats)

        except Exception as e:
            self.stats.errors.append(("system", str(e)))
            if progress_callback:
                progress_callback(self.stats)

        finally:
            if self._executor:
                self._executor.shutdown(wait=False)
                self._executor = None

            if self.state != ProcessingState.CANCELLED:
                self.state = ProcessingState.COMPLETED
            self.stats.elapsed_seconds = time.time() - self._start_time

            if progress_callback:
                progress_callback(self.stats)
            if completion_callback:
                completion_callback()

    def _process_single_image(
        self,
        source_path: str,
        primary_path: str,
        webp_path: Optional[str],
        filename: str,
        relative_dir: str,
    ) -> Tuple[int, int, Optional[str]]:
        """
        Process a single image and optionally create a WEBP copy.

        Returns:
            Tuple of (original_size, new_size, error_message_or_None)
        """
        self.stats.current_file = f"{relative_dir}/{filename}" if relative_dir else filename

        # Optimize the primary image
        orig_size, new_size, error = self._optimize_image(source_path, primary_path)
        if error:
            return orig_size, new_size, error

        # Optionally create WEBP copy
        if webp_path and self.create_webp_copy:
            # Re-open the optimized image to create WEBP
            try:
                with Image.open(primary_path) as img:
                    # Convert to RGB for WEBP
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    img.save(webp_path, "WEBP", quality=self.jpeg_quality)
            except Exception as e:
                # WEBP copy failure is non-fatal
                pass

        return orig_size, new_size, None

    def pause(self) -> None:
        """Pause processing."""
        if self.state == ProcessingState.RUNNING:
            self.state = ProcessingState.PAUSED
            self._pause_event.clear()

    def resume(self) -> None:
        """Resume processing."""
        if self.state == ProcessingState.PAUSED:
            self.state = ProcessingState.RUNNING
            self._pause_event.set()

    def cancel(self) -> None:
        """Cancel processing."""
        self.state = ProcessingState.CANCELLED
        self._pause_event.set()  # Unblock any paused threads
        if self._executor:
            self._executor.shutdown(wait=False)
            self._executor = None


