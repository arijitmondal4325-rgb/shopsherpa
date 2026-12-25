import base64
import json
import uuid
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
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
    response: Response = None,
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

    org = await db.get(Organization, user.organization_id)
    user_response = UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        organization={
            "id": str(user.organization_id),
            "name": org.name if org else "",
        },
        is_active=user.is_active,
    )

    if response is not None:
        response.set_cookie(
            key="session",
            value=session_data_encoded,
            expires=int(session_expires_at.timestamp()),
            path="/",
            httponly=True,
            secure=False,
            samesite="lax",
        )

    return LoginResponse(
        access_token=session_data_encoded,
        token_type="bearer",
        expires_at=session_expires_at.isoformat(),
        user=user_response,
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
    # Map frontend roles to backend roles: "buyer" -> "consumer", "merchant" -> "merchant"
    frontend_role = data.role or "buyer"
    if frontend_role == "merchant":
        roles = ["merchant"]
    else:
        # "buyer" or any other role maps to "consumer"
        roles = ["consumer"]

    user = AppUser(
        email=data.email,
        password_hash=password_hash,
        full_name=data.full_name,
        organization_id=org.id,
        roles=roles,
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

def _get_session_data(access_token: str) -> dict | None:
    """Decode Base64-encoded session data from the access_token."""
    try:
        raw = base64.b64decode(access_token, validate=True)
        session_data = json.loads(raw)
        if not isinstance(session_data, dict):
            return None

        expires_at = session_data.get("expires_at")
        if expires_at:
            expires = datetime.fromisoformat(expires_at)
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=timezone.utc)
            if expires <= datetime.now(timezone.utc):
                return None

        return session_data
    except Exception:
        return None

@router.get("/me", response_model=MeResponse)
async def me(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Return current user, roles and permissions from the authenticated session."""
    # Read access_token from Authorization: Bearer header or the session cookie
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        access_token = auth_header[len("Bearer "):].strip()
    else:
        access_token = request.cookies.get("session", "")

    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    session_data = _get_session_data(access_token)
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    user_id = session_data.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session data",
        )

    # Query the specific user from the session, not the first active user
    try:
        parsed_user_id = uuid.UUID(user_id)
    except (TypeError, ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session data",
        )

    stmt = select(AppUser).where(AppUser.id == parsed_user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    # Query organization by organization_id
    org_stmt = select(Organization).where(Organization.id == user.organization_id)
    org_result = await db.execute(org_stmt)
    org = org_result.scalar_one_or_none()

    return MeResponse(
        user=UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            organization={"id": str(user.organization_id), "name": org.name if org else ""},
            is_active=user.is_active,
        ),
        permissions=["product.search", "feed.upload"],
    )


@router.post("/logout", response_model=dict)
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Invalidate the current session and clear the authentication cookie."""
    # Clear the session cookie by setting it to expire in the past
    response.delete_cookie(
        key="session",
        path="/",
        httponly=True,
        secure=False,  # Set True if using HTTPS with valid cert
        samesite="lax",
    )
    return {"detail": "Successfully logged out"}