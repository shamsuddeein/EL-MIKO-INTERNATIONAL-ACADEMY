from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Session(models.Model):
    name = models.CharField(max_length=30, unique=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["-name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_current:
            Session.objects.exclude(pk=self.pk).update(is_current=False)


class Term(models.Model):
    name = models.CharField(max_length=30, unique=True)
    order = models.PositiveSmallIntegerField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_current:
            Term.objects.exclude(pk=self.pk).update(is_current=False)


class ClassRoom(models.Model):
    name = models.CharField(max_length=100)
    arm = models.CharField(max_length=20, blank=True)

    class Meta:
        unique_together = ("name", "arm")
        ordering = ["name", "arm"]

    def __str__(self) -> str:
        if self.arm:
            return f"{self.name} {self.arm}"
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    subject_ar = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Student(models.Model):
    GENDER_M = "M"
    GENDER_F = "F"
    GENDER_O = "O"
    GENDER_CHOICES = [(GENDER_M, "Male"), (GENDER_F, "Female"), (GENDER_O, "Other")]

    admission_no = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.PROTECT, related_name="students")

    class Meta:
        ordering = ["admission_no"]

    def __str__(self) -> str:
        return f"{self.admission_no} - {self.full_name}"

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name}".strip()


class GradeBoundary(models.Model):
    min_score = models.PositiveSmallIntegerField()
    max_score = models.PositiveSmallIntegerField()
    grade_letter = models.CharField(max_length=2)

    class Meta:
        ordering = ["-max_score"]

    def clean(self):
        if self.min_score > self.max_score:
            raise ValidationError("Minimum score cannot exceed maximum score.")
        overlap = GradeBoundary.objects.exclude(pk=self.pk).filter(
            min_score__lte=self.max_score,
            max_score__gte=self.min_score,
        )
        if overlap.exists():
            raise ValidationError("Grade boundaries cannot overlap.")

    def __str__(self) -> str:
        return f"{self.grade_letter}: {self.min_score}-{self.max_score}"


class GradeRemark(models.Model):
    grade_letter = models.CharField(max_length=2, unique=True)
    remark = models.CharField(max_length=100)

    class Meta:
        ordering = ["grade_letter"]

    def __str__(self) -> str:
        return f"{self.grade_letter} - {self.remark}"


class TeacherAssignment(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher_assignments",
    )
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("teacher", "class_room", "subject", "session", "term")
        ordering = ["teacher__username"]

    def clean(self):
        if not getattr(self.teacher, "is_teacher", False):
            raise ValidationError("Assigned user must have teacher role.")

    def __str__(self) -> str:
        return (
            f"{self.teacher} - {self.class_room} - {self.subject} "
            f"({self.session}/{self.term})"
        )
