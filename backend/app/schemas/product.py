from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from ..schemas.common import PositiveNumber


class ProductCreate(BaseModel):
    """Schema for creating a new product."""
    title: str = Field(..., min_length=1, max_length=300, description="Product title")
    category: str = Field(..., description="Product category (mixer_grinder, microwave_oven, etc.)")
    organization_id: str = Field(..., description="Organization ID")
    is_published: Optional[bool] = Field(True, description="Whether product is visible in catalogue")

    @validator("category")
    def validate_category(cls, v):
        allowed = ["mixer_grinder", "microwave_oven", "induction_cooker", "refrigerator", "other"]
        if v not in allowed:
            raise ValueError(f"Category must be one of: {allowed}")
        return v


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    title: Optional[str] = Field(None, min_length=1, max_length=300, description="Product title")
    category: Optional[str] = Field(None, description="Product category")
    is_published: Optional[bool] = Field(None, description="Whether product is visible in catalogue")

    @validator("category")
    def validate_category(cls, v):
        if v is not None:
            allowed = ["mixer_grinder", "microwave_oven", "induction_cooker", "refrigerator", "other"]
            if v not in allowed:
                raise ValueError(f"Category must be one of: {allowed}")
        return v


class ProductResponse(BaseModel):
    """Schema for product response."""
    id: str
    organization_id: str
    title: str
    description: Optional[str] = None
    category: str
    data_quality_score: Optional[int] = None
    is_published: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class VariantCreate(BaseModel):
    """Schema for creating a product variant."""
    name: str = Field(..., min_length=1, description="Variant name, e.g. '750W, 3 jars'")
    sku: Optional[str] = Field(None, description="Merchant SKU")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="Variant attributes")

    @validator("name")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Variant name must not be empty")
        return v.strip()


class VariantResponse(BaseModel):
    """Schema for variant response."""
    id: str
    product_id: str
    name: str
    sku: Optional[str]
    attributes: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OfferCreate(BaseModel):
    """Schema for creating an offer."""
    price: PositiveNumber = Field(..., description="Price in rupees without GST")
    price_step: PositiveNumber = Field(ge=0.01, description="Minimum price increment")
    stock: int = Field(..., ge=0, description="Current stock quantity")
    is_available: bool = Field(True, description="Whether offer is visible in search")

    @validator("stock")
    def validate_stock(cls, v):
        if v < 0:
            raise ValueError("Stock must be non-negative")
        return v


class OfferResponse(BaseModel):
    """Schema for offer response."""
    id: str
    variant_id: str
    organization_id: str
    price: float
    price_step: float
    stock: int
    is_available: bool
    data_quality_score: Optional[int] = None
    source: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True