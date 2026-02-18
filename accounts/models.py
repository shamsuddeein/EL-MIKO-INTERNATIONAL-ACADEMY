from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = "school_admin"
    ROLE_TEACHER = "teacher"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "School Admin"),
        (ROLE_TEACHER, "Teacher"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_ADMIN)

    @property
    def is_school_admin(self) -> bool:
        return self.role == self.ROLE_ADMIN or self.is_superuser

    @property
    def is_teacher(self) -> bool:
        return self.role == self.ROLE_TEACHER

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
