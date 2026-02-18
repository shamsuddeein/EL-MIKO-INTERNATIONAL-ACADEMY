from typing import Any

from .models import AuditLog


def log_action(actor, action: str, meta: dict[str, Any] | None = None) -> None:
    AuditLog.objects.create(actor=actor, action=action, meta=meta or {})
