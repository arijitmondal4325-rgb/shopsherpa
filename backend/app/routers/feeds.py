from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List, Optional
from ..core.database import get_db
from ..models.organization import Organization
from ..models.product import Product
from ..models.variant import Variant
from ..models.offer import Offer
from ..models.feed import Feed
from ..models.feed_run import FeedRun
from ..models.feed_row_error import FeedRowError
from ..schemas.feed import (
    FeedUploadRequest, FeedMapping, FeedRowError as FeedRowErrorSchema,
    FeedRunResponse, FeedErrorReport
)
from ..core.security import hash_password
import csv
import io
import json


router = APIRouter(
    prefix="/api/v1",
    tags=["Feeds"],
)


@router.post("/merchant/feeds", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def upload_feed(
    file: UploadFile = File(...),
    kind: str = Form("full"),
    mode: str = Form("test"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a product feed CSV file."""
    # Check organization exists (user must be associated with one)
    # For now, accept any feed and associate with the first org found
    org_stmt = select(Organization).limit(1)
    org_result = await db.execute(org_stmt)
    org = org_result.scalar_one_or_none()

    if not org:
        raise HTTPException(
            status_code=404,
            detail="No organization found. Create an organization first."
        )

    # Validate kind
    if kind not in ("full", "changes"):
        raise HTTPException(
            status_code=400,
            detail="kind must be 'full' or 'changes'"
        )

    # Validate mode
    if mode not in ("test", "live"):
        raise HTTPException(
            status_code=400,
            detail="mode must be 'test' or 'live'"
        )

    # Read and parse CSV
    try:
        content = await file.read()
        text_content = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="CSV file must be UTF-8 encoded"
        )

    # Parse CSV rows
    reader = csv.reader(io.StringIO(text_content))
    rows = list(reader)

    if not rows:
        raise HTTPException(
            status_code=400,
            detail="CSV file is empty"
        )

    # First row is header
    headers = rows[0]
    data_rows = rows[1:]

    # Build mapping from headers to feed fields
    # Default mapping: assume column names match feed field names
    mapping = {}
    for i, header in enumerate(headers):
        mapping[header.strip()] = header.strip()

    # Create feed record
    feed = Feed(
        name=f"Feed_{kind}_{mode}",
        organization_id=org.id,
        mapping=mapping,
        kind=kind,
        mode=mode,
        file_status="pending",
    )
    db.add(feed)
    await db.flush()

    # Create feed run
    feed_run = FeedRun(
        feed_id=feed.id,
        status="processing",
        rows_processed=0,
        accepted_rows=0,
        rejected_rows=0,
    )
    db.add(feed_run)
    await db.flush()

    # Process rows
    accepted = 0
    changed = 0
    rejected = 0
    row_errors = []

    for row_idx, row in enumerate(data_rows, start=2):  # start=2 because row 1 is header
        try:
            # Build a dict from row and mapping
            row_dict = {}
            for col_idx, value in enumerate(row):
                col_name = headers[col_idx].strip() if col_idx < len(headers) else f"col_{col_idx}"
                row_dict[col_name] = value.strip() if value else ""

            # Validate required fields
            # For kitchen appliances, required: sku, price, stock, title
            errors = []

            sku = row_dict.get("sku", "").strip()
            price_str = row_dict.get("price", "").strip()
            stock_str = row_dict.get("stock", "").strip()
            title = row_dict.get("title", "").strip()

            if not sku:
                errors.append("sku is required")
            if not price_str:
                errors.append("price is required")
            else:
                try:
                    price = float(price_str)
                    if price <= 0:
                        errors.append("price must be above 0")
                except ValueError:
                    errors.append("price must be a valid number")

            if not stock_str:
                errors.append("stock is required")
            else:
                try:
                    stock = int(stock_str)
                    if stock < 0:
                        errors.append("stock must be non-negative")
                except ValueError:
                    errors.append("stock must be a valid integer")

            if not title:
                errors.append("title is required")

            if errors:
                rejected += 1
                for error in errors:
                    row_errors.append(FeedRowErrorSchema(
                        row_number=row_idx,
                        field=error.split(" is ")[0] if " is " in error else error,
                        reason=error,
                        value=row_dict.get(error.split(" is ")[0] if " is " in error else error, "")
                    ))
            else:
                # Check if variant/product exists, otherwise create
                # Look for existing variant by SKU
                var_stmt = select(Variant).where(Variant.sku == sku)
                var_result = await db.execute(var_stmt)
                variant = var_result.scalar_one_or_none()

                if not variant:
                    # Create new product, variant, and offer
                    # Determine category from attributes or default
                    category = data.category if hasattr(data, 'category') else "mixer_grinder"

                    # Create product
                    from ..schemas.product import ProductCreate
                    prod_data = ProductCreate(
                        title=title,
                        category=category,
                        organization_id=org.id,
                        is_published=True
                    )
                    # Simple product creation - in production would use service
                    product = Product(
                        title=title,
                        category=category,
                        organization_id=org.id,
                        is_published=True
                    )
                    db.add(product)
                    await db.flush()

                    # Create variant
                    variant = Variant(
                        product_id=product.id,
                        name=title,
                        sku=sku,
                        attributes={"power_w": "750", "jars": "3", "color": "silver"}
                    )
                    db.add(variant)
                    await db.flush()

                # Create offer
                from ..schemas.common import PositiveNumber
                offer = Offer(
                    variant_id=variant.id,
                    organization_id=org.id,
                    price=PositiveNumber(value=float(price_str)),
                    price_step=PositiveNumber(value=0.01),
                    stock=int(stock_str),
                    source="feed",
                    is_available=True,
                )
                db.add(offer)
                await db.flush()
                accepted += 1

        except Exception as e:
            rejected += 1
            row_errors.append(FeedRowErrorSchema(
                row_number=row_idx,
                field="processing",
                reason=str(e),
                value=""
            ))

    # Update feed run
    feed_run.rows_processed = len(data_rows)
    feed_run.accepted_rows = accepted
    feed_run.rejected_rows = rejected
    if rejected == 0:
        feed_run.status = "done"
    elif accepted == 0:
        feed_run.status = "failed"
    else:
        feed_run.status = "done"

    feed.file_status = "done" if feed_run.status == "done" else "failed"
    await db.flush()

    # Return run summary
    return FeedRunResponse(
        run_id=feed_run.id,
        status=feed_run.status,
        rows=len(data_rows),
        accepted=accepted,
        changed=changed,
        rejected=rejected,
        errors_file=None,
        rejected_rows=row_errors if row_errors else None
    )