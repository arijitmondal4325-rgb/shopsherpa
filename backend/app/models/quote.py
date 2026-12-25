from sqlalchemy import (
    Uuid, Integer, String, Numeric, DateTime, JSON, Boolean, CheckConstraint,
    Column, func, ForeignKey
)
from .base import Base
import uuid

class Quote(Base):
    __tablename__ = "quote"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The buyer organization"
    )
    offer_id = Column(
        Uuid, ForeignKey("offer.id", ondelete="CASCADE"), nullable=False,
        comment="The offer being quoted"
    )
    total = Column(
        Numeric(12, 2), nullable=False,
        comment="Total price without GST"
    )
    gst = Column(
        Numeric(12, 2), nullable=False, default=0.0,
        comment="Goods and Services Tax amount"
    )
    total_with_gst = Column(
        Numeric(12, 2), nullable=False,
        comment="Total price including GST"
    )
    quantity = Column(Integer, nullable=False, comment="Number of units")
    expires_at = Column(
        DateTime(timezone=True), nullable=False,
        comment="Quote expires at this time (15 minutes typical)"
    )
    status = Column(
        String(20), nullable=False, default="active",
        comment="active, expired, used, refunded"
    )
    reservation_id = Column(
        Uuid, ForeignKey("stock_reservation.id"), nullable=True,
        comment="Link to stock reservation"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint(
            "total > 0", name="chk_quote_total_positive"
        ),
    )
    
    def __repr__(self):
        return f"<Quote id={self.id} offer_id={self.offer_id} total={self.total} expires={self.expires_at}>"