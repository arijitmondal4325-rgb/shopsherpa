from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete
from typing import List, Optional
from ..core.database import get_db
from ..models.organization import Organization
from ..models.product import Product
from ..models.variant import Variant
from ..models.offer import Offer
from ..schemas.product import (
    ProductCreate, ProductUpdate, ProductResponse,
    VariantCreate, VariantResponse,
    OfferCreate, OfferResponse
)
from ..schemas.common import PositiveNumber


router = APIRouter(
    prefix="/api/v1",
    tags=["Products"],
)


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new product in the catalogue."""
    # Check organization exists
    org_stmt = select(Organization).where(Organization.id == data.organization_id)
    org_result = await db.execute(org_stmt)
    org = org_result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    # Check category is valid
    allowed_categories = ["mixer_grinder", "microwave_oven", "induction_cooker", "refrigerator", "other"]
    if data.category not in allowed_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Category must be one of: {allowed_categories}"
        )

    product = Product(
        title=data.title,
        category=data.category,
        organization_id=data.organization_id,
        is_published=data.is_published if data.is_published is not None else True,
    )
    db.add(product)
    await db.flush()
    await db.refresh(product)

    return ProductResponse(
        id=str(product.id),
        organization_id=str(product.organization_id),
        title=product.title,
        description=product.description,
        category=product.category,
        data_quality_score=product.data_quality_score,
        is_published=product.is_published,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )


@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """List products, optionally filtered by category."""
    stmt = select(Product).where(Product.is_published == True)
    if category:
        # Check category is valid
        allowed_categories = ["mixer_grinder", "microwave_oven", "induction_cooker", "refrigerator", "other"]
        if category not in allowed_categories:
            raise HTTPException(
                status_code=400,
                detail=f"Category must be one of: {allowed_categories}"
            )
        stmt = stmt.where(Product.category == category)

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    products = result.scalars().all()

    return [
        ProductResponse(
            id=str(p.id),
            organization_id=str(p.organization_id),
            title=p.title,
            description=p.description,
            category=p.category,
            data_quality_score=p.data_quality_score,
            is_published=p.is_published,
            created_at=p.created_at,
            updated_at=p.updated_at,
        )
        for p in products
    ]


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single product by ID."""
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return ProductResponse(
        id=str(product.id),
        organization_id=str(product.organization_id),
        title=product.title,
        description=product.description,
        category=product.category,
        data_quality_score=product.data_quality_score,
        is_published=product.is_published,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    data: ProductUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a product."""
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if data.title is not None:
        product.title = data.title
    if data.category is not None:
        allowed_categories = ["mixer_grinder", "microwave_oven", "induction_cooker", "refrigerator", "other"]
        if data.category not in allowed_categories:
            raise HTTPException(
                status_code=400,
                detail=f"Category must be one of: {allowed_categories}"
            )
        product.category = data.category
    if data.is_published is not None:
        product.is_published = data.is_published

    product.updated_at = datetime.now()
    await db.flush()
    await db.refresh(product)

    return ProductResponse(
        id=str(product.id),
        organization_id=str(product.organization_id),
        title=product.title,
        description=product.description,
        category=product.category,
        data_quality_score=product.data_quality_score,
        is_published=product.is_published,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )


@router.post("/products/{product_id}/variants", response_model=VariantResponse, status_code=status.HTTP_201_CREATED)
async def create_variant(
    product_id: str,
    data: VariantCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a variant for a product."""
    # Check product exists
    prod_stmt = select(Product).where(Product.id == product_id)
    prod_result = await db.execute(prod_stmt)
    product = prod_result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    variant = Variant(
        product_id=product_id,
        name=data.name,
        sku=data.sku,
        attributes=data.attributes if data.attributes else {},
    )
    db.add(variant)
    await db.flush()
    await db.refresh(variant)

    return VariantResponse(
        id=str(variant.id),
        product_id=product_id,
        name=variant.name,
        sku=variant.sku,
        attributes=variant.attributes,
        created_at=variant.created_at,
        updated_at=variant.updated_at,
    )


@router.get("/products/{product_id}/variants", response_model=List[VariantResponse])
async def list_variants(
    product_id: str,
    db: AsyncSession = Depends(get_db),
):
    """List variants for a product."""
    stmt = select(Variant).where(Variant.product_id == product_id)
    result = await db.execute(stmt)
    variants = result.scalars().all()

    return [
        VariantResponse(
            id=str(v.id),
            product_id=product_id,
            name=v.name,
            sku=v.sku,
            attributes=v.attributes,
            created_at=v.created_at,
            updated_at=v.updated_at,
        )
        for v in variants
    ]


@router.post("/products/{product_id}/variants/{variant_id}/offers", response_model=OfferResponse, status_code=status.HTTP_201_CREATED)
async def create_offer(
    product_id: str,
    variant_id: str,
    data: OfferCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create an offer for a variant."""
    # Check variant exists
    var_stmt = select(Variant).where(Variant.id == variant_id)
    var_result = await db.execute(var_stmt)
    variant = var_result.scalar_one_or_none()
    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    # Check variant belongs to the product
    if variant.product_id != product_id:
        raise HTTPException(status_code=400, detail="Variant does not belong to this product")

    offer = Offer(
        variant_id=variant_id,
        organization_id=variant.organization_id,
        price=data.price.value,
        price_step=data.price_step.value,
        stock=data.stock,
        is_available=data.is_available,
        source="merchant",
    )
    db.add(offer)
    await db.flush()
    await db.refresh(offer)

    return OfferResponse(
        id=str(offer.id),
        variant_id=offer.variant_id,
        organization_id=offer.organization_id,
        price=offer.price,
        price_step=offer.price_step,
        stock=offer.stock,
        is_available=offer.is_available,
        data_quality_score=offer.data_quality_score,
        source=offer.source,
        created_at=offer.created_at,
        updated_at=offer.updated_at,
    )


@router.get("/products/{product_id}/variants/{variant_id}/offers", response_model=List[OfferResponse])
async def list_offers(
    product_id: str,
    variant_id: str,
    db: AsyncSession = Depends(get_db),
):
    """List offers for a variant."""
    # Check variant exists and belongs to product
    var_stmt = select(Variant).where(
        Variant.id == variant_id,
        Variant.product_id == product_id
    )
    var_result = await db.execute(var_stmt)
    variant = var_result.scalar_one_or_none()
    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    # List offers for this variant
    off_stmt = select(Offer).where(Offer.variant_id == variant_id, Offer.is_available == True)
    off_result = await db.execute(off_stmt)
    offers = off_result.scalars().all()

    return [
        OfferResponse(
            id=str(o.id),
            variant_id=o.variant_id,
            organization_id=o.organization_id,
            price=o.price,
            price_step=o.price_step,
            stock=o.stock,
            is_available=o.is_available,
            data_quality_score=o.data_quality_score,
            source=o.source,
            created_at=o.created_at,
            updated_at=o.updated_at,
        )
        for o in offers
    ]