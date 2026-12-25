import argon2
from fastapi import HTTPException, status
from .config import Settings

password_hasher = argon2.PasswordHasher()

def hash_password(plain_text: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return password_hasher.hash(plain_text)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its hash."""
    try:
        return password_hasher.verify(hashed_password, plain_password)
    except argon2.exceptions.VerifyMismatchError:
        return False

def raise_login_failed():
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )