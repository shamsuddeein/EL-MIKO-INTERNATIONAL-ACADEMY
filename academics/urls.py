from django.urls import path

from . import views

app_name = "academics"

urlpatterns = [
    path("setup/", views.setup_home, name="setup_home"),
    path("setup/sessions/", views.sessions_list, name="sessions_list"),
    path("setup/sessions/add/", views.sessions_add, name="sessions_add"),
    path("setup/sessions/<int:pk>/edit/", views.sessions_edit, name="sessions_edit"),
    path("setup/sessions/<int:pk>/delete/", views.sessions_delete, name="sessions_delete"),
    path("setup/terms/", views.terms_list, name="terms_list"),
    path("setup/terms/add/", views.terms_add, name="terms_add"),
    path("setup/terms/<int:pk>/edit/", views.terms_edit, name="terms_edit"),
    path("setup/terms/<int:pk>/delete/", views.terms_delete, name="terms_delete"),
    path("setup/classes/", views.classes_list, name="classes_list"),
    path("setup/classes/add/", views.classes_add, name="classes_add"),
    path("setup/classes/<int:pk>/edit/", views.classes_edit, name="classes_edit"),
    path("setup/classes/<int:pk>/delete/", views.classes_delete, name="classes_delete"),
    path("setup/subjects/", views.subjects_list, name="subjects_list"),
    path("setup/subjects/add/", views.subjects_add, name="subjects_add"),
    path("setup/subjects/<int:pk>/edit/", views.subjects_edit, name="subjects_edit"),
    path("setup/subjects/<int:pk>/delete/", views.subjects_delete, name="subjects_delete"),
    path("setup/grading/boundaries/", views.boundaries_list, name="boundaries_list"),
    path("setup/grading/boundaries/add/", views.boundaries_add, name="boundaries_add"),
    path("setup/grading/boundaries/<int:pk>/edit/", views.boundaries_edit, name="boundaries_edit"),
    path("setup/grading/boundaries/<int:pk>/delete/", views.boundaries_delete, name="boundaries_delete"),
    path("setup/grading/remarks/", views.remarks_list, name="remarks_list"),
    path("setup/grading/remarks/add/", views.remarks_add, name="remarks_add"),
    path("setup/grading/remarks/<int:pk>/edit/", views.remarks_edit, name="remarks_edit"),
    path("setup/grading/remarks/<int:pk>/delete/", views.remarks_delete, name="remarks_delete"),
    path("setup/assignments/", views.assignments_list, name="assignments_list"),
    path("setup/assignments/add/", views.assignments_add, name="assignments_add"),
    path("setup/assignments/<int:pk>/edit/", views.assignments_edit, name="assignments_edit"),
    path("setup/assignments/<int:pk>/delete/", views.assignments_delete, name="assignments_delete"),
    path("students/", views.students_list, name="students_list"),
    path("students/add/", views.students_add, name="students_add"),
    path("students/<int:pk>/edit/", views.students_edit, name="students_edit"),
    path("students/<int:pk>/delete/", views.students_delete, name="students_delete"),
    path("students/import/", views.students_import, name="students_import"),
    path("students/import/template/", views.students_import_template, name="students_import_template"),
    path(
        "students/import/template-xlsx/",
        views.students_import_template_xlsx,
        name="students_import_template_xlsx",
    ),
]
