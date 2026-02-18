import csv
from dataclasses import dataclass, field
from io import StringIO
from typing import Any

from django.core.exceptions import ValidationError
from django.db.models import Count, Sum
from django.db import transaction
from openpyxl import load_workbook

from academics.models import ClassRoom, Session, Student, Subject, Term
from core.permissions import has_teacher_scope

from .models import Comments, PublishRecord, ResultMeta, Score, TraitCategory, TraitItem, TraitRating


@dataclass
class ImportResult:
    created: int = 0
    updated: int = 0
    errors: list[dict[str, Any]] = field(default_factory=list)


TERM_ALIASES = {
    "first": 1,
    "1st": 1,
    "1": 1,
    "1st_term": 1,
    "first_term": 1,
    "second": 2,
    "2nd": 2,
    "2": 2,
    "2nd_term": 2,
    "second_term": 2,
    "third": 3,
    "3rd": 3,
    "3": 3,
    "3rd_term": 3,
    "third_term": 3,
}


def parse_table(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        content = uploaded_file.read().decode("utf-8-sig")
        reader = csv.DictReader(StringIO(content))
        headers = [h.strip().lower() for h in (reader.fieldnames or [])]
        rows = []
        row_no = 2
        for raw in reader:
            rows.append(
                (
                    row_no,
                    {
                        k.strip().lower(): (v.strip() if isinstance(v, str) else v)
                        for k, v in raw.items()
                        if k is not None
                    },
                )
            )
            row_no += 1
        return headers, rows

    wb = load_workbook(uploaded_file, data_only=True)
    ws = wb.active
    headers = [str(c.value or "").strip().lower() for c in ws[1]]
    rows = []
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        item = {}
        for col, header in enumerate(headers):
            value = row[col] if col < len(row) else None
            if isinstance(value, str):
                value = value.strip()
            item[header] = value
        rows.append((idx, item))
    return headers, rows


def term_from_value(value, terms_by_name):
    if value is None:
        return None
    raw = str(value).strip().lower().replace(" ", "_")
    if raw in terms_by_name:
        return terms_by_name[raw]
    order = TERM_ALIASES.get(raw)
    if order is None:
        return None
    for term in terms_by_name.values():
        if term.order == order:
            return term
    return None


def is_published(class_room, session, term):
    return PublishRecord.objects.filter(class_room=class_room, session=session, term=term).exists()


def save_score(student, subject, session, term, ca1, ca2, exam):
    score, created = Score.objects.get_or_create(
        student=student,
        subject=subject,
        session=session,
        term=term,
        defaults={"ca1": ca1, "ca2": ca2, "exam": exam},
    )
    if created:
        return score, True, False

    if score.status == Score.STATUS_LOCKED:
        raise ValidationError("Scores are locked for this term.")

    score.ca1 = ca1
    score.ca2 = ca2
    score.exam = exam
    score.save()
    return score, False, True


def _competition_positions(items):
    positions = {}
    rank = 0
    prev_value = None
    for idx, (obj_id, value) in enumerate(items, start=1):
        if prev_value is None or value != prev_value:
            rank = idx
        positions[obj_id] = rank
        prev_value = value
    return positions


def compute_class_student_averages(class_room, session, term):
    students = list(Student.objects.filter(class_room=class_room).values_list("id", flat=True))
    aggregates = {
        row["student_id"]: row
        for row in Score.objects.filter(
            student_id__in=students,
            session=session,
            term=term,
        )
        .values("student_id")
        .annotate(total_marks=Sum("total"), subjects_taken=Count("id"))
    }
    stats = []
    for student_id in students:
        row = aggregates.get(student_id)
        if not row or not row["subjects_taken"]:
            avg = 0
        else:
            avg = round(row["total_marks"] / row["subjects_taken"], 2)
        stats.append((student_id, avg))

    sorted_stats = sorted(stats, key=lambda x: x[1], reverse=True)
    positions = _competition_positions(sorted_stats)
    highest = sorted_stats[0][1] if sorted_stats else None
    return positions, highest


def subject_positions(class_room, session, term):
    subject_map = {}
    students = Student.objects.filter(class_room=class_room).values_list("id", flat=True)
    score_rows = (
        Score.objects.filter(
            student_id__in=students,
            session=session,
            term=term,
        )
        .values_list("subject_id", "student_id", "total")
        .order_by("subject_id", "-total", "student_id")
    )
    grouped = {}
    for subject_id, student_id, total in score_rows:
        grouped.setdefault(subject_id, []).append((student_id, total))
    for subject_id, rows in grouped.items():
        subject_map[subject_id] = _competition_positions(rows)
    for subject in Subject.objects.values_list("id", flat=True):
        subject_map.setdefault(subject, {})
    return subject_map


def build_result_context(student, session, term):
    class_room = student.class_room
    positions, highest_avg = compute_class_student_averages(class_room, session, term)
    subject_pos_map = subject_positions(class_room, session, term)

    scores = list(
        Score.objects.filter(student=student, session=session, term=term)
        .select_related("subject")
        .order_by("subject__name")
    )

    total_obtained = sum(item.total for item in scores)
    subjects_taken = len(scores)
    average_score = round(total_obtained / subjects_taken, 2) if subjects_taken else 0
    no_of_distinction = sum(1 for item in scores if item.grade_letter == "A")

    for item in scores:
        item.position = subject_pos_map.get(item.subject_id, {}).get(student.id)

    all_students_in_class = Student.objects.filter(class_room=class_room).count()

    meta = ResultMeta.objects.filter(student=student, session=session, term=term).first()
    comments = Comments.objects.filter(student=student, session=session, term=term).first()

    attitude = TraitCategory.objects.filter(name=TraitCategory.ATTITUDE).first()
    performance = TraitCategory.objects.filter(name=TraitCategory.PERFORMANCE).first()

    attitude_items = []
    performance_items = []

    ratings = {
        r.item_id: r.rating
        for r in TraitRating.objects.filter(student=student, session=session, term=term).select_related("item")
    }

    if attitude:
        for item in TraitItem.objects.filter(category=attitude):
            item.current_rating = ratings.get(item.id)
            attitude_items.append(item)
    if not attitude_items:
        attitude_items = [
            {"label_en": "Attitude to School Work", "label_ar": "الاهتمام بالأعمال المدرسية", "current_rating": None},
            {"label_en": "Cooperation with Others", "label_ar": "التعاون مع الآخرين", "current_rating": None},
            {"label_en": "Neatness", "label_ar": "النظافة", "current_rating": None},
            {"label_en": "Punctuality", "label_ar": "الحضور", "current_rating": None},
        ]

    if performance:
        for item in TraitItem.objects.filter(category=performance):
            item.current_rating = ratings.get(item.id)
            performance_items.append(item)
    if not performance_items:
        performance_items = [
            {"label_en": "Creativity", "label_ar": "الإبداع", "current_rating": None},
            {"label_en": "Fluency", "label_ar": "الطلاقة", "current_rating": None},
            {"label_en": "Handwriting", "label_ar": "الخط", "current_rating": None},
            {"label_en": "Home Work", "label_ar": "الواجبات", "current_rating": None},
        ]

    return {
        "student": student,
        "class_room": class_room,
        "session": session,
        "term": term,
        "scores": scores,
        "total_obtained": total_obtained,
        "average_score": average_score,
        "position_in_class": positions.get(student.id),
        "no_of_distinction": no_of_distinction,
        "class_highest_avg": highest_avg,
        "no_in_class": all_students_in_class,
        "meta": meta,
        "comments": comments,
        "attitude_items": attitude_items,
        "performance_items": performance_items,
    }


def validate_score_value(name, value, min_value, max_value):
    if value in (None, ""):
        raise ValidationError(f"{name} is required")
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{name} must be a whole number") from exc
        if not parsed.is_integer():
            raise ValidationError(f"{name} must be a whole number") from exc
        number = int(parsed)

    if not min_value <= number <= max_value:
        raise ValidationError(f"{name} must be between {min_value} and {max_value}")
    return number


def import_scores(uploaded_file, user):
    required = {"admission_no", "session", "term", "class", "subject", "ca1", "ca2", "exam"}
    headers, rows = parse_table(uploaded_file)
    missing = required - set(headers)
    if missing:
        return ImportResult(errors=[{"row": 1, "error": f"Missing required columns: {', '.join(sorted(missing))}"}])

    students = {
        s.admission_no: s
        for s in Student.objects.select_related("class_room").all()
    }
    sessions = {s.name.lower(): s for s in Session.objects.all()}
    terms = {t.name.lower().replace(" ", "_"): t for t in Term.objects.all()}
    subjects = {s.name.lower(): s for s in Subject.objects.all()}

    class_map = {}
    for class_room in ClassRoom.objects.all():
        class_map.setdefault(class_room.name.lower(), []).append(class_room)

    published = {
        (p.class_room_id, p.session_id, p.term_id)
        for p in PublishRecord.objects.values("class_room_id", "session_id", "term_id")
    }

    result = ImportResult()

    with transaction.atomic():
        for row_no, row in rows:
            try:
                admission_no = str(row.get("admission_no", "")).strip()
                session_name = str(row.get("session", "")).strip().lower()
                term_value = row.get("term", "")
                class_name = str(row.get("class", "")).strip().lower()
                subject_name = str(row.get("subject", "")).strip().lower()

                student = students.get(admission_no)
                if not student:
                    raise ValidationError("Student does not exist.")

                session = sessions.get(session_name)
                if not session:
                    raise ValidationError("Session not found.")

                term = term_from_value(term_value, terms)
                if not term:
                    raise ValidationError("Term not found.")

                class_candidates = class_map.get(class_name, [])
                if not class_candidates:
                    raise ValidationError("Class not found.")
                if len(class_candidates) > 1:
                    raise ValidationError("Multiple classes found with this name. Use unique class naming.")
                class_room = class_candidates[0]

                subject = subjects.get(subject_name)
                if not subject:
                    raise ValidationError("Subject not found.")

                if student.class_room_id != class_room.id:
                    raise ValidationError("Student does not belong to the class.")

                if (class_room.id, session.id, term.id) in published:
                    raise ValidationError("Scores are locked for this term.")

                if getattr(user, "is_teacher", False) and not has_teacher_scope(
                    user, class_room, subject, session, term
                ):
                    raise ValidationError(
                        "You can only manage scores for your assigned class, subject, session and term."
                    )

                ca1 = validate_score_value("ca1", row.get("ca1"), 0, 20)
                ca2 = validate_score_value("ca2", row.get("ca2"), 0, 20)
                exam = validate_score_value("exam", row.get("exam"), 0, 60)

                _, created, updated = save_score(student, subject, session, term, ca1, ca2, exam)
                if created:
                    result.created += 1
                elif updated:
                    result.updated += 1
            except Exception as exc:
                if hasattr(exc, "messages"):
                    error_text = "; ".join(exc.messages)
                else:
                    error_text = str(exc)
                result.errors.append({"row": row_no, "error": error_text})

    return result


def build_review_context(class_room, session, term):
    students = list(Student.objects.filter(class_room=class_room).order_by("admission_no"))
    subjects = list(Subject.objects.all().order_by("name"))

    score_map = {
        (s.student_id, s.subject_id): s
        for s in Score.objects.filter(
            student__class_room=class_room,
            session=session,
            term=term,
        ).only("student_id", "subject_id")
    }

    rows = []
    missing_total = 0
    for student in students:
        missing_subjects = []
        for subject in subjects:
            if (student.id, subject.id) not in score_map:
                missing_subjects.append(subject.name)
                missing_total += 1
        rows.append({"student": student, "missing_subjects": missing_subjects})

    expected = len(students) * len(subjects)
    completed = expected - missing_total
    completeness = round((completed / expected) * 100, 2) if expected else 0

    return {
        "students": students,
        "subjects": subjects,
        "rows": rows,
        "expected": expected,
        "completed": completed,
        "missing_total": missing_total,
        "completeness": completeness,
    }
