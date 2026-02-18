from django.conf import settings
from django.db import models


class SchoolProfile(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=100, blank=True)
    motto = models.CharField(max_length=255, blank=True)
    section_name = models.CharField(max_length=255, default="ISLAMIYYA SECTION")
    logo = models.FileField(upload_to="school_logo/", blank=True)
    logo_url = models.URLField(blank=True)
    bank_name = models.CharField(max_length=120, blank=True)
    account_no = models.CharField(max_length=60, blank=True)
    account_name = models.CharField(max_length=150, blank=True)
    school_fees = models.CharField(max_length=120, blank=True)

    class Meta:
        verbose_name = "School Profile"
        verbose_name_plural = "School Profile"

    def __str__(self) -> str:
        return self.name


class AuditLog(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=255)
    meta = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        actor = self.actor.get_full_name() if self.actor else "System"
        return f"{actor}: {self.action}"
