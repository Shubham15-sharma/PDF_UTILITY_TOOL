# PDF Utility Tool

PDF Utility Tool is a desktop PDF helper built with Python, Tkinter, and PyPDF2. It provides a clean GUI for merging multiple PDFs and extracting selected pages into a new file.

## Features

- Merge multiple PDFs in order
- Extract single pages, ranges, or mixed page selections
- Duplicate file prevention
- Input validation and friendly error messages
- Progress indicators for long operations
- Logging to `logs/application.log`
- Optional drag-and-drop support

## Project Structure

```text
PDF_Utility_Tool/
├── main.py
├── requirements.txt
├── gui/
│   ├── merge_frame.py
│   ├── extract_frame.py
│   ├── about_frame.py
├── utils/
│   ├── pdf_merger.py
│   ├── pdf_extractor.py
│   ├── logger.py
├── assets/
│   └── icon.ico
└── logs/
```

## Requirements

- Python 3.10 or later
- Tkinter (usually included with Python on Windows)
- PyPDF2
- Optional: `tkinterdnd2` for drag-and-drop support

## Installation

1. Open a terminal in the `PDF_Utility_Tool` folder.
2. Create and activate a virtual environment if desired.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run Instructions

Start the application with:

```bash
python main.py
```

## Usage

### Merge PDFs

1. Open the Merge PDFs page.
2. Add one or more PDF files.
3. Remove files if needed and confirm the order.
4. Click **Merge PDFs** and choose a save location.

### Extract Pages

1. Open the Extract Pages page.
2. Select a source PDF.
3. Enter page numbers or ranges such as `5`, `1,3,7`, `4-10`, or `1,3,5-8`.
4. Click **Extract Pages** and choose a save location.

## Logging

Operation logs are written to:

```text
logs/application.log
```

This includes file selections, merge operations, extraction operations, and errors.

## Notes

- Drag-and-drop support is enabled automatically when `tkinterdnd2` is installed.
- Encrypted PDFs without a blank password are not supported by this version.
