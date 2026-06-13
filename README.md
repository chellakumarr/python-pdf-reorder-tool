# Enarxi PDF Page Reorder

A premium, secure web utility and command-line tool designed to instantly reorder pages of 8-page PDF documents. It swaps pages 5, 6, and 7 to positions 2, 4, and 6 to match specific target layout formats.

## Features

- **Page Layout Mapping**:
  - Original sequence: `[1, 2, 3, 4, 5, 6, 7, 8]`
  - Target sequence: `[1, 5, 2, 6, 3, 7, 4, 8]` (1-indexed)
- **Modern User Interface**: A responsive web layout utilizing dark mode, custom typography, smooth gradients, and glassmorphic designs.
- **Drag & Drop Upload**: Streamlined file selection with direct validation (exactly 8 pages required, PDF format only, max 16MB).
- **Custom Renaming**: Option to rename your processed PDF (pre-populated with your original filename + suffix) before downloading.
- **Auto-Download**: Trigger automatic downloads instantly upon proceeding.
- **Secure Local Execution**: All processing is handled locally without transmitting documents to third-party servers.

---

## Prerequisites

Before running the application, make sure you have the following installed:
- **Python 3.8 or higher**
- **pip** (Python package installer)

---

## Setup & Installation

1. **Clone or copy the repository** to your local machine:
   ```bash
   git clone <your-repository-url>
   cd <repository-directory>
   ```

2. *(Optional)* **Create and activate a virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install the required dependencies**:
   ```bash
   pip install pypdf
   ```

---

## How to Run

### 1. Web Application Server

Launch the web application locally by running:
```bash
python app.py
```

By default, the server will start at:
- **`http://localhost:5000`** (or `http://0.0.0.0:5000` to access it from other devices on your local network).

Simply open the URL in your web browser, upload your 8-page PDF, customize the output filename, and click **Proceed** to automatically download your reordered PDF.

### 2. Command Line Interface (CLI)

You can also reorder PDFs directly from the terminal using `reorder_pdf.py`:

```bash
python reorder_pdf.py <path_to_input_pdf> [-o <path_to_output_pdf>]
```

- If `-o`/`--output` is not specified, it will automatically save the reordered PDF in the same directory with `_reordered` appended to the filename (e.g. `document_reordered.pdf`).

---

## Project Structure

```
├── app.py                  # Python HTTP web server
├── reorder_pdf.py          # PDF reordering processing logic (CLI and library)
├── templates/
│   └── index.html          # Frontend web layout
└── static/
    ├── app.js              # Frontend client logic, event handling, downloads
    └── style.css           # Custom stylesheets and UI aesthetics
```
