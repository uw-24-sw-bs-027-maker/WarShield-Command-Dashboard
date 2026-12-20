# WarShield — Command Dashboard Website
A responsive academic dashboard built with Flask, HTML, CSS and SQLite.

## Features
- Overview dashboard with live database counts and recent reports
- Personnel records: create, list and delete
- Reports: create, list and delete
- Assets: create, list and delete
- SQLite database is initialized automatically
- Responsive sidebar and dashboard layout

## Run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

The database `warshield.db` is created automatically on first run. This is a demonstration/academic record-management interface, not an operational security system.
