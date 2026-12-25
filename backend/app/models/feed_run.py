from sqlalchemy import (
    Column, String, Integer, DateTime, JSON, Uuid, Enum as SQLEnum,
    ForeignKey, CheckConstraint
)
from .base import UUIDMixin, OrganizationMixin, TimestampMixin
import enum

class FeedRunStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    done = "done"
    failed = "failed"

class FeedRowError:
    """Mixin for feed row error tracking."""
    pass

class FeedRun(UUIDMixin, OrganizationMixin, TimestampMixin):
    __tablename__ = "feed_run"

    feed_id = Column(
        Uuid, ForeignKey("feed.id"), nullable=False,
        comment="Which feed this run belongs to"
    )
    status = Column(
        String(20), nullable=False, default="pending",
        comment="pending, processing, done, failed"
    )
    rows_processed = Column(Integer, nullable=False, default=0, comment="Number of rows processed")
    accepted_rows = Column(Integer, nullable=False, default=0, comment="Rows successfully applied")
    rejected_rows = Column(Integer, nullable=False, default=0, comment="Rows with validation errors")
    error_file_path = Column(
        String(500), nullable=True,
        comment="URL to download error report CSV"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'done', 'failed')",
            name="chk_feed_run_status"
        ),
    )

    def __repr__(self):
        return f"<FeedRun id={self.id} feed_id={self.feed_id} status={self.status} accepted={self.accepted_rows}/{self.rows_processed}>"