from enum import Enum


class ComplaintStatus(str, Enum):
    NEW = "new"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONVERTED_TO_TASK = "converted_to_task"


class TaskStatus(str, Enum):
    NEW = "new"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class ObjectSource(str, Enum):
    MANUAL = "manual"
    YANDEX = "yandex"
    DGIS = "2gis"
