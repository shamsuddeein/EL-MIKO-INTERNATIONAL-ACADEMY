from django.urls import path

from . import views

app_name = "results"

urlpatterns = [
    path("scores/entry/", views.scores_entry, name="scores_entry"),
    path("scores/import/", views.scores_import, name="scores_import"),
    path("scores/import/template/", views.scores_import_template, name="scores_import_template"),
    path(
        "scores/import/template-xlsx/",
        views.scores_import_template_xlsx,
        name="scores_import_template_xlsx",
    ),
    path("scores/review/", views.scores_review, name="scores_review"),
    path("publish/", views.publish_index, name="publish"),
    path("publish/reopen/", views.publish_reopen, name="publish_reopen"),
    path("results/", views.results_home, name="results_home"),
    path("results/student/<str:admission_no>/", views.student_result, name="student_result"),
    path(
        "results/student/<str:admission_no>/pdf/",
        views.student_result_pdf,
        name="student_result_pdf",
    ),
]
