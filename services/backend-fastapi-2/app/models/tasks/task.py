from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.enums.statuses import TaskStatus
from app.persist import Base


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint("status IN ('new', 'accepted', 'in_progress', 'done', 'cancelled')", name="ck_tasks_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    complaint_id: Mapped[int] = mapped_column(ForeignKey("complaints.id"), nullable=False)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    accepted_by_org_id: Mapped[int | None] = mapped_column(ForeignKey("organizations.id"), nullable=True)
    accepted_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=TaskStatus.NEW.value)
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    complaint = relationship("Complaint", back_populates="tasks")
    organization = relationship("Organization", back_populates="tasks", foreign_keys=[org_id])
    accepted_by_organization = relationship("Organization", foreign_keys=[accepted_by_org_id])
    accepted_by_user = relationship("User", foreign_keys=[accepted_by_user_id])
    volunteers = relationship("TaskVolunteer", back_populates="task")
