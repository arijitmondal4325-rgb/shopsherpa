from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class FeedRowError(BaseModel):
    """Error for a single CSV row."""
    row_number: int = Field(..., description="1-based row number in the CSV")
    field: str = Field(..., description="CSV column name that failed validation")
    reason: str = Field(..., description="Human-readable reason for rejection")
    value: Optional[Any] = Field(
        None, description="The raw value that failed (optional)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {"row_number": 4, "field": "price", "reason": "must be above 0"}
        }
    }

class FeedMapping(BaseModel):
    """Mapping of CSV columns to feed fields."""
    csv_column: str = Field(..., description="Exact column name as in the CSV file")
    feed_field: str = Field(..., description="Field in the feed schema (e.g., 'sku', 'price', 'stock')")
    required: bool = Field(
        False, description="Whether this column is required"
    )
    unit: Optional[str] = Field(
        None, description="Unit of measurement (e.g., 'W' for power, 'pcs' for pieces)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {"csv_column": "SKU", "feed_field": "sku", "required": True}
        }
    }

class FeedUploadRequest(BaseModel):
    """Request to upload a product feed CSV."""
    file_content: str = Field(
        ..., description="Base64-encoded CSV content or raw CSV text"
    )
    kind: str = Field(
        "full",
        description="full = complete catalogue, changes = incremental updates"
    )
    mode: str = Field(
        "test",
        description="test = test run, live = actual updates"
    )
    mapping: Optional[FeedMapping] = Field(
        None, description="Column mapping if not auto-detected"
    )

    @validator("kind")
    def validate_kind(cls, v):
        if v not in ("full", "changes"):
            raise ValueError("kind must be 'full' or 'changes'")
        return v

    @validator("mode")
    def validate_mode(cls, v):
        if v not in ("test", "live"):
            raise ValueError("mode must be 'test' or 'live'")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "file_content": "sku,price,stock\nVAYU-750-R3,3499,11\n",
                "kind": "full",
                "mode": "test"
            }
        }
    }

class FeedRunResponse(BaseModel):
    """Response after a feed import run."""
    run_id: str = Field(..., description="Unique run identifier")
    status: str = Field(..., description="pending, processing, done, failed")
    rows: int = Field(..., description="Total rows in the file")
    accepted: int = Field(..., description="Rows accepted and applied")
    changed: int = Field(
        0, description="Rows that changed existing offers"
    )
    rejected: int = Field(
        0, description="Rows rejected due to validation errors"
    )
    errors_file: Optional[str] = Field(
        None, description="URL to download error report"
    )
    rejected_rows: Optional[List[FeedRowError]] = Field(
        default_factory=list,
        description="List of row-level errors"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "run_id": "run_812",
                "status": "done",
                "rows": 1240,
                "accepted": 1231,
                "changed": 48,
                "rejected": 9,
                "errors_file": "/api/v1/files/err_812"
            }
        }
    }

class FeedErrorReport(BaseModel):
    """Error report for a failed feed run."""
    run_id: str
    errors: List[FeedRowError]
    total_rows: int
    message: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "run_id": "run_812",
                "errors": [{"row_number": 4, "field": "price", "reason": "must be above 0"}],
                "total_rows": 1240,
                "message": "9 rows rejected out of 1240 total"
            }
        }
    }