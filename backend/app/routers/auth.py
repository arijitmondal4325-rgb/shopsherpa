import base64
import json
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..core.database import get_db
from ..models.user import AppUser
from ..models.organization import Organization
from ..schemas.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse, MeResponse
from ..core.security import hash_password, verify_password

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)

@router.post("/login", response_model=LoginResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Start a session with email and password."""
    # Query user by email
    stmt = select(AppUser).where(AppUser.email == data.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Verify password
    verified = verify_password(data.password, user.password_hash)

    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Create session data (frontend stores in secure HttpOnly cookie)
    # Session expires in 10 hours
    session_expires_at = datetime.now(timezone.utc) + timedelta(hours=10)
    session_data = {
        "user_id": str(user.id),
        "organization_id": str(user.organization_id),
        "email": user.email,
        "role": user.role,
        "expires_at": session_expires_at.isoformat(),
    }
    # Base64 encode the session data so access_token is a string
    session_data_encoded = base64.b64encode(json.dumps(session_data).encode()).decode()

    return LoginResponse(
        access_token=session_data_encoded,
        token_type="bearer",
        expires_at=session_expires_at.isoformat(),
    )

@router.post("/register", response_model=UserResponse)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create a new user and organization."""
    # Check if organization already exists
    org_stmt = select(Organization).where(
        Organization.name == data.organization_name
    )
    org_result = await db.execute(org_stmt)
    existing_org = org_result.scalar_one_or_none()

    if existing_org:
        org = existing_org
    else:
        org = Organization(name=data.organization_name)
        db.add(org)
        await db.flush()

    # Check if user already exists in this org
    stmt = select(AppUser).where(
        AppUser.email == data.email,
        AppUser.organization_id == org.id,
    )
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists in this organization",
        )

    # Create the user
    password_hash = hash_password(data.password)
    user = AppUser(
        email=data.email,
        password_hash=password_hash,
        full_name=data.full_name,
        organization_id=org.id,
        roles=["consumer"],  # Start with consumer role
        status="active",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        organization={"id": str(org.id), "name": org.name},
        is_active=user.is_active,
    )

@router.get("/me", response_model=MeResponse)
async def me(
    db: AsyncSession = Depends(get_db),
):
    """Return current user, roles and permissions."""
    # Query the first active user (for demo purposes)
    # In production, read user_id from session cookie
    stmt = select(AppUser).where(AppUser.is_active).limit(1)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user:
        return MeResponse(
            user=UserResponse(
                id=str(user.id),
                email=user.email,
                full_name=user.full_name,
                role=user.role,
                organization={"id": str(user.organization_id), "name": "Organization"},
                is_active=user.is_active,
            ),
            permissions=["product.search", "feed.upload"],
        )

    # Return minimal placeholder
    return MeResponse(
        user=UserResponse(
            id="00000000-0000-0000-0000-000000000000",
            email="",
            full_name="",
            role="consumer",
            organization={"id": "", "name": ""},
            is_active=False,
        ),
        permissions=[],
    )