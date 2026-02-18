import csv
from dataclasses import dataclass, field
from datetime import datetime, date
from io import StringIO
from typing import Any

from django.db import transaction

from openpyxl import load_workbook

from .models import ClassRoom, Student


@dataclass
class ImportResult:
    created: int = 0
    updated: int = 0
    errors: list[dict[str, Any]] = field(default_factory=list)


def _normalize_header(header: str) -> str:
    return header.strip().lower().replace(" ", "_")


def read_table(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        content = uploaded_file.read().decode("utf-8-sig")
        reader = csv.DictReader(StringIO(content))
        headers = [_normalize_header(h) for h in (reader.fieldnames or [])]
        rows = []
        row_no = 2
        for raw in reader:
            row = {
                _normalize_header(k): (v.strip() if isinstance(v, str) else v)
                for k, v in raw.items()
                if k is not None
            }
            rows.append((row_no, row))
            row_no += 1
        return headers, rows

    wb = load_workbook(uploaded_file, data_only=True)
    ws = wb.active
    raw_headers = [cell.value for cell in ws[1]]
    headers = [_normalize_header(str(h or "")) for h in raw_headers]
    rows = []
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        values = {}
        for i, h in enumerate(headers):
            val = row[i] if i < len(row) else None
            if isinstance(val, str):
                val = val.strip()
            values[h] = val
        rows.append((idx, values))
    return headers, rows


def _parse_dob(value):
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("date_of_birth must be in YYYY-MM-DD format") from exc


def import_students(uploaded_file) -> ImportResult:
    required = {"admission_no", "first_name", "last_name", "class_name"}
    optional = {"class_arm", "gender", "date_of_birth"}
    allowed = required | optional

    headers, rows = read_table(uploaded_file)
    missing = required - set(headers)
    unexpected = [h for h in headers if h not in allowed]
    if missing:
        return ImportResult(errors=[{"row": 1, "error": f"Missing required columns: {', '.join(sorted(missing))}"}])
    if unexpected:
        return ImportResult(errors=[{"row": 1, "error": f"Unexpected columns: {', '.join(unexpected)}"}])

    result = ImportResult()
    gender_allowed = {"M", "F", "O", ""}

    with transaction.atomic():
        for row_no, row in rows:
            try:
                admission_no = str(row.get("admission_no", "")).strip()
                first_name = str(row.get("first_name", "")).strip()
                last_name = str(row.get("last_name", "")).strip()
                class_name = str(row.get("class_name", "")).strip()
                class_arm = str(row.get("class_arm", "") or "").strip()
                gender = str(row.get("gender", "") or "").strip().upper()

                if not admission_no or not first_name or not last_name or not class_name:
                    raise ValueError("admission_no, first_name, last_name and class_name are required")
                if gender not in gender_allowed:
                    raise ValueError("gender must be one of M, F, O")

                if class_arm:
                    class_room = ClassRoom.objects.filter(name=class_name, arm=class_arm).first()
                else:
                    classes = list(ClassRoom.objects.filter(name=class_name))
                    class_room = classes[0] if len(classes) == 1 else None
                if not class_room:
                    raise ValueError(
                        "Class not found. Create the class first to prevent duplicates."
                    )

                dob = _parse_dob(row.get("date_of_birth"))

                student, created = Student.objects.get_or_create(
                    admission_no=admission_no,
                    defaults={
                        "first_name": first_name,
                        "last_name": last_name,
                        "class_room": class_room,
                        "gender": gender,
                        "date_of_birth": dob,
                    },
                )
                if created:
                    result.created += 1
                else:
                    student.first_name = first_name
                    student.last_name = last_name
                    student.class_room = class_room
                    student.gender = gender
                    student.date_of_birth = dob
                    student.save()
                    result.updated += 1
            except Exception as exc:
                result.errors.append({"row": row_no, "error": str(exc)})

    return result
