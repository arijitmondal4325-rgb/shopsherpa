from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from .common import Role

class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")

    model_config = {
        "json_schema_extra": {
            "example": {"email": "neha@example.in", "password": "********"}
        }
    }

class RegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password")
    full_name: str = Field(..., description="Display name")
    organization_name: str = Field(..., description="Organization/trading name")
    role: str = Field(default="buyer", description="Requested account role: buyer or merchant")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "neha@example.in",
                "password": "********",
                "full_name": "Neha Kapoor",
                "organization_name": "Sahyadri Home Store",
                "role": "buyer"
            }
        }
    }

class UserResponse(BaseModel):
    id: str = Field(..., description="User UUID")
    email: EmailStr = Field(..., description="User email")
    full_name: str = Field(..., description="Display name")
    role: str = Field(..., description="Primary role")
    organization: dict = Field(..., description="Organization details")
    is_active: bool = Field(..., description="Whether the user is active")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "8c1e...",
                "email": "neha@example.in",
                "full_name": "Neha Kapoor",
                "role": "consumer",
                "organization": {"id": "51aa...", "name": "Sahyadri Home Store"},
                "is_active": True
            }
        }
    }

class RefreshSessionRequest(BaseModel):
    """Request to refresh/extend a session."""
    pass

class MeResponse(BaseModel):
    user: UserResponse
    permissions: List[str] = Field(
        default_factory=list,
        description="List of permission strings the user has"
    )

class LoginResponse(BaseModel):
    access_token: str = Field(..., description="Session cookie token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_at: str = Field(..., description="Session expiry in ISO format")
    user: UserResponse

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "fake-token",
                "token_type": "bearer",
                "expires_at": "2026-12-14T18:30:00+05:30",
                "user": {
                    "id": "8c1e...",
                    "email": "neha@example.in",
                    "full_name": "Neha Kapoor",
                    "role": "consumer",
                    "organization": {"id": "51aa...", "name": "Sahyadri Home Store"},
                    "is_active": True,
                },
            }
        }
    }