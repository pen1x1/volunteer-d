from sqlalchemy import CheckConstraint, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.persist import Base


class MapObject(Base):
    __tablename__ = "objects"
    __table_args__ = (
        CheckConstraint("source IN ('manual', 'yandex', '2gis')", name="ck_objects_source"),
        UniqueConstraint("source", "external_id", name="uq_objects_source_external_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    external_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    object_type: Mapped[str | None] = mapped_column("type", String(64), nullable=True)

    complaints = relationship("Complaint", back_populates="map_object")
