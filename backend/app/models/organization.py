from sqlalchemy import String, Uuid, CheckConstraint, Column, func, JSON, DateTime
from .base import Base
import uuid

class Organization(Base):
    __tablename__ = "organization"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    name = Column(String(200), nullable=False, comment="Legal or trading name")
    timezone = Column(
        String(50), nullable=False, default="Asia/Kolkata",
        comment="Used for dates and daily cut-offs"
    )
    settings = Column(
        JSON, nullable=False, default=dict,
        comment="Limits and defaults editable by an administrator before saving"
    )
    status = Column(
        String(20), nullable=False, default="active",
        comment="active, suspended or closed"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'suspended', 'closed')",
            name="chk_organization_status"
        ),
    )
    
    def __repr__(self):
        return f"<Organization id={self.id} name={self.name}>"