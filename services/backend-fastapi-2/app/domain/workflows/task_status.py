from __future__ import annotations

from app.application.common.exceptions import ValidationError
from app.enums.statuses import TaskStatus

TASK_STATUS_TRANSITIONS: dict[str, set[str]] = {
    TaskStatus.NEW.value: {TaskStatus.ACCEPTED.value, TaskStatus.CANCELLED.value},
    TaskStatus.ACCEPTED.value: {TaskStatus.IN_PROGRESS.value, TaskStatus.CANCELLED.value},
    TaskStatus.IN_PROGRESS.value: {TaskStatus.DONE.value, TaskStatus.CANCELLED.value},
    TaskStatus.DONE.value: set(),
    TaskStatus.CANCELLED.value: set(),
}


def ensure_task_transition(current: str, target: str) -> None:
    if current == target:
        return
    allowed = TASK_STATUS_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise ValidationError(
            f"Невозможно перевести задачу из статуса '{current}' в '{target}'. "
            f"Допустимые переходы: {sorted(allowed) or '—'}"
        )
