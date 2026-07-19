# Image Optimizer

A modern Windows desktop application to optimize thousands of images in one click.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-green)
![Pillow](https://img.shields.io/badge/Image-Pillow-orange)

## Overview

Image Optimizer is a simple, fast, and reliable tool that recursively scans folders for images, optimizes them by resizing and compressing, and saves the results to an output folder while preserving the original folder structure.

**This is NOT a photo editor or file manager. It is only an image optimizer.**

## Features

- ✅ **Select Input Folder** - Choose any folder containing images
- ✅ **Select Output Folder** - Choose where to save optimized images
- ✅ **Preserve Folder Structure** - Output mirrors input folder hierarchy exactly
- ✅ **Recursive Processing** - Optimizes all images inside every subfolder
- ✅ **Never Modify Originals** - Original images are never touched
- ✅ **Progress Bar** - Visual progress indicator
- ✅ **Current Image Name** - Shows which image is being processed
- ✅ **Images Processed Counter** - Shows progress (e.g., 45 / 100)
- ✅ **Total Images** - Shows total number of images found
- ✅ **Elapsed Time** - Shows how long processing has been running
- ✅ **Estimated Remaining Time** - Shows estimated time to completion
- ✅ **Pause / Resume** - Pause and resume processing at any time
- ✅ **Cancel** - Cancel processing immediately
- ✅ **Error Log Panel** - View any errors that occurred during processing

## Supported Formats

| Format | Extension |
|--------|-----------|
| JPEG   | .jpg, .jpeg |
| PNG    | .png |
| WebP   | .webp |

## Optimization

- **Resize** - Images are resized only if they exceed the maximum size on the longest edge
- **Default Max Size** - 2000 pixels on the longest edge (configurable)
- **Aspect Ratio** - Always maintained
- **JPEG Quality** - Default 88 (configurable 1-100)
- **PNG Optimization** - Optimized with maximum compression
- **WebP** - Can create additional WebP copies (optional)
- **Metadata** - Stripped automatically
- **EXIF Auto-Rotate** - Images are auto-rotated based on EXIF orientation data

## Settings

| Setting | Default | Range |
|---------|---------|-------|
| Maximum Resolution | 2000 px | 100 - 10000 |
| JPEG Quality | 88 | 1 - 100 |
| Worker Threads | 4 | 1 - 16 |
| Output Format | original | original, jpeg, png, webp |
| Create WebP Copy | Off | On/Off |

## Installation

### Prerequisites

- Python 3.12 or higher
- pip (Python package installer)

### Steps

1. **Clone or download the project**

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Run the application**

```bash
python main.py
```

## Build as Standalone Executable

To build a standalone `.exe` file (no Python required to run):

### Using PyInstaller

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Image Optimizer" main.py
```

The executable will be created in the `dist` folder.

### Build Script

Alternatively, run the included build script:

```bash
python build.py
```

## Usage

1. Launch the application
2. Click **Browse** next to "Input Folder" and select the folder containing your images
3. Click **Browse** next to "Output Folder" and select where to save optimized images
4. (Optional) Click **Settings** to adjust optimization parameters
5. Click **Start Processing** to begin
6. Use **Pause** / **Resume** / **Cancel** as needed
7. View any errors in the **Error Log** panel at the bottom

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+O` | Select Input Folder |
| `Ctrl+S` | Select Output Folder |
| `Ctrl+P` | Start Processing |
| `Ctrl+Esc` | Cancel Processing |

## Project Structure

```
Image-Optimizer/
├── main.py          # Application entry point
├── app.py           # Main UI (CustomTkinter)
├── processor.py     # Image processing engine
├── settings.py      # Settings manager
├── requirements.txt # Python dependencies
├── README.md        # This file
└── build.py         # Build script (optional)
```

## How It Works

1. **Scan** - Recursively scans the input folder for all supported image files
2. **Process** - For each image:
   - Opens the image with Pillow
   - Auto-rotates using EXIF data
   - Resizes if the longest edge exceeds the maximum resolution
   - Strips all metadata
   - Saves with optimized compression settings
3. **Output** - Saves to the output folder preserving the original folder structure
4. **Threading** - Uses `ThreadPoolExecutor` for parallel processing (UI never freezes)

## Error Handling

- Corrupted images are skipped and logged
- Processing continues for remaining images
- All errors are displayed in the Error Log panel
- A summary is shown upon completion

## License

MIT License