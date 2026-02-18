from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import redirect, render

from academics.models import ClassRoom, Session, Student, Subject, Term

from .forms import SchoolProfileForm
from .models import AuditLog, SchoolProfile
from .permissions import school_admin_required
from .utils import log_action


@login_required
def dashboard(request):
    current_session = Session.objects.filter(is_current=True).first()
    current_term = Term.objects.filter(is_current=True).first()

    stats = {
        "total_students": Student.objects.count(),
        "total_classes": ClassRoom.objects.count(),
        "total_subjects": Subject.objects.count(),
        "current_session": current_session,
        "current_term": current_term,
    }

    class_distribution = (
        Student.objects.values("class_room__name", "class_room__arm")
        .annotate(total=Count("id"))
        .order_by("class_room__name", "class_room__arm")
    )

    return render(
        request,
        "core/dashboard.html",
        {"stats": stats, "class_distribution": class_distribution},
    )


@login_required
def audit_logs(request):
    q = request.GET.get("q", "").strip()
    logs = AuditLog.objects.select_related("actor")
    if q:
        logs = logs.filter(action__icontains=q)

    paginator = Paginator(logs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "core/audit_logs.html", {"page_obj": page_obj, "q": q})


@school_admin_required
def school_profile_edit(request):
    profile = SchoolProfile.objects.first()
    if not profile:
        profile = SchoolProfile(
            name="",
            address="",
        )

    form = SchoolProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=profile,
    )
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        log_action(request.user, "Updated school profile", {"profile_id": saved.id})
        messages.success(request, "School profile updated successfully.")
        return redirect("core:school_profile_edit")

    return render(request, "core/school_profile_form.html", {"form": form, "profile": profile})
