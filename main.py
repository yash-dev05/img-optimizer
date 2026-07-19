"""
Image Optimizer - A Windows desktop application to optimize thousands of images in one click.
Entry point for the application.
"""

import sys
import os

# Ensure the current directory is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import ImageOptimizerApp


def main() -> None:
    """Launch the Image Optimizer application."""
    app = ImageOptimizerApp()
    app.run()


if __name__ == "__main__":
    main()