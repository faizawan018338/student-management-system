# Student Management System

Flask + SQLite web app (Add / View / Update / Delete students).

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # http://localhost:5000
```

## Run tests
```bash
pytest -v
```

## API
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/students | Add student |
| GET | /api/students | View all |
| GET | /api/students/<id> | View one |
| PUT | /api/students/<id> | Update |
| DELETE | /api/students/<id> | Delete |
| GET | /health | Health check |


## Frontend refresh
The dashboard now includes a responsive admin layout, student summary cards, searchable
student directory, modal-based add/edit form, confirmation before deletion, and status
notifications. The existing Flask routes and SQLite schema are unchanged.

The interface uses plain HTML, CSS, and JavaScript served by Flask; no frontend build
step or additional Python package is required.
