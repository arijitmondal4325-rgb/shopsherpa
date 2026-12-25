from sqlalchemy import (
    Uuid, Integer, DateTime, CheckConstraint, Column, func, ForeignKey, String
)
from .base import Base
import uuid

class StockReservation(Base):
    __tablename__ = "stock_reservation"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    quote_id = Column(
        Uuid, ForeignKey("quote.id", ondelete="CASCADE"), nullable=False,
        comment="Which quote this reservation is for"
    )
    offer_id = Column(
        Uuid, ForeignKey("offer.id"), nullable=False,
        comment="The offer whose stock is reserved"
    )
    quantity = Column(Integer, nullable=False, comment="Quantity reserved")
    reserved_stock = Column(
        Integer, nullable=False,
        comment="How much stock was available when reserved"
    )
    released_at = Column(
        DateTime(timezone=True), nullable=True,
        comment="When the reservation was released (NULL = still active)"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint(
            "quantity > 0", name="chk_reservation_quantity_positive"
        ),
        CheckConstraint(
            "reserved_stock >= quantity",
            name="chk_reserved_enough_stock_at_time"
        ),
    )
    
    def __repr__(self):
        return f"<StockReservation id={self.id} quote_id={self.quote_id} quantity={self.quantity} released={self.released_at}>"