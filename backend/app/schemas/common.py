from pydantic import BaseModel, Field, validator
from typing import Optional, List, Any, Dict
import re


class Role:
    """Role enumeration for user/actor types."""
    CONSUMER: str = "consumer"
    MERCHANT: str = "merchant"
    CATALOGUE_MANAGER: str = "catalogue_manager"
    APPROVER: str = "approver"
    OPERATOR: str = "operator"

    choices: list = [
        CONSUMER, MERCHANT, CATALOGUE_MANAGER, APPROVER, OPERATOR
    ]


class NonEmptyString:
    """Validator that ensures a string field is non-empty after stripping."""
    
    @classmethod
    def validate(cls, v: str) -> str:
        """Pydantic V2 field validator."""
        if not isinstance(v, str):
            return v
        stripped = v.strip()
        if not stripped:
            raise ValueError("This field must not be empty")
        return stripped


class PositiveNumber(BaseModel):
    """Field that must be a positive number."""
    value: float = Field(..., gt=0, description="Must be greater than 0")
    
    @validator("value")
    def must_be_number(cls, v: float) -> float:
        if v is not None and not isinstance(v, (int, float)):
            raise ValueError("Must be a numeric value")
        return v


class PINCode:
    """6-digit Indian PIN code validator."""
    code: str = Field(
        ..., min_length=6, max_length=6,
        description="6-digit Indian postal PIN code"
    )

    @validator("code")
    def must_be_digits(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("PIN code must contain only digits")
        return v


class OrderQuantity:
    """Quantity of items in an order or quote."""
    quantity: int = Field(
        ..., ge=1, description="Number of items, must be at least 1"
    )

    @validator("quantity")
    def must_be_positive_int(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        if v != int(v):
            raise ValueError("Quantity must be an integer")
        return int(v)