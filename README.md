# Practicum Yandex Disk API Uploader

Automated ETL pipeline for generating styled Excel reports in memory (`pandas` + `xlsxwriter`) and uploading them to Yandex Disk via REST API (`httpx` + `python-dotenv`).

## Architecture & Project Structure

- `yandex_uploader.py` — Reusable REST API SDK wrapper (`YandexDiskClient`) supporting folder management, pre-signed two-step binary uploads, downloads with redirect handling, moving/renaming, soft/permanent deletion, and public link management.
- `sales_report_uploader.py` — End-to-end automated report pipeline (`prepare_data` -> `create_excel_report` -> `get_filename_with_date` -> cloud upload and publishing).
- `pyproject.toml` — Strict static type checking configuration (`mypy` and `Pylance`).
- `requirements.txt` — Pinned project dependencies for Python 3.13.
- `.env.example` — Environment variables template.

## Tech Stack

- **Python 3.13**
- **httpx** — Pooled HTTP/1.1 & HTTP/2 client for Yandex Disk REST API integration
- **python-dotenv** — Environment variable management
- **pandas & xlsxwriter** — Functional data transformation and in-memory styled `.xlsx` generation (`io.BytesIO`)
- **mypy & Pylance** — Strict static type checking

## Setup & Installation

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables:

   ```bash
   cp .env.example .env
   ```

   Add your Yandex Disk OAuth token to `.env`:

   ```env
   YANDEX_DISK_TOKEN=your_oauth_token_here
   ```

## Usage

Run the full file lifecycle demo (`YandexDiskClient`):

```bash
python yandex_uploader.py
```

Generate and upload a timestamped sales report to Yandex Disk:

```bash
python sales_report_uploader.py
```
