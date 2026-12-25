from sqlalchemy import String, Uuid, JSON, Column, func, CheckConstraint
from .base import Base
import uuid

class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The tenant that performed this action"
    )
    action = Column(String(100), nullable=False, comment="Action performed")
    actor_type = Column(String(50), nullable=False, comment="user, agent, system")
    actor_id = Column(Uuid, nullable=True, comment="Who performed the action")
    details = Column(JSON, nullable=False, default=dict, comment="What changed, old/new values")
    ip_address = Column(String(45), nullable=True, comment="IP address of the actor")
    user_agent = Column(String(500), nullable=True, comment="User agent string")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint(
            "action IS NOT NULL AND action != ''",
            name="chk_audit_action_not_empty"
        ),
    )
    
    def __repr__(self):
        return f"<AuditLog id={self.id} action={self.action} actor={self.actor_type}>"