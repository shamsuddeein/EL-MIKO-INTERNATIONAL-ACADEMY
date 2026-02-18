from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("dashboard/", views.dashboard, name="dashboard_alt"),
    path("setup/school-profile/", views.school_profile_edit, name="school_profile_edit"),
    path("audit-logs/", views.audit_logs, name="audit_logs"),
]
