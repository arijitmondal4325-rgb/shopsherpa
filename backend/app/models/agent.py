from sqlalchemy import String, Uuid, JSON, DateTime, CheckConstraint, Column, func
from .base import Base
import uuid

class AgentApp(Base):
    __tablename__ = "agent_app"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The buyer who registered this agent"
    )
    name = Column(String(200), nullable=False, comment="Human-readable agent name")
    contact_email = Column(String(254), nullable=False, comment="Contact for the agent developer")
    return_address = Column(
        String(500), nullable=False,
        comment="Webhook URL or callback endpoint for the agent"
    )
    privacy_notice = Column(Text, nullable=True, comment="Privacy notice for the buyer")
    status = Column(
        String(20), nullable=False, default="active",
        comment="active, suspended"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'suspended')",
            name="chk_agent_app_status"
        ),
    )
    
    def __repr__(self):
        return f"<AgentApp id={self.id} name={self.name}>"

class AgentProfile(Base):
    __tablename__ = "agent_profile"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, ForeignKey("organization.id"), nullable=False,
        comment="The buyer who owns this profile"
    )
    agent_app_id = Column(
        Uuid, ForeignKey("agent_app.id"), nullable=False,
        comment="The registered agent program"
    )
    scope = Column(
        JSON, nullable=False, default=dict,
        comment="Which tools, which categories the agent can access"
    )
    limits = Column(
        JSON, nullable=False, default=dict,
        comment="Limits: max order value, max quotes, call limits"
    )
    ends_at = Column(
        DateTime(timezone=True), nullable=True,
        comment="If NULL = never expires; otherwise, expiry time"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "ends_at IS NULL OR ends_at > now()",
            name="chk_profile_not_expired"
        ),
    )
    
    def __repr__(self):
        return f"<AgentProfile id={self.id} buyer_id={self.organization_id} app_id={self.agent_app_id}>"

class AgentToken(Base):
    __tablename__ = "agent_token"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    profile_id = Column(
        Uuid, ForeignKey("agent_profile.id"), nullable=False,
        comment="Which profile this token belongs to"
    )
    token_hash = Column(
        String(128), nullable=False,
        comment="Only hash stored, never raw token. Argon2id"
    )
    expires_at = Column(
        DateTime(timezone=True), nullable=False,
        comment="Token is valid until this time (typically 30 min)"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<AgentToken id={self.id} profile_id={self.profile_id} expires={self.expires_at}>"

class AgentCall(Base):
    __tablename__ = "agent_call"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    profile_id = Column(
        Uuid, ForeignKey("agent_profile.id"), nullable=False,
        comment="Which profile made this call"
    )
    tool_name = Column(String(100), nullable=False, comment="Name of the tool called")
    request_id = Column(
        String(100), nullable=True,
        comment="For idempotency: same request_id returns first result"
    )
    arguments = Column(JSON, nullable=False, comment="JSON arguments sent to the tool")
    result = Column(JSON, nullable=True, comment="JSON result returned to agent")
    status = Column(
        String(50), nullable=False, default="success",
        comment="success, refusal, error"
    )
    latency_ms = Column(Integer, nullable=True, comment="Call latency in milliseconds")
    error_code = Column(String(50), nullable=True, comment="Error code if refusal")
    error_message = Column(String(500), nullable=True, comment="Error message if refusal")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("ix_agent_call_profile_tool", "profile_id", "tool_name"),
    )
    
    def __repr__(self):
        return f"<AgentCall id={self.id} profile_id={self.profile_id} tool={self.tool_name} status={self.status}>"