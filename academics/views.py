import csv
from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from openpyxl import Workbook

from core.permissions import school_admin_required
from core.utils import log_action

from .forms import (
    ClassRoomForm,
    GradeBoundaryForm,
    GradeRemarkForm,
    SessionForm,
    StudentForm,
    SubjectForm,
    TeacherAssignmentForm,
    TermForm,
    UploadFileForm,
)
from .importers import import_students
from .models import (
    ClassRoom,
    GradeBoundary,
    GradeRemark,
    Session,
    Student,
    Subject,
    TeacherAssignment,
    Term,
)


def _paginate(request, queryset, per_page=20):
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get("page"))


@login_required
@school_admin_required
def setup_home(request):
    return render(
        request,
        "academics/setup/index.html",
        {
            "session_count": Session.objects.count(),
            "term_count": Term.objects.count(),
            "class_count": ClassRoom.objects.count(),
            "subject_count": Subject.objects.count(),
            "assignment_count": TeacherAssignment.objects.count(),
        },
    )


@login_required
@school_admin_required
def sessions_list(request):
    q = request.GET.get("q", "").strip()
    qs = Session.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/sessions_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def sessions_add(request):
    form = SessionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created session", {"session": item.name})
        messages.success(request, "Session created successfully.")
        return redirect("academics:sessions_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Session"})


@login_required
@school_admin_required
def sessions_edit(request, pk):
    item = get_object_or_404(Session, pk=pk)
    form = SessionForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated session", {"session": item.name})
        messages.success(request, "Session updated successfully.")
        return redirect("academics:sessions_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Session"})


@login_required
@school_admin_required
def sessions_delete(request, pk):
    item = get_object_or_404(Session, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted session", {"session": item.name})
        item.delete()
        messages.success(request, "Session deleted.")
    return redirect("academics:sessions_list")


@login_required
@school_admin_required
def terms_list(request):
    q = request.GET.get("q", "").strip()
    qs = Term.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/terms_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def terms_add(request):
    form = TermForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created term", {"term": item.name})
        messages.success(request, "Term created successfully.")
        return redirect("academics:terms_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Term"})


@login_required
@school_admin_required
def terms_edit(request, pk):
    item = get_object_or_404(Term, pk=pk)
    form = TermForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated term", {"term": item.name})
        messages.success(request, "Term updated successfully.")
        return redirect("academics:terms_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Term"})


@login_required
@school_admin_required
def terms_delete(request, pk):
    item = get_object_or_404(Term, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted term", {"term": item.name})
        item.delete()
        messages.success(request, "Term deleted.")
    return redirect("academics:terms_list")


@login_required
@school_admin_required
def classes_list(request):
    q = request.GET.get("q", "").strip()
    qs = ClassRoom.objects.all()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(arm__icontains=q))
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/classes_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def classes_add(request):
    form = ClassRoomForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created class", {"class": str(item)})
        messages.success(request, "Class created successfully.")
        return redirect("academics:classes_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Class"})


@login_required
@school_admin_required
def classes_edit(request, pk):
    item = get_object_or_404(ClassRoom, pk=pk)
    form = ClassRoomForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated class", {"class": str(item)})
        messages.success(request, "Class updated successfully.")
        return redirect("academics:classes_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Class"})


@login_required
@school_admin_required
def classes_delete(request, pk):
    item = get_object_or_404(ClassRoom, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted class", {"class": str(item)})
        item.delete()
        messages.success(request, "Class deleted.")
    return redirect("academics:classes_list")


@login_required
@school_admin_required
def subjects_list(request):
    q = request.GET.get("q", "").strip()
    qs = Subject.objects.all()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(subject_ar__icontains=q))
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/subjects_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def subjects_add(request):
    form = SubjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created subject", {"subject": item.name})
        messages.success(request, "Subject created successfully.")
        return redirect("academics:subjects_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Subject"})


@login_required
@school_admin_required
def subjects_edit(request, pk):
    item = get_object_or_404(Subject, pk=pk)
    form = SubjectForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated subject", {"subject": item.name})
        messages.success(request, "Subject updated successfully.")
        return redirect("academics:subjects_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Subject"})


@login_required
@school_admin_required
def subjects_delete(request, pk):
    item = get_object_or_404(Subject, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted subject", {"subject": item.name})
        item.delete()
        messages.success(request, "Subject deleted.")
    return redirect("academics:subjects_list")


@login_required
@school_admin_required
def boundaries_list(request):
    q = request.GET.get("q", "").strip()
    qs = GradeBoundary.objects.all()
    if q:
        qs = qs.filter(grade_letter__icontains=q)
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/boundaries_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def boundaries_add(request):
    form = GradeBoundaryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created grade boundary", {"boundary": str(item)})
        messages.success(request, "Boundary created successfully.")
        return redirect("academics:boundaries_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Grade Boundary"})


@login_required
@school_admin_required
def boundaries_edit(request, pk):
    item = get_object_or_404(GradeBoundary, pk=pk)
    form = GradeBoundaryForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated grade boundary", {"boundary": str(item)})
        messages.success(request, "Boundary updated successfully.")
        return redirect("academics:boundaries_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Grade Boundary"})


@login_required
@school_admin_required
def boundaries_delete(request, pk):
    item = get_object_or_404(GradeBoundary, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted grade boundary", {"boundary": str(item)})
        item.delete()
        messages.success(request, "Boundary deleted.")
    return redirect("academics:boundaries_list")


@login_required
@school_admin_required
def remarks_list(request):
    q = request.GET.get("q", "").strip()
    qs = GradeRemark.objects.all()
    if q:
        qs = qs.filter(Q(grade_letter__icontains=q) | Q(remark__icontains=q))
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/remarks_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def remarks_add(request):
    form = GradeRemarkForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created grade remark", {"remark": str(item)})
        messages.success(request, "Remark created successfully.")
        return redirect("academics:remarks_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Add Grade Remark"})


@login_required
@school_admin_required
def remarks_edit(request, pk):
    item = get_object_or_404(GradeRemark, pk=pk)
    form = GradeRemarkForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated grade remark", {"remark": str(item)})
        messages.success(request, "Remark updated successfully.")
        return redirect("academics:remarks_list")
    return render(request, "academics/setup/form.html", {"form": form, "title": "Edit Grade Remark"})


@login_required
@school_admin_required
def remarks_delete(request, pk):
    item = get_object_or_404(GradeRemark, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted grade remark", {"remark": str(item)})
        item.delete()
        messages.success(request, "Remark deleted.")
    return redirect("academics:remarks_list")


@login_required
@school_admin_required
def assignments_list(request):
    q = request.GET.get("q", "").strip()
    qs = TeacherAssignment.objects.select_related(
        "teacher", "class_room", "subject", "session", "term"
    )
    if q:
        qs = qs.filter(
            Q(teacher__username__icontains=q)
            | Q(class_room__name__icontains=q)
            | Q(subject__name__icontains=q)
            | Q(session__name__icontains=q)
            | Q(term__name__icontains=q)
        )
    page_obj = _paginate(request, qs)
    return render(request, "academics/setup/assignments_list.html", {"page_obj": page_obj, "q": q})


@login_required
@school_admin_required
def assignments_add(request):
    form = TeacherAssignmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Created teacher assignment", {"assignment": str(item)})
        messages.success(request, "Teacher assignment created.")
        return redirect("academics:assignments_list")
    return render(
        request,
        "academics/setup/form.html",
        {"form": form, "title": "Add Teacher Assignment"},
    )


@login_required
@school_admin_required
def assignments_edit(request, pk):
    item = get_object_or_404(TeacherAssignment, pk=pk)
    form = TeacherAssignmentForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_action(request.user, "Updated teacher assignment", {"assignment": str(item)})
        messages.success(request, "Teacher assignment updated.")
        return redirect("academics:assignments_list")
    return render(
        request,
        "academics/setup/form.html",
        {"form": form, "title": "Edit Teacher Assignment"},
    )


@login_required
@school_admin_required
def assignments_delete(request, pk):
    item = get_object_or_404(TeacherAssignment, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted teacher assignment", {"assignment": str(item)})
        item.delete()
        messages.success(request, "Teacher assignment deleted.")
    return redirect("academics:assignments_list")


@login_required
@school_admin_required
def students_list(request):
    q = request.GET.get("q", "").strip()
    class_filter = request.GET.get("class_room", "")

    qs = Student.objects.select_related("class_room")
    if q:
        qs = qs.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(admission_no__icontains=q)
            | Q(class_room__name__icontains=q)
        )
    if class_filter:
        qs = qs.filter(class_room_id=class_filter)

    page_obj = _paginate(request, qs, 25)
    classes = ClassRoom.objects.all()

    return render(
        request,
        "academics/students/list.html",
        {"page_obj": page_obj, "q": q, "classes": classes, "class_filter": class_filter},
    )


@login_required
@school_admin_required
def students_add(request):
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        log_action(request.user, "Created student", {"admission_no": student.admission_no})
        messages.success(request, "Student created successfully.")
        return redirect("academics:students_list")
    return render(request, "academics/students/form.html", {"form": form, "title": "Add Student"})


@login_required
@school_admin_required
def students_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        log_action(request.user, "Updated student", {"admission_no": student.admission_no})
        messages.success(request, "Student updated successfully.")
        return redirect("academics:students_list")
    return render(request, "academics/students/form.html", {"form": form, "title": "Edit Student"})


@login_required
@school_admin_required
def students_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        log_action(request.user, "Deleted student", {"admission_no": student.admission_no})
        student.delete()
        messages.success(request, "Student deleted.")
    return redirect("academics:students_list")


@login_required
@school_admin_required
def students_import(request):
    report = None
    form = UploadFileForm()
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            report = import_students(form.cleaned_data["file"])
            log_action(
                request.user,
                "Imported students",
                {
                    "created": report.created,
                    "updated": report.updated,
                    "errors": len(report.errors),
                },
            )
            if not report.errors:
                messages.success(request, "Import completed.")
            else:
                messages.warning(request, "Import completed with errors.")

    return render(
        request,
        "academics/students/import.html",
        {
            "form": form,
            "report": report,
        },
    )


@login_required
@school_admin_required
def students_import_template(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="students_template.csv"'

    writer = csv.writer(response)
    writer.writerow([
        "admission_no",
        "first_name",
        "last_name",
        "class_name",
        "class_arm",
        "gender",
        "date_of_birth",
    ])
    writer.writerow(["ADM001", "Muhammad", "Sani", "Nur 1", "A", "M", "2012-03-12"])
    writer.writerow(["ADM002", "Aisha", "Bello", "Nur 1", "A", "F", "2013-01-05"])
    writer.writerow(["ADM003", "Yusuf", "Abdullahi", "Ibtida’i 2", "B", "M", "2011-09-22"])
    return response


@login_required
@school_admin_required
def students_import_template_xlsx(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Students"
    ws.append([
        "admission_no",
        "first_name",
        "last_name",
        "class_name",
        "class_arm",
        "gender",
        "date_of_birth",
    ])
    ws.append(["ADM001", "Muhammad", "Sani", "Nur 1", "A", "M", "2012-03-12"])
    ws.append(["ADM002", "Aisha", "Bello", "Nur 1", "A", "F", "2013-01-05"])
    ws.append(["ADM003", "Yusuf", "Abdullahi", "Ibtida’i 2", "B", "M", "2011-09-22"])

    data = BytesIO()
    wb.save(data)
    data.seek(0)

    response = HttpResponse(
        data.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="students_template.xlsx"'
    return response
