# Practicum Yandex Disk API Uploade
<!-- TECH_STACK:START layout="inline" -->
<p>
  <a href="https://github.com/briliov?tab=repositories&topic=python"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/python.svg" alt="PYTHON" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=oauth2"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/oauth2.svg" alt="OAUTH2" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=httpx"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/httpx.svg" alt="HTTPX" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=pandas"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/pandas.svg" alt="PANDAS" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=xlsxwriter"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/xlsxwriter.svg" alt="XLSXWRITER" vspace="4" hspace="3"></a>
</p>
<!-- TECH_STACK:END -->

Automated ETL pipeline for generating styled Excel reports in memory (`pandas` + `xlsxwriter`) and uploading them to Yandex Disk via REST API (`httpx` + `python-dotenv`).

## Architecture & Project Structure

- `yandex_uploader.py` — Reusable REST API SDK wrapper (`YandexDiskClient`) supporting folder management, pre-signed two-step binary uploads, downloads with redirect handling, moving/renaming, soft/permanent deletion, and public link management.
- `sales_report_uploader.py` — End-to-end automated report pipeline (`prepare_data` -> `create_excel_report` -> `get_filename_with_date` -> cloud upload and publishing).
- `pyproject.toml` — Strict static type checking configuration (`mypy` and `Pylance`).
- `requirements.txt` — Pinned project dependencies for Python 3.13.
- `.env.example` — Environment variables template.

## Tech Stack
<!-- PROJECTS:START -->
<!-- PROJECTS:END -->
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
