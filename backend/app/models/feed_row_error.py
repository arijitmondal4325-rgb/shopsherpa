from sqlalchemy import Column, String, Integer, DateTime, Uuid, JSON, Boolean, func, Text
from sqlalchemy.sql.sqltypes import Boolean as BooleanColumn
from .base import Base
import uuid


class FeedRowError(Base):
    """Model for tracking individual feed row validation errors."""
    __tablename__ = "feed_row_error"

    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    feed_run_id = Column(
        Uuid, nullable=False,
        comment="Which feed run this error belongs to"
    )
    row_index = Column(
        Integer, nullable=False, comment="Zero-based row index in the CSV"
    )
    column_name = Column(
        String(100), nullable=False, comment="Column name that failed validation"
    )
    expected_value = Column(
        String(255), nullable=True, comment="Expected value from schema"
    )
    actual_value = Column(
        String(255), nullable=False, comment="Actual value from CSV"
    )
    error_type = Column(
        String(50), nullable=False, comment="Type of validation error"
    )
    error_message = Column(
        Text, nullable=True, comment="Human-readable error description"
    )
    is_resolved = Column(
        Boolean, default=False, comment="Whether the error has been addressed"
    )
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(),
        comment="Timestamp when error was recorded"
    )

    __table_args__ = (
        {"sqlite_autoincrement": True},
    )

    def __repr__(self):
        return (
            f"<FeedRowError id={self.id} "
            f"feed_run_id={self.feed_run_id} "
            f"row_index={self.row_index} "
            f"error_type={self.error_type}>"
        )