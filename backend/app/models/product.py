from sqlalchemy import (
    String, Text, Uuid, JSON, Integer, Boolean, DateTime, CheckConstraint, Column, func
)
from .base import Base
import uuid

class Product(Base):
    __tablename__ = "product"
    
    id = Column(
        Uuid, primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()
    )
    organization_id = Column(
        Uuid, nullable=False,
        comment="The merchant who posted this product (NULL = shared catalogue)"
    )
    title = Column(String(300), nullable=False, comment="Product title")
    description = Column(Text, nullable=True, comment="Product description")
    category = Column(
        String(100), nullable=False,
        comment="Kitchen appliances category value"
    )
    data_quality_score = Column(
        Integer, nullable=True,
        comment="0-100 score based on feed data completeness"
    )
    is_published = Column(
        Boolean, nullable=False, default=True,
        comment="Published products are visible in the catalogue"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    __table_args__ = (
        CheckConstraint(
            "category IN ('mixer_grinder', 'microwave_oven', 'induction_cooker', 'refrigerator', 'other')",
            name="chk_product_category"
        ),
    )
    
    def __repr__(self):
        return f"<Product id={self.id} title={self.title} category={self.category}>"