"""
Settings manager for Image Optimizer.
Handles configuration persistence and default values.
"""

import json
import os
from typing import Any, Dict, Optional
from pathlib import Path


class Settings:
    """Manages application settings with JSON persistence."""

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "max_resolution": 2000,
        "jpeg_quality": 88,
        "worker_threads": 4,
        "output_format": "original",
        "keep_original_format": True,
        "create_webp_copy": False,
    }

    SETTINGS_FILE: str = "settings.json"

    def __init__(self) -> None:
        """Initialize settings with defaults, then load saved values."""
        self._settings: Dict[str, Any] = self.DEFAULT_SETTINGS.copy()
        self._load()

    def _get_settings_path(self) -> str:
        """Get the path to the settings file in the user's app data directory."""
        if os.name == "nt":
            base = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
        else:
            base = os.path.expanduser("~")
        app_dir = os.path.join(base, "ImageOptimizer")
        os.makedirs(app_dir, exist_ok=True)
        return os.path.join(app_dir, self.SETTINGS_FILE)

    def _load(self) -> None:
        """Load settings from the JSON file."""
        path = self._get_settings_path()
        try:
            with open(path, "r", encoding="utf-8") as f:
                saved = json.load(f)
                # Merge saved values with defaults (only valid keys)
                for key in self.DEFAULT_SETTINGS:
                    if key in saved:
                        self._settings[key] = saved[key]
        except (FileNotFoundError, json.JSONDecodeError):
            pass  # Use defaults

    def save(self) -> None:
        """Save current settings to the JSON file."""
        path = self._get_settings_path()
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=2)
        except IOError as e:
            print(f"Failed to save settings: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value by key."""
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a setting value and persist."""
        if key in self.DEFAULT_SETTINGS:
            self._settings[key] = value
            self.save()

    @property
    def max_resolution(self) -> int:
        """Maximum resolution (longest edge) in pixels."""
        return int(self._settings.get("max_resolution", 2000))

    @max_resolution.setter
    def max_resolution(self, value: int) -> None:
        self.set("max_resolution", max(100, min(10000, value)))

    @property
    def jpeg_quality(self) -> int:
        """JPEG output quality (1-100)."""
        return int(self._settings.get("jpeg_quality", 88))

    @jpeg_quality.setter
    def jpeg_quality(self, value: int) -> None:
        self.set("jpeg_quality", max(1, min(100, value)))

    @property
    def worker_threads(self) -> int:
        """Number of worker threads for parallel processing."""
        return int(self._settings.get("worker_threads", 4))

    @worker_threads.setter
    def worker_threads(self, value: int) -> None:
        self.set("worker_threads", max(1, min(16, value)))

    @property
    def output_format(self) -> str:
        """Output format: 'original', 'jpeg', 'png', 'webp'."""
        return str(self._settings.get("output_format", "original"))

    @output_format.setter
    def output_format(self, value: str) -> None:
        valid = ["original", "jpeg", "png", "webp"]
        if value in valid:
            self.set("output_format", value)

    @property
    def keep_original_format(self) -> bool:
        """Whether to keep the original format when output format is 'original'."""
        return bool(self._settings.get("keep_original_format", True))

    @keep_original_format.setter
    def keep_original_format(self, value: bool) -> None:
        self.set("keep_original_format", bool(value))

    @property
    def create_webp_copy(self) -> bool:
        """Whether to also create a WEBP copy of each image."""
        return bool(self._settings.get("create_webp_copy", False))

    @create_webp_copy.setter
    def create_webp_copy(self, value: bool) -> None:
        self.set("create_webp_copy", bool(value))

    def reset_to_defaults(self) -> None:
        """Reset all settings to default values."""
        self._settings = self.DEFAULT_SETTINGS.copy()
        self.save()

    def get_all(self) -> Dict[str, Any]:
        """Get a copy of all settings."""
        return self._settings.copy()