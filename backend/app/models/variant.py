from sqlalchemy import String, Uuid, JSON, ForeignKey, func, Column
from .base import Base
import uuid

class Variant(Base):
    __tablename__ = "variant"
    
    id = Column(
        Uuid, primary_key=True, default=func.gen_random_uuid(),
        server_default=func.gen_random_uuid()
    )
    product_id = Column(
        Uuid, ForeignKey("product.id", ondelete="CASCADE"), nullable=False,
        comment="Which product this variant belongs to"
    )
    name = Column(
        String(200), nullable=False,
        comment="Variant name, e.g. '750W, 3 jars'"
    )
    sku = Column(
        String(100), nullable=True,
        comment="Merchant SKU"
    )
    attributes = Column(
        JSON, nullable=False, default=dict,
        comment="Variant attributes"
    )
    
    def __repr__(self):
        return f"<Variant id={self.id} name={self.name} product_id={self.product_id}>"