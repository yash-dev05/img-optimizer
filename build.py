"""
Build script for Image Optimizer.
Creates a standalone Windows executable using PyInstaller.
"""

import sys
import os
import subprocess
import shutil


def build() -> None:
    """Build the application into a standalone executable."""
    print("=" * 60)
    print("  Image Optimizer - Build Script")
    print("=" * 60)

    # Check if PyInstaller is installed
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("\n[!] PyInstaller is not installed.")
        print("    Installing PyInstaller...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "pyinstaller"]
        )
        print("    PyInstaller installed successfully.\n")

    # Clean previous builds
    for dir_name in ["build", "dist"]:
        if os.path.exists(dir_name):
            print(f"    Removing existing '{dir_name}' directory...")
            shutil.rmtree(dir_name, ignore_errors=True)

    spec_file = "Image Optimizer.spec"
    if os.path.exists(spec_file):
        os.remove(spec_file)

    print("\n[+] Building executable...\n")

    # PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "Image Optimizer",
        "--icon", "NONE",
        "--add-data", f"README.md{';' if sys.platform == 'win32' else ':'}.",
        "--clean",
        "--noconfirm",
        "main.py",
    ]

    try:
        subprocess.check_call(cmd)
        print("\n" + "=" * 60)
        print("  Build successful!")
        print(f"  Executable created at: dist/Image Optimizer.exe")
        print("=" * 60)
        print("\nYou can now distribute 'dist/Image Optimizer.exe'.")
        print("No Python installation is required to run it.")
    except subprocess.CalledProcessError as e:
        print(f"\n[!] Build failed with error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n[!] Build cancelled by user.")
        sys.exit(1)


if __name__ == "__main__":
    build()