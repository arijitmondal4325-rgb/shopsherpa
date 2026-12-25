from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc, asc
from typing import Optional, List
from ..core.database import get_db
from ..models.organization import Organization
from ..models.product import Product
from ..models.variant import Variant
from ..models.offer import Offer
from ..schemas.search import SearchQuery, SearchFilters, SearchResponse, OfferSummary
from ..schemas.common import PINCode, PositiveNumber


router = APIRouter(
    prefix="/api/v1",
    tags=["Search"],
)


@router.post("/search", response_model=SearchResponse)
async def search_products(
    data: SearchQuery,
    db: AsyncSession = Depends(get_db),
):
    """Search offers by natural language query or structured filters."""
    # Parse the query/filters
    query = data.query.strip() if data.query else ""
    deliver_to = data.deliver_to

    # Build filters from query if no structured filters provided
    if not data.filters and query:
        filters = await _parse_natural_language(query, db)
    else:
        filters = data.filters

    # Start building the query
    stmt = select(Offer).join(Variant).join(Product)

    # Apply category filter
    if filters and filters.category:
        stmt = stmt.where(Product.category == filters.category)

    # Apply attribute filters
    if filters and filters.attributes:
        for attr in filters.attributes:
            stmt = _apply_attribute_filter(stmt, attr)

    # Apply max landed cost filter
    if filters and filters.max_landed_cost is not None:
        stmt = stmt.join(Offer).where(Offer.price <= filters.max_landed_cost)

    # Apply deliver_to PIN code filter
    if deliver_to:
        stmt = stmt.join(Offer).where(
            Offer.deliver_to_op == deliver_to  # This needs the actual column
        )

    # Execute query
    result = await db.execute(stmt)
    offers = result.scalars().unique().all()

    # Build response
    offer_summaries = []
    for offer in offers:
        # Calculate landed cost (simple version: just price for now)
        landed_cost = offer.price

        # Calculate stock age
        stock_age_min = 0  # Would need delivery date calculation

        # Build "why" explanation
        why_for = "Fits your criteria"
        why_against = ""

        offer_summaries.append(OfferSummary(
            offer_id=offer.id,
            title=offer.variant.product.title if offer.variant else "Unknown",
            seller=offer.organization.name if offer.organization else "Unknown",
            landed_cost=landed_cost,
            arrives="2026-12-20",  # Would calculate based on delivery
            stock_age_min=stock_age_min,
            score=90.0,  # Would run ranking algorithm
            why={"for": why_for, "against": why_against}
        ))

    # Determine mode
    mode = "fallback"  # or "assistant" if AI was used

    return SearchResponse(
        understood={
            "category": filters.category if filters else None,
            "attributes": [
                {"name": a.name, "op": a.op, "value": a.value}
                for a in (filters.attributes or [])
            ],
            "max_landed_cost": filters.max_landed_cost if filters else None,
            "deliver_by": filters.deliver_by if filters else None,
        },
        mode=mode,
        ranking_version="rank-1",
        offers=offer_summaries,
        left_out=[]
    )


def _parse_natural_language(query: str, db: AsyncSession):
    """Parse natural language query into structured filters."""
    # Simple placeholder implementation
    # In production, this would use Gemini AI or a rule-based parser
    filters = type('obj', (object,), {})()
    filters.category = None
    filters.attributes = []
    filters.max_landed_cost = None
    filters.deliver_by = None
    return filters


def _apply_attribute_filter(stmt, attr):
    """Apply an attribute filter to the SQL query."""
    # Join and filter based on attribute
    # This is a simplified implementation
    from ..models.variant import Variant
    from ..models.offer import Offer
    return stmt.join(Offer).join(Variant).where(
        Variant.attributes.op(attr.op)(attr.value)
    )