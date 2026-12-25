from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class AgentToolProfile(BaseModel):
    """Definition of what an agent tool can do."""
    name: str = Field(..., description="Tool name (search_offers, get_offer, create_quote, request_approval, get_order_status, create_rfq_draft)")
    description: str = Field(..., description="Human-readable description")
    scope: str = Field(
        ..., description="Required profile scope (e.g., 'catalogue.read', 'quote.create')"
    )
    changes_something: bool = Field(
        ..., description="Whether this tool modifies data"
    )

class AgentProfileCreate(BaseModel):
    """Create a new agent profile."""
    agent_app_id: str = Field(..., description="Registered agent application ID")
    scope: Dict[str, Any] = Field(
        ..., description="Which tools/categories the agent can access"
    )
    limits: Dict[str, Any] = Field(
        default_factory=dict,
        description="Limits: max_order_value, max_open_quotes, calls_per_hour"
    )
    ends_at: Optional[str] = Field(
        None, description="ISO timestamp when profile ends; null = never expires"
    )

    @validator("scope")
    def scope_must_have_tools(cls, v):
        """Scope must specify at least one tool."""
        if not v or "tools" not in v or not v["tools"]:
            raise ValueError("scope must include at least one tool")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "agent_app_id": "app_123",
                "scope": {
                    "tools": ["search_offers", "create_quote"],
                    "categories": ["mixer_grinder"],
                    "max_landed_cost": 10000
                },
                "limits": {
                    "max_open_quotes": 5,
                    "calls_per_hour": 100
                }
            }
        }
    }

class AgentProfileResponse(BaseModel):
    """Agent profile details."""
    id: str = Field(..., description="Profile UUID")
    agent_app_id: str = Field(..., description="Registered agent app")
    scope: Dict[str, Any] = Field(..., description="Access scope")
    limits: Dict[str, Any] = Field(..., description="Usage limits")
    ends_at: Optional[str] = Field(
        None, description="Profile expiry; null = active forever"
    )
    is_active: bool = Field(..., description="Whether profile is still active")
    usage: Dict[str, Any] = Field(
        default_factory=dict,
        description="Current usage counts"
    )

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "prof_123",
                "agent_app_id": "app_123",
                "scope": {"tools": ["search_offers"], "categories": ["mixer_grinder"]},
                "limits": {"max_open_quotes": 5},
                "ends_at": None,
                "is_active": True,
                "usage": {"open_quotes": 2, "calls_today": 45}
            }
        }
    }

class AgentTokenRequest(BaseModel):
    """Request to connect an agent (buyer side)."""
    profile_id: str = Field(..., description="Agent profile ID to connect")

    model_config = {
        "json_schema_extra": {
            "example": {"profile_id": "prof_123"}
        }
    }

class AgentConnectResponse(BaseModel):
    """Response when buyer connects an agent."""
    token: str = Field(
        ..., description="Short-lived agent authentication token"
    )
    expires_at: str = Field(
        ..., description="When the token expires (typically 30 minutes)"
    )
    profile: AgentProfileResponse = Field(
        ..., description="Connected profile details"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "token": "eyjwt-fake-token",
                "expires_at": "2026-12-15T10:30:00+05:30",
                "profile": {"id": "prof_123", "is_active": True, "scope": {...}}
            }
        }
    }

class AgentToolCall(BaseModel):
    """Request to call an agent tool."""
    request_id: str = Field(
        ..., description="Unique ID for idempotency"
    )
    purpose: str = Field(
        ..., description="Short reason (max 200 chars): e.g. 'User asked for a 750 W mixer'"
    )
    arguments: Dict[str, Any] = Field(
        ..., description="Tool-specific arguments"
    )

    @validator("purpose")
    def purpose_max_length(cls, v):
        if len(v) > 200:
            raise ValueError("purpose must be at most 200 characters")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "request_id": "4f1c-22",
                "purpose": "User asked for a 750 W mixer",
                "arguments": {"query": "750W mixer", "deliver_to": "411038"}
            }
        }
    }

class AgentToolCallResponse(BaseModel):
    """Response from an agent tool call."""
    status: str = Field(..., description="success, approval_required, refusal, error")
    approval_url: Optional[str] = Field(
        None, description="URL for buyer to approve the quote"
    )
    expires_at: Optional[str] = Field(
        None, description="When this quote/approval expires"
    )
    month: Optional[Dict[str, Any]] = Field(
        None, description="Usage stats: limit, used_and_open"
    )
    order_limit: Optional[Dict[str, Any]] = Field(
        None, description="If over limit: details about the violation"
    )
    result: Optional[Dict[str, Any]] = Field(
        None, description="Tool result data"
    )
    refusal: Optional[Dict[str, Any]] = Field(
        None, description="If refused: code and fields pointing to the problem"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "approval_required",
                "approval_url": "https://shopsherpa.example/approve/7781",
                "expires_at": "2026-12-15T10:35:00+05:30",
                "month": {"limit": 10000, "used_and_open": 5649}
            }
        }
    }

class AgentRevokeRequest(BaseModel):
    """Request to revoke an agent profile."""
    pass

class AgentRevokeResponse(BaseModel):
    """Response when agent is revoked."""
    status: str = Field(..., description="revoked")
    revoked_at: str = Field(..., description="When the profile was revoked")
    cancelled_requests: int = Field(
        0, description="Number of cancelled pending requests"
    )
    released_reservations: int = Field(
        0, description="Number of stock reservations released"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "revoked",
                "revoked_at": "2026-12-15T10:51:03+05:30",
                "cancelled_requests": 1,
                "released_reservations": 1
            }
        }
    }