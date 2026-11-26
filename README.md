# 🔓 PDF Decrypter

A web-based tool to remove passwords and encryption from PDF files — built with **Python**, **Flask**, and **pikepdf**. Features a clean drag-and-drop interface with multi-file support, live processing status, and instant download links.

---

## ✨ Features

- 🖱️ **Drag & drop** or browse to upload PDF files
- 📂 **Multi-file support** — decrypt several PDFs at once
- 🔑 **Optional password field** — for PDFs that require a password to open
- ⚡ **Live status** — per-file progress from Pending → Processing → Done
- ⬇️ **Instant download** — a download button appears as soon as each file is ready
- 🗑️ **Auto-cleanup** — uploaded and output files are deleted automatically after 5 minutes
- 📦 **100 MB per-file limit**
- 🌙 **Modern dark UI** — clean, responsive design

---

## 🖼️ Interface Preview

> Upload your PDFs via the web interface at `http://127.0.0.1:5000`, then download the unlocked versions instantly.

---

## 📁 Project Structure

```
PDF-decrypter/
├── app.py               # Flask backend — routes, job management, decryption
├── requirements.txt     # Python dependencies
├── unlocker.py          # Original CLI script (legacy)
├── templates/
│   └── index.html       # Full web UI (drag & drop, status, download)
├── static/              # Static assets (ready for future use)
├── uploads/             # Temporary upload storage (auto-created)
└── temp/                # Decrypted PDF output (auto-created)
```

---

## ⚙️ Prerequisites

- Python 3.8+
- pip

---

## 🚀 Installation & Usage

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/PDF-decrypter.git
cd PDF-decrypter
```

### 2. Create and activate a virtual environment (recommended)

```bash
# Create
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

### 5. Open in your browser

```
http://127.0.0.1:5000
```

---

## 🔄 How It Works

1. **Upload** — Select or drag one or more PDF files into the browser UI
2. **Password** *(optional)* — Enter the PDF password if the file requires one to open
3. **Decrypt** — Click the **Decrypt PDFs** button; each file is processed in a background thread
4. **Download** — A ⬇ Download button appears per file once processing is complete
5. **Cleanup** — All files (uploaded + decrypted) are automatically removed after 5 minutes

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| PDF Engine | pikepdf (QPDF wrapper) |
| Frontend | HTML5, CSS3, Vanilla JS |
| Concurrency | Python `threading` |

---

## 📌 Notes

- This tool works by re-saving PDFs without encryption metadata using `pikepdf`. It does **not** brute-force passwords.
- If a PDF has a **user password** (required to open), you must provide it in the password field.
- If a PDF has only an **owner password** (restricts printing/editing), `pikepdf` can unlock it without a password.
- Files are stored temporarily in `uploads/` and `temp/` directories and auto-deleted after 5 minutes.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**vikflow**
