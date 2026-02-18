# Islamiyya School Management (Django 5)

Single-school Django web app for student records, score management, result publishing/locking, and Islamiyya A4 result sheet (web + PDF).

## Stack
- Python 3.12+
- Django 5+
- SQLite (default) or PostgreSQL via env vars
- Bootstrap 5 templates
- `openpyxl` for XLSX import/export
- `weasyprint` for PDF generation

## Project Apps
- `accounts`: custom user + role (`school_admin`, `teacher`)
- `academics`: sessions/terms/classes/subjects/students/grading/teacher assignments
- `results`: scores/import/review/publish/result engine/PDF
- `core`: dashboard, audit logs, school profile, seed command

## Quick Start
1. Create virtual env and install requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Run migrations:
   ```bash
   python manage.py migrate
   ```
3. Seed demo data:
   ```bash
   python manage.py seed_demo_school
   ```
4. Start server:
   ```bash
   python manage.py runserver
   ```

## Demo Logins
- Admin: `admin / admin12345`
- Teacher: `teacher1 / teacher12345`

## Required URLs Implemented
- Students:
  - `GET /students/`
  - `GET|POST /students/add/`
  - `GET|POST /students/<id>/edit/`
  - `POST /students/<id>/delete/`
  - `GET|POST /students/import/`
  - `GET /students/import/template/`
  - `GET /students/import/template-xlsx/`
- Scores:
  - `GET|POST /scores/entry/`
  - `GET|POST /scores/import/`
  - `GET /scores/import/template/`
  - `GET /scores/import/template-xlsx/`
- Publish:
  - `GET|POST /publish/`
  - `POST /publish/reopen/`
- Results:
  - `GET /results/student/<admission_no>/?session=<id>&term=<id>`
  - `GET /results/student/<admission_no>/pdf/?session=<id>&term=<id>`

## PostgreSQL (optional)
Set env vars before run:
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT`

## Notes
- Publish lock blocks score edits/import updates for the term.
- All key actions write to `AuditLog`.
- Result ranking uses competition rank (`1,2,2,4`).
- Result sheet supports optional school logo URL and account details from `SchoolProfile`:
  - `logo_url`, `bank_name`, `account_no`, `account_name`, `school_fees`
- Bundled Arabic PDF font files:
  - `static/fonts/NotoNaskhArabic-Regular.ttf`
  - `static/fonts/NotoNaskhArabic-Bold.ttf`
