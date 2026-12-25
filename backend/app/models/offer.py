from sqlalchemy import (
    String, Numeric, Integer, Uuid, JSON, DateTime, Boolean, CheckConstraint, Column, ForeignKey, func
)
from .base import Base
import uuid

class Offer(Base):
    __tablename__ = "offer"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    variant_id = Column(
        Uuid, ForeignKey("variant.id", ondelete="CASCADE"), nullable=False,
        comment="Which product variant this offer is for"
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The merchant who posted this offer"
    )
    price = Column(
        Numeric(12, 2), nullable=False,
        comment="Price in rupees, without GST"
    )
    price_step = Column(
        Numeric(12, 2), nullable=False, default=0.01,
        comment="Minimum price increment"
    )
    stock = Column(Integer, nullable=False, default=0, comment="Current stock quantity")
    source = Column(
        String(50), nullable=False, default="merchant",
        comment="feed, merchant, operator, suggestion"
    )
    is_available = Column(
        Boolean, nullable=False, default=True,
        comment="Visible to buyers in search results"
    )
    data_quality_score = Column(
        Integer, nullable=True,
        comment="How complete and accurate the data is"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "price > 0", name="chk_offer_price_positive"
        ),
        CheckConstraint(
            "stock >= 0", name="chk_offer_stock_nonnegative"
        ),
    )
    
    def __repr__(self):
        return f"<Offer id={self.id} variant_id={self.variant_id} merchant_id={self.organization_id} price={self.price}>"