from sqlalchemy import String, Text, Uuid, JSON, CheckConstraint, Column, func, DateTime
from .base import Base
import uuid

class AppUser(Base):
    __tablename__ = "app_user"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    email = Column(String(254), nullable=False, unique=True,
                   comment="Sign-in name. UNIQUE within organization.")
    password_hash = Column(
        String(128), nullable=False,
        comment="Argon2id hash, never the password sign-on is used"
    )
    full_name = Column(String(200), nullable=False, comment="Display name")
    roles = Column(
        JSON, nullable=False, default=["consumer"],
        comment="User roles (stored as JSON array for SQLite compatibility)"
    )
    status = Column(
        String(20), nullable=False, default="active",
        comment="active, suspended or disabled"
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The customer that owns the row (tenant)"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        # Note: True unique constraint across organization is enforced by
        # PostgreSQL partial unique index in production
    )
    
    def __repr__(self):
        return f"<AppUser id={self.id} email={self.email} name={self.full_name}>"
    
    @property
    def role(self):
        return self.roles[0] if self.roles else "consumer"
    
    @property
    def is_active(self):
        return self.status == "active"
    
    @property
    def is_disabled(self):
        return self.status == "disabled"