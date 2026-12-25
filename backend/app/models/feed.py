from sqlalchemy import String, Uuid, JSON, Integer, DateTime, CheckConstraint, Column, func
from .base import Base
import uuid

class Feed(Base):
    __tablename__ = "feed"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The merchant who owns this feed"
    )
    name = Column(String(200), nullable=False, comment="Human-readable feed name")
    mapping = Column(
        JSON, nullable=False, default=dict,
        comment="Column -> field mapping (e.g., {'sku': 'sku', 'price': 'price'})"
    )
    kind = Column(
        String(20), nullable=False, default="full",
        comment="full = complete catalogue, changes = incremental updates"
    )
    mode = Column(
        String(20), nullable=False, default="live",
        comment="test = test run, live = actual updates"
    )
    row_count = Column(Integer, nullable=True, comment="Total rows in the file")
    accepted_count = Column(Integer, nullable=True, default=0, comment="Rows accepted and applied")
    rejected_count = Column(Integer, nullable=True, default=0, comment="Rows rejected due to validation errors")
    file_status = Column(
        String(20), nullable=False, default="pending",
        comment="pending, processing, done, failed"
    )
    file_path = Column(
        String(500), nullable=True,
        comment="Path to stored CSV file in object storage"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "kind IN ('full', 'changes')",
            name="chk_feed_kind"
        ),
        CheckConstraint(
            "mode IN ('test', 'live')",
            name="chk_feed_mode"
        ),
        CheckConstraint(
            "file_status IN ('pending', 'processing', 'done', 'failed')",
            name="chk_feed_status"
        ),
    )
    
    def __repr__(self):
        return f"<Feed id={self.id} name={self.name} status={self.file_status}>"