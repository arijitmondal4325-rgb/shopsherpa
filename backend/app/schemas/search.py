from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import date

class FilterCondition(BaseModel):
    """A single filter condition."""
    name: str = Field(..., description="Attribute name (e.g., 'power_w', 'max_landed_cost')")
    op: str = Field(
        "=", description="Operator: =, <, >, <=, >="
    )
    value: Any = Field(..., description="Value to compare against")

    model_config = {
        "json_schema_extra": {
            "example": {"name": "power_w", "op": "=", "value": 750}
        }
    }

class SearchFilters(BaseModel):
    """Structured filters for product search."""
    category: Optional[str] = Field(
        None, description="Product category (mixer_grinder, etc.)"
    )
    attributes: Optional[List[FilterCondition]] = Field(
        None, description="List of attribute filter conditions"
    )
    max_landed_cost: Optional[float] = Field(
        None, description="Maximum total landed cost in rupees"
    )
    deliver_by: Optional[str] = Field(
        None, description="Required delivery date (ISO format YYYY-MM-DD)"
    )
    deliver_to: Optional[str] = Field(
        None, description="6-digit Indian PIN code for delivery"
    )

    @validator("deliver_to")
    def validate_pin_code(cls, v):
        if v is not None:
            v = str(v)
            if not v.isdigit() or len(v) != 6:
                raise ValueError("PIN code must be a 6-digit number")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "category": "mixer_grinder",
                "attributes": [{"name": "power_w", "op": "=", "value": 750}],
                "max_landed_cost": 4000,
                "deliver_by": "2026-12-19",
                "deliver_to": "411038"
            }
        }
    }

class SearchQuery(BaseModel):
    """Complete search request."""
    query: str = Field(..., description="Natural language search query")
    filters: Optional[SearchFilters] = Field(
        None, description="Structured filters (if already extracted)"
    )
    deliver_to: Optional[str] = Field(
        None, description="6-digit PIN code for delivery"
    )
    cursor: Optional[str] = Field(
        None, description="Pagination cursor for large result sets"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "750 watt mixer grinder under 4000 by Saturday",
                "deliver_to": "411038"
            }
        }
    }

class OfferSummary(BaseModel):
    """Summary of an offer for search results."""
    offer_id: str = Field(..., description="Offer UUID")
    title: str = Field(..., description="Product title")
    seller: str = Field(..., description="Merchant/organization name")
    landed_cost: float = Field(..., description="Total landed cost in rupees")
    arrives: str = Field(..., description="Expected delivery date")
    stock_age_min: Optional[int] = Field(
        None, description="Stock age in minutes (for freshness scoring)"
    )
    score: Optional[float] = Field(
        None, description="Deterministic ranking score"
    )
    why: Optional[dict] = Field(
        None, description="Reasons for offer ranking (fields: for, against)"
    )

    model_config = {
        "from_attributes": True,
    }

class SearchResponse(BaseModel):
    """Response from product search."""
    understood: dict = Field(
        description="Parsed query: category, attributes, max_landed_cost, deliver_by"
    )
    mode: str = Field(
        description="'assistant' if AI was used, 'fallback' if word search"
    )
    ranking_version: str = Field(
        description="Version of the ranking algorithm used"
    )
    offers: List[OfferSummary] = Field(
        default_factory=list,
        description="Ranked list of matching offers"
    )
    left_out: Optional[List[dict]] = Field(
        default_factory=list,
        description="Offers excluded and why"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                " understood": {
                    "category": "mixer_grinder",
                    "attributes": [{"name": "power_w", "op": "=", "value": 750}],
                    "max_landed_cost": 4000,
                    "deliver_by": "2026-12-19"
                },
                "mode": "assistant",
                "ranking_version": "rank-5",
                "offers": [
                    {
                        "offer_id": "off_a1",
                        "title": "Vayu 750 W Mixer Grinder",
                        "seller": "Sahyadri Home Store",
                        "landed_cost": 3499,
                        "arrives": "2026-12-17",
                        "score": 98.6,
                        "why": {"for": "Fits everything, stock is fresh", "against": "Another offer is 51 cheaper but arrives on 21 Dec"}
                    }
                ],
                "left_out": []
            }
        }
    }