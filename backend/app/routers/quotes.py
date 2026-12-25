from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from typing import Optional
from datetime import datetime, timedelta, timezone
from ..core.database import get_db
from ..models.organization import Organization
from ..models.user import AppUser
from ..models.product import Product
from ..models.variant import Variant
from ..models.offer import Offer
from ..models.quote import Quote
from ..models.stock_reservation import StockReservation
from ..models.order import Order
from ..schemas.quote import QuoteCreate, QuoteResponse, QuoteApprove
from ..core.security import verify_password


router = APIRouter(
    prefix="/api/v1",
    tags=["Quotes"],
)


# Dependency to get current user from session cookie or header
# For demo: accept X-User-Id header; for production: use session cookie
async def get_current_user(
    db: AsyncSession = Depends(get_db),
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """Get current user from header or session."""
    user_id = x_user_id
    
    # If no header, try to find first active user (demo mode)
    if not user_id:
        stmt = select(AppUser).where(AppUser.is_active).limit(1)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        if user:
            user_id = str(user.id)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide X-User-Id header."
        )
    
    # Query user
    stmt = select(AppUser).where(AppUser.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User inactive or not found"
        )
    
    return user


@router.post("/quotes", response_model=QuoteResponse, status_code=status.HTTP_201_CREATED)
async def create_quote(
    data: QuoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AppUser = Depends(get_current_user),
):
    """Create a quote with 15-minute stock reservation."""
    # Find the offer
    offer_stmt = select(Offer).where(Offer.id == data.offer_id)
    offer_result = await db.execute(offer_stmt)
    offer = offer_result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    if not offer.is_available:
        raise HTTPException(status_code=400, detail="Offer is no longer available")
    
    # Recheck stock
    if offer.stock < data.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available: {offer.stock}, Requested: {data.quantity}"
        )
    
    # Calculate total
    total_price = offer.price * data.quantity
    gst_rate = 0.18  # 18% GST
    gst_amount = total_price * gst_rate
    total_with_gst = total_price + gst_amount
    
    # Create quote with 15-minute expiry
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    quote = Quote(
        organization_id=current_user.organization_id,
        offer_id=offer.id,
        total=total_price,
        gst=gst_amount,
        total_with_gst=total_with_gst,
        quantity=data.quantity,
        expires_at=expires_at,
        status="active",
    )
    db.add(quote)
    await db.flush()
    
    # Create stock reservation
    reservation = StockReservation(
        quote_id=quote.id,
        offer_id=offer.id,
        quantity=data.quantity,
        reserved_stock=offer.stock,
    )
    db.add(reservation)
    await db.flush()
    await db.refresh(quote)
    await db.refresh(reservation)
    
    return QuoteResponse(
        id=str(quote.id),
        offer_id=offer.id,
        total=quote.total,
        gst=quote.gst,
        total_with_gst=quote.total_with_gst,
        quantity=quote.quantity,
        expires_at=quote.expires_at.isoformat(),
        status=quote.status,
        reservation_id=str(reservation.id),
    )


@router.post("/quotes/{quote_id}/approve", response_model=dict)
async def approve_quote(
    quote_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AppUser = Depends(get_current_user),
):
    """Approve a quote and create an order."""
    # Find the quote
    quote_stmt = select(Quote).where(Quote.id == quote_id)
    quote_result = await db.execute(quote_stmt)
    quote = quote_result.scalar_one_or_none()
    
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    if quote.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Not your quote")
    
    if quote.status != "active":
        raise HTTPException(status_code=400, detail="Quote is no longer active")
    
    # Check expiry
    if datetime.now(timezone.utc) > quote.expires_at:
        quote.status = "expired"
        await db.flush()
        raise HTTPException(
            status_code=409,
            detail="Quote has expired. A new quote is required."
        )
    
    # Release any old reservation and create new one
    existing_reservation_stmt = select(StockReservation).where(
        StockReservation.quote_id == quote.id
    )
    existing_reservation_result = await db.execute(existing_reservation_stmt)
    existing_reservation = existing_reservation_result.scalar_one_or_none()
    
    if existing_reservation:
        existing_reservation.released_at = datetime.now(timezone.utc)
    
    # Find the offer and deduct stock
    offer_stmt = select(Offer).where(Offer.id == quote.offer_id)
    offer_result = await db.execute(offer_stmt)
    offer = offer_result.scalar_one_or_none()
    
    if not offer or offer.stock < quote.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock available"
        )
    
    # Create order
    order = Order(
        id=f"ORD-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        quote_id=quote.id,
        supplier_organization_id=offer.organization_id,
        status="pending",
        total_with_gst=quote.total_with_gst,
    )
    db.add(order)
    await db.flush()
    
    # Deduct stock from offer
    offer.stock -= quote.quantity
    if offer.stock == 0:
        offer.is_available = False
    await db.flush()
    
    # Mark quote as used
    quote.status = "used"
    await db.flush()
    
    # Create final order with paid status
    final_order = Order(
        id=f"ORD-{quote.id[:8].upper()}",
        quote_id=quote.id,
        supplier_organization_id=offer.organization_id,
        status="paid",
        total_with_gst=quote.total_with_gst,
        payment_id=f"sim_pay_{quote.id}",
    )
    db.add(final_order)
    await db.flush()
    
    # Log audit action
    # Note: In production, would use proper audit logging
    
    return {
        "order_id": final_order.id,
        "status": "paid",
        "total_with_gst": str(quote.total_with_gst),
        "message": "Order created successfully. Payment simulated.",
        "expires_at": quote.expires_at.isoformat() if False else None,  # Quote already used
    }


@router.post("/quotes/{quote_id}/cancel", response_model=dict)
async def cancel_quote(
    quote_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AppUser = Depends(get_current_user),
):
    """Cancel a quote and release stock reservation."""
    quote_stmt = select(Quote).where(Quote.id == quote_id)
    quote_result = await db.execute(quote_stmt)
    quote = quote_result.scalar_one_or_none()
    
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    if quote.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Not your quote")
    
    if quote.status != "active":
        raise HTTPException(status_code=400, detail="Quote is not active")
    
    # Release reservation
    reservation_stmt = select(StockReservation).where(
        StockReservation.quote_id == quote.id
    )
    reservation_result = await db.execute(reservation_stmt)
    reservation = reservation_result.scalar_one_or_none()
    
    if reservation:
        reservation.released_at = datetime.now(timezone.utc)
    
    # Release stock
    if quote.offer:
        offer = quote.offer
        offer.stock += quote.quantity
        if offer.stock > 0 and not offer.is_available:
            offer.is_available = True
    
    # Mark quote as cancelled
    quote.status = "cancelled"
    await db.flush()
    
    return {
        "status": "cancelled",
        "message": "Quote cancelled. Stock released.",
    }