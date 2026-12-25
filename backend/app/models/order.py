from sqlalchemy import (
    String, Uuid, Numeric, DateTime, JSON, CheckConstraint, Column, func, ForeignKey
)
from .base import Base
import uuid

class OrderStatus(str):
    pending = "pending"
    approved = "approved"
    paid = "paid"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    returned = "returned"

class Order(Base):
    __tablename__ = "order"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    quote_id = Column(
        Uuid, ForeignKey("quote.id", ondelete="CASCADE"), nullable=False,
        comment="Which quote this order was created from"
    )
    supplier_organization_id = Column(
        Uuid, nullable=False,
        comment="The merchant who supplied the items"
    )
    status = Column(
        String(20), nullable=False, default="pending",
        comment="pending, approved, paid, shipped, delivered, cancelled, returned"
    )
    total_with_gst = Column(
        Numeric(12, 2), nullable=False,
        comment="Total amount paid including GST"
    )
    payment_id = Column(
        String(100), nullable=True,
        comment="Simulated payment ID"
    )
    tracking_number = Column(
        String(200), nullable=True,
        comment="Tracking number from delivery partner"
    )
    delivery_address = Column(
        JSON, nullable=True,
        comment="Delivery address details"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    delivered_at = Column(
        DateTime(timezone=True), nullable=True,
        comment="When the order was marked delivered"
    )
    
    __table_args__ = (
        CheckConstraint(
            "total_with_gst > 0", name="chk_order_total_positive"
        ),
    )
    
    def __repr__(self):
        return f"<Order id={self.id} status={self.status} total={self.total_with_gst} supplier={self.supplier_organization_id}>"