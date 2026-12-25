from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class QuoteCreate(BaseModel):
    """Schema for creating a quote."""
    offer_id: str = Field(..., description="The offer being quoted")
    quantity: int = Field(..., ge=1, description="Number of units to quote")

    @validator("quantity")
    def quantity_must_be_positive(cls, v):
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        return v


class QuoteResponse(BaseModel):
    """Schema for quote response."""
    id: str
    offer_id: str
    total: float
    gst: float
    total_with_gst: float
    quantity: int
    expires_at: str
    status: str
    reservation_id: Optional[str] = None

    class Config:
        from_attributes = True


class QuoteApprove(BaseModel):
    """Schema for approving a quote."""
    quote_id: str = Field(..., description="The quote to approve")

    @validator("quote_id")
    def quote_id_must_be_valid(cls, v):
        if not v or len(v) < 10:
            raise ValueError("Invalid quote ID")
        return v