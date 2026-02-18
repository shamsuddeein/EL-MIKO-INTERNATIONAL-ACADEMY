from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from academics.models import ClassRoom, Session, Student, Subject, Term
from .grading import grade_for_total


class Score(models.Model):
    STATUS_DRAFT = "DRAFT"
    STATUS_LOCKED = "LOCKED"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_LOCKED, "Locked"),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="scores")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="scores")
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="scores")
    term = models.ForeignKey(Term, on_delete=models.CASCADE, related_name="scores")
    ca1 = models.PositiveSmallIntegerField(default=0)
    ca2 = models.PositiveSmallIntegerField(default=0)
    exam = models.PositiveSmallIntegerField(default=0)
    total = models.PositiveSmallIntegerField(default=0)
    grade_letter = models.CharField(max_length=2, blank=True)
    remark = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "subject", "session", "term")
        ordering = ["student__admission_no", "subject__name"]

    def clean(self):
        if not 0 <= self.ca1 <= 20:
            raise ValidationError({"ca1": "CA1 must be between 0 and 20."})
        if not 0 <= self.ca2 <= 20:
            raise ValidationError({"ca2": "CA2 must be between 0 and 20."})
        if not 0 <= self.exam <= 60:
            raise ValidationError({"exam": "Exam must be between 0 and 60."})

        expected = self.ca1 + self.ca2 + self.exam
        if self.total != expected:
            raise ValidationError({"total": "Total must equal CA1 + CA2 + Exam."})

        if self.pk:
            old = Score.objects.filter(pk=self.pk).values("status", "ca1", "ca2", "exam").first()
            if old and old["status"] == self.STATUS_LOCKED:
                changed = any(
                    [
                        old["ca1"] != self.ca1,
                        old["ca2"] != self.ca2,
                        old["exam"] != self.exam,
                    ]
                )
                if changed:
                    raise ValidationError("Scores are locked for this term.")

    def save(self, *args, **kwargs):
        self.total = int(self.ca1) + int(self.ca2) + int(self.exam)
        self.grade_letter, self.remark = grade_for_total(self.total)
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.admission_no} - {self.subject.name} ({self.total})"


class PublishRecord(models.Model):
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name="publish_records")
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="publish_records")
    term = models.ForeignKey(Term, on_delete=models.CASCADE, related_name="publish_records")
    published_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="published_results",
    )
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("class_room", "session", "term")
        ordering = ["-published_at"]

    def __str__(self):
        return f"{self.class_room} - {self.session} - {self.term}"


class ResultMeta(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="result_meta")
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    exam_no = models.CharField(max_length=50, blank=True)
    next_term_begins = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("student", "session", "term")

    def clean(self):
        if self.student_id and PublishRecord.objects.filter(
            class_room=self.student.class_room,
            session=self.session,
            term=self.term,
        ).exists():
            raise ValidationError("Scores are locked for this term.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.admission_no} ({self.session}/{self.term})"


class TraitCategory(models.Model):
    ATTITUDE = "ATTITUDE"
    PERFORMANCE = "PERFORMANCE"
    NAME_CHOICES = [
        (ATTITUDE, "Attitude"),
        (PERFORMANCE, "Performance"),
    ]

    name = models.CharField(max_length=20, choices=NAME_CHOICES, unique=True)

    def __str__(self):
        return self.get_name_display()


class TraitItem(models.Model):
    category = models.ForeignKey(TraitCategory, on_delete=models.CASCADE, related_name="items")
    label_en = models.CharField(max_length=100)
    label_ar = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["category__name", "id"]

    def __str__(self):
        return self.label_en


class TraitRating(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="trait_ratings")
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    item = models.ForeignKey(TraitItem, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("student", "session", "term", "item")

    def clean(self):
        if self.student_id and PublishRecord.objects.filter(
            class_room=self.student.class_room,
            session=self.session,
            term=self.term,
        ).exists():
            raise ValidationError("Scores are locked for this term.")
        if not 1 <= self.rating <= 5:
            raise ValidationError({"rating": "Rating must be between 1 and 5."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Comments(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="comments")
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    form_master_comment = models.TextField(blank=True)
    form_master_name = models.CharField(max_length=100, blank=True)
    headmaster_comment = models.TextField(blank=True)
    headmaster_name = models.CharField(max_length=100, blank=True)
    end_year_remarks = models.TextField(blank=True)

    class Meta:
        unique_together = ("student", "session", "term")

    def clean(self):
        if self.student_id and PublishRecord.objects.filter(
            class_room=self.student.class_room,
            session=self.session,
            term=self.term,
        ).exists():
            raise ValidationError("Scores are locked for this term.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Comments {self.student.admission_no} {self.session}/{self.term}"
