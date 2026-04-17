from __future__ import annotations

from app.application.common.exceptions import ValidationError
from app.enums.statuses import ComplaintStatus

COMPLAINT_STATUS_TRANSITIONS: dict[str, set[str]] = {
    ComplaintStatus.NEW.value: {
        ComplaintStatus.IN_REVIEW.value,
        ComplaintStatus.APPROVED.value,
        ComplaintStatus.REJECTED.value,
    },
    ComplaintStatus.IN_REVIEW.value: {
        ComplaintStatus.APPROVED.value,
        ComplaintStatus.REJECTED.value,
    },
    ComplaintStatus.APPROVED.value: {ComplaintStatus.CONVERTED_TO_TASK.value},
    ComplaintStatus.REJECTED.value: set(),
    ComplaintStatus.CONVERTED_TO_TASK.value: set(),
}


def ensure_complaint_transition(current: str, target: str) -> None:
    if current == target:
        return
    allowed = COMPLAINT_STATUS_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise ValidationError(
            f"Невозможно перевести жалобу из статуса '{current}' в '{target}'. "
            f"Допустимые переходы: {sorted(allowed) or '—'}"
        )
