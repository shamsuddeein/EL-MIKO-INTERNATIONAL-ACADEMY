from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("academics", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="TraitCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "name",
                    models.CharField(
                        choices=[("ATTITUDE", "Attitude"), ("PERFORMANCE", "Performance")],
                        max_length=20,
                        unique=True,
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Score",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("ca1", models.PositiveSmallIntegerField(default=0)),
                ("ca2", models.PositiveSmallIntegerField(default=0)),
                ("exam", models.PositiveSmallIntegerField(default=0)),
                ("total", models.PositiveSmallIntegerField(default=0)),
                ("grade_letter", models.CharField(blank=True, max_length=2)),
                ("remark", models.CharField(blank=True, max_length=100)),
                (
                    "status",
                    models.CharField(
                        choices=[("DRAFT", "Draft"), ("LOCKED", "Locked")],
                        default="DRAFT",
                        max_length=10,
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "session",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="academics.session"),
                ),
                (
                    "student",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="academics.student"),
                ),
                (
                    "subject",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="academics.subject"),
                ),
                (
                    "term",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scores", to="academics.term"),
                ),
            ],
            options={
                "ordering": ["student__admission_no", "subject__name"],
                "unique_together": {("student", "subject", "session", "term")},
            },
        ),
        migrations.CreateModel(
            name="ResultMeta",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("exam_no", models.CharField(blank=True, max_length=50)),
                ("next_term_begins", models.DateField(blank=True, null=True)),
                (
                    "session",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.session"),
                ),
                (
                    "student",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="result_meta", to="academics.student"),
                ),
                (
                    "term",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.term"),
                ),
            ],
            options={"unique_together": {("student", "session", "term")}},
        ),
        migrations.CreateModel(
            name="PublishRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("published_at", models.DateTimeField(auto_now_add=True)),
                (
                    "class_room",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="publish_records", to="academics.classroom"),
                ),
                (
                    "published_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="published_results",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "session",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="publish_records", to="academics.session"),
                ),
                (
                    "term",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="publish_records", to="academics.term"),
                ),
            ],
            options={
                "ordering": ["-published_at"],
                "unique_together": {("class_room", "session", "term")},
            },
        ),
        migrations.CreateModel(
            name="TraitItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("label_en", models.CharField(max_length=100)),
                ("label_ar", models.CharField(blank=True, max_length=100)),
                (
                    "category",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="results.traitcategory"),
                ),
            ],
            options={"ordering": ["category__name", "id"]},
        ),
        migrations.CreateModel(
            name="TraitRating",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rating", models.PositiveSmallIntegerField()),
                (
                    "item",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="results.traititem"),
                ),
                (
                    "session",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.session"),
                ),
                (
                    "student",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="trait_ratings", to="academics.student"),
                ),
                (
                    "term",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.term"),
                ),
            ],
            options={"unique_together": {("student", "session", "term", "item")}},
        ),
        migrations.CreateModel(
            name="Comments",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("form_master_comment", models.TextField(blank=True)),
                ("form_master_name", models.CharField(blank=True, max_length=100)),
                ("headmaster_comment", models.TextField(blank=True)),
                ("headmaster_name", models.CharField(blank=True, max_length=100)),
                ("end_year_remarks", models.TextField(blank=True)),
                (
                    "session",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.session"),
                ),
                (
                    "student",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="academics.student"),
                ),
                (
                    "term",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academics.term"),
                ),
            ],
            options={"unique_together": {("student", "session", "term")}},
        ),
    ]
