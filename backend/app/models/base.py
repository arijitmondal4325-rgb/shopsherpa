import uuid
from sqlalchemy import Column, String, Integer, DateTime, Uuid, func
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()


class UUIDMixin:
    """Mixin that adds a UUID primary key id column."""
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )


class OrganizationMixin:
    """Mixin that adds an organization_id column for tenant isolation."""
    organization_id = Column(
        Uuid, nullable=False,
        comment="The organization that owns this record"
    )


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamp columns."""
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(),
        comment="Timestamp when record was created"
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        comment="Timestamp when record was last updated"
    )