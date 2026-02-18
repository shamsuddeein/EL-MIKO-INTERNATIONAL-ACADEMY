import csv
from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.http import urlencode
from openpyxl import Workbook

from academics.models import ClassRoom, Session, Student, Term
from core.permissions import enforce_teacher_scope_or_403, school_admin_required, teacher_or_admin_required
from core.utils import log_action

from .forms import PublishForm, ResultQueryForm, ReviewFilterForm, ScoreSelectionForm, UploadFileForm
from .models import PublishRecord, Score
from .services import (
    build_result_context,
    build_review_context,
    import_scores,
    is_published,
    save_score,
    validate_score_value,
)


def _selection_initial(request):
    current_session = Session.objects.filter(is_current=True).first()
    current_term = Term.objects.filter(is_current=True).first()
    return {
        "class_room": request.GET.get("class_room") or None,
        "subject": request.GET.get("subject") or None,
        "session": request.GET.get("session") or (current_session.id if current_session else None),
        "term": request.GET.get("term") or (current_term.id if current_term else None),
    }


def _selection_query(class_room, subject, session, term):
    return urlencode(
        {
            "class_room": class_room.id,
            "subject": subject.id,
            "session": session.id,
            "term": term.id,
        }
    )


def _safe_int(value, fallback=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


@login_required
@teacher_or_admin_required
def scores_entry(request):
    row_errors = []
    report = {"created": 0, "updated": 0}

    if request.method == "POST":
        form = ScoreSelectionForm(request.POST)
        if form.is_valid():
            class_room = form.cleaned_data["class_room"]
            subject = form.cleaned_data["subject"]
            session = form.cleaned_data["session"]
            term = form.cleaned_data["term"]

            enforce_teacher_scope_or_403(request.user, class_room, subject, session, term)

            if is_published(class_room, session, term):
                messages.error(request, "Scores are locked for this term.")
                return redirect(f"{reverse('results:scores_entry')}?{_selection_query(class_room, subject, session, term)}")

            students = Student.objects.filter(class_room=class_room).order_by("admission_no")

            for student in students:
                ca1_raw = request.POST.get(f"ca1_{student.id}", "").strip()
                ca2_raw = request.POST.get(f"ca2_{student.id}", "").strip()
                exam_raw = request.POST.get(f"exam_{student.id}", "").strip()

                if ca1_raw == "" and ca2_raw == "" and exam_raw == "":
                    continue

                try:
                    ca1 = validate_score_value("ca1", ca1_raw, 0, 20)
                    ca2 = validate_score_value("ca2", ca2_raw, 0, 20)
                    exam = validate_score_value("exam", exam_raw, 0, 60)
                    _, created, updated = save_score(student, subject, session, term, ca1, ca2, exam)
                    if created:
                        report["created"] += 1
                    elif updated:
                        report["updated"] += 1
                except Exception as exc:
                    if hasattr(exc, "messages"):
                        error_text = "; ".join(exc.messages)
                    else:
                        error_text = str(exc)
                    row_errors.append({"student": student, "error": error_text})

            log_action(
                request.user,
                "Manual score entry",
                {
                    "class_room": str(class_room),
                    "subject": subject.name,
                    "session": session.name,
                    "term": term.name,
                    "created": report["created"],
                    "updated": report["updated"],
                    "errors": len(row_errors),
                },
            )

            if not row_errors:
                messages.success(
                    request,
                    f"Scores saved as draft. Created: {report['created']}, Updated: {report['updated']}",
                )
                return redirect(
                    f"{reverse('results:scores_entry')}?{_selection_query(class_room, subject, session, term)}"
                )
            messages.warning(request, "Some rows could not be saved.")
    else:
        if request.GET:
            form = ScoreSelectionForm(request.GET)
        else:
            form = ScoreSelectionForm(initial=_selection_initial(request))

    selected = None
    students_data = []
    locked = False

    if form.is_valid():
        class_room = form.cleaned_data["class_room"]
        subject = form.cleaned_data["subject"]
        session = form.cleaned_data["session"]
        term = form.cleaned_data["term"]

        enforce_teacher_scope_or_403(request.user, class_room, subject, session, term)
        locked = is_published(class_room, session, term)

        students = list(Student.objects.filter(class_room=class_room).order_by("admission_no"))
        existing_scores = {
            s.student_id: s
            for s in Score.objects.filter(
                student__class_room=class_room,
                subject=subject,
                session=session,
                term=term,
            ).select_related("student")
        }

        for student in students:
            score = existing_scores.get(student.id)
            students_data.append({"student": student, "score": score})

        selected = {
            "class_room": class_room,
            "subject": subject,
            "session": session,
            "term": term,
        }

    return render(
        request,
        "results/scores_entry.html",
        {
            "form": form,
            "selected": selected,
            "students_data": students_data,
            "locked": locked,
            "row_errors": row_errors,
            "report": report,
        },
    )


@login_required
@teacher_or_admin_required
def scores_import(request):
    form = UploadFileForm()
    report = None

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            report = import_scores(form.cleaned_data["file"], request.user)
            log_action(
                request.user,
                "Imported scores",
                {
                    "created": report.created,
                    "updated": report.updated,
                    "errors": len(report.errors),
                },
            )
            if report.errors:
                messages.warning(request, "Import completed with errors.")
            else:
                messages.success(request, "Import completed.")

    return render(request, "results/scores_import.html", {"form": form, "report": report})


@login_required
@teacher_or_admin_required
def scores_import_template(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="scores_template.csv"'

    writer = csv.writer(response)
    writer.writerow(["admission_no", "session", "term", "class", "subject", "ca1", "ca2", "exam"])
    writer.writerow(["ADM001", "2025/2026", "First", "Nur 1", "Fiqh", "18", "17", "55"])
    writer.writerow(["ADM001", "2025/2026", "First", "Nur 1", "Tajweed", "19", "18", "58"])
    writer.writerow(["ADM002", "2025/2026", "First", "Nur 1", "Fiqh", "16", "15", "50"])
    return response


@login_required
@teacher_or_admin_required
def scores_import_template_xlsx(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Scores"
    ws.append(["admission_no", "session", "term", "class", "subject", "ca1", "ca2", "exam"])
    ws.append(["ADM001", "2025/2026", "First", "Nur 1", "Fiqh", "18", "17", "55"])
    ws.append(["ADM001", "2025/2026", "First", "Nur 1", "Tajweed", "19", "18", "58"])
    ws.append(["ADM002", "2025/2026", "First", "Nur 1", "Fiqh", "16", "15", "50"])

    data = BytesIO()
    wb.save(data)
    data.seek(0)

    response = HttpResponse(
        data.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="scores_template.xlsx"'
    return response


@login_required
@teacher_or_admin_required
def scores_review(request):
    form = ReviewFilterForm(request.GET or None)
    review = None

    if form.is_valid():
        class_room = form.cleaned_data.get("class_room")
        session = form.cleaned_data.get("session")
        term = form.cleaned_data.get("term")
        if class_room and session and term:
            review = build_review_context(class_room, session, term)

    return render(request, "results/scores_review.html", {"form": form, "review": review})


@login_required
@school_admin_required
def publish_index(request):
    form = PublishForm(request.POST or None)
    q = request.GET.get("q", "").strip()
    records = PublishRecord.objects.select_related(
        "class_room", "session", "term", "published_by"
    ).all()
    if q:
        records = records.filter(
            Q(class_room__name__icontains=q)
            | Q(class_room__arm__icontains=q)
            | Q(session__name__icontains=q)
            | Q(term__name__icontains=q)
        )
    paginator = Paginator(records, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    if request.method == "POST" and form.is_valid():
        class_room = form.cleaned_data["class_room"]
        session = form.cleaned_data["session"]
        term = form.cleaned_data["term"]

        record, created = PublishRecord.objects.get_or_create(
            class_room=class_room,
            session=session,
            term=term,
            defaults={"published_by": request.user},
        )

        if created:
            score_qs = Score.objects.filter(
                student__class_room=class_room,
                session=session,
                term=term,
            )
            score_qs.update(status=Score.STATUS_LOCKED)
            log_action(
                request.user,
                "Published results",
                {
                    "class_room": str(class_room),
                    "session": session.name,
                    "term": term.name,
                    "locked_scores": score_qs.count(),
                },
            )
            messages.success(request, "Result published and scores locked.")
        else:
            messages.info(request, "This class/session/term is already published.")

        return redirect("results:publish")

    return render(
        request,
        "results/publish.html",
        {"form": form, "page_obj": page_obj, "q": q},
    )


@login_required
@school_admin_required
def publish_reopen(request):
    if request.method != "POST":
        return redirect("results:publish")

    publish_id = request.POST.get("publish_id")
    record = get_object_or_404(PublishRecord, pk=publish_id)

    Score.objects.filter(
        student__class_room=record.class_room,
        session=record.session,
        term=record.term,
    ).update(status=Score.STATUS_DRAFT)

    log_action(
        request.user,
        "Reopened published results",
        {
            "class_room": str(record.class_room),
            "session": record.session.name,
            "term": record.term.name,
        },
    )

    record.delete()
    messages.success(request, "Publish lock removed. Scores are editable again.")
    return redirect("results:publish")


@login_required
@teacher_or_admin_required
def results_home(request):
    q = request.GET.get("q", "").strip()
    class_id = request.GET.get("class_room", "")
    default_session = Session.objects.filter(is_current=True).first() or Session.objects.first()
    default_term = Term.objects.filter(is_current=True).first() or Term.objects.first()
    selected_session_id = _safe_int(
        request.GET.get("session"),
        fallback=(default_session.id if default_session else 0),
    )
    selected_term_id = _safe_int(
        request.GET.get("term"),
        fallback=(default_term.id if default_term else 0),
    )

    students = Student.objects.select_related("class_room")
    if q:
        students = students.filter(
            Q(admission_no__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
        )
    if class_id:
        students = students.filter(class_room_id=class_id)

    paginator = Paginator(students, 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "q": q,
        "classes": ClassRoom.objects.all(),
        "class_id": class_id,
        "sessions": Session.objects.all(),
        "terms": Term.objects.all(),
        "selected_session_id": selected_session_id,
        "selected_term_id": selected_term_id,
    }
    return render(request, "results/results_home.html", context)


@login_required
@teacher_or_admin_required
def student_result(request, admission_no):
    student = get_object_or_404(Student.objects.select_related("class_room"), admission_no=admission_no)

    session_id = request.GET.get("session")
    term_id = request.GET.get("term")

    if not session_id:
        current_session = Session.objects.filter(is_current=True).first() or Session.objects.first()
        session_id = str(current_session.id) if current_session else None
    if not term_id:
        current_term = Term.objects.filter(is_current=True).first() or Term.objects.first()
        term_id = str(current_term.id) if current_term else None

    selected_session = Session.objects.filter(pk=session_id).first() if session_id else None
    selected_term = Term.objects.filter(pk=term_id).first() if term_id else None

    if not selected_session or not selected_term:
        messages.error(request, "Please create sessions and terms first.")
        return redirect("results:results_home")

    context = build_result_context(student, selected_session, selected_term)
    context["query_form"] = ResultQueryForm(initial={"session": selected_session, "term": selected_term})

    return render(request, "results/student_result.html", context)


@login_required
@teacher_or_admin_required
def student_result_pdf(request, admission_no):
    student = get_object_or_404(Student.objects.select_related("class_room"), admission_no=admission_no)

    session_id = request.GET.get("session")
    term_id = request.GET.get("term")

    session = get_object_or_404(Session, pk=session_id)
    term = get_object_or_404(Term, pk=term_id)

    context = build_result_context(student, session, term)
    context["is_pdf"] = True

    html = render_to_string("results/student_result_pdf.html", context=context, request=request)

    try:
        from weasyprint import HTML
    except Exception:
        return HttpResponse("WeasyPrint is not installed.", status=500)

    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf()

    filename = f"result_{student.admission_no}_{session.name}_{term.name}.pdf".replace(" ", "_")
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
