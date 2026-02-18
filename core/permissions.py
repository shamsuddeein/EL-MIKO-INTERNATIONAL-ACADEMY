from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def school_admin_required(view_func):
    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if getattr(request.user, "is_school_admin", False):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. This section is only for school administrators.")
        return redirect("core:dashboard")

    return _wrapped


def teacher_or_admin_required(view_func):
    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if getattr(request.user, "is_school_admin", False) or getattr(
            request.user, "is_teacher", False
        ):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. This section is only for teachers and administrators.")
        return redirect("core:dashboard")

    return _wrapped


def has_teacher_scope(user, class_room, subject, session, term):
    if getattr(user, "is_school_admin", False):
        return True
    if not getattr(user, "is_teacher", False):
        return False

    from academics.models import TeacherAssignment

    return TeacherAssignment.objects.filter(
        teacher=user,
        class_room=class_room,
        subject=subject,
        session=session,
        term=term,
    ).exists()


def enforce_teacher_scope_or_403(user, class_room, subject, session, term):
    if has_teacher_scope(user, class_room, subject, session, term):
        return
    if getattr(user, "is_teacher", False):
        raise PermissionDenied(
            "You can only manage scores for your assigned class, subject, session and term."
        )
    raise PermissionDenied("You do not have permission to enter scores.")
