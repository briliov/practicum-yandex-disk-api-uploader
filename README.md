# Practicum Yandex Disk API Uploader

Automated ETL pipeline for generating Excel reports (`pandas` + `xlsxwriter`) and uploading them to Yandex Disk via REST API (`httpx` + `python-dotenv`).

## Tech Stack

- **Python 3.13**
- **httpx** — HTTP client for Yandex Disk REST API integration
- **python-dotenv** — Environment variable management
- **pandas & xlsxwriter** — Data processing and styled Excel report generation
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
