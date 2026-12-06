from __future__ import annotations

import csv
import io
import logging
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.product import Product
from app.models.sale import Sale, SaleItem

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


class UploadResponse(BaseModel):
    filename: str
    rows_total: int
    rows_inserted: int
    rows_skipped: int
    rows_duplicate: int
    errors: list[str]
    status: str


def _parse_date(value: str) -> Any:
    value = (value or "").strip()
    if not value:
        raise ValueError("empty date")
    for fmt in (
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%d-%b-%Y",
        "%b %d, %Y",
    ):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date format: {value!r}")


def _get_first(row: dict[str, str], *keys: str, default: str = "") -> str:
    for key in keys:
        val = (row.get(key) or "").strip()
        if val:
            return val
    return default


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadResponse:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 10 MB).")

    try:
        decoded = contents.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400, detail=f"File is not valid UTF-8: {exc}"
        ) from exc

    reader = csv.DictReader(io.StringIO(decoded))
    if reader.fieldnames is None:
        raise HTTPException(status_code=400, detail="CSV has no header row.")

    # Normalize header: strip, lowercase, spaces/dashes -> underscore
    reader.fieldnames = [
        f.strip().lower().replace(" ", "_").replace("-", "_")
        for f in reader.fieldnames
    ]

    rows_total = 0
    rows_inserted = 0
    rows_skipped = 0
    rows_duplicate = 0
    errors: list[str] = []

    existing_products: dict[str, Product] = {
        p.product_id: p for p in db.scalars(select(Product)).all()
    }
    existing_sales: dict[str, Sale] = {
        s.sale_id: s for s in db.scalars(select(Sale)).all()
    }
    existing_items: set[tuple[str, str]] = {
        (si.sale_id, si.product_id)
        for si in db.scalars(select(SaleItem)).all()
    }

    try:
        for row_num, row in enumerate(reader, start=2):
            rows_total += 1

            # --- Date ---
            raw_date = _get_first(row, "date", "order_date", "sale_date")
            try:
                order_date = _parse_date(raw_date)
            except ValueError as exc:
                rows_skipped += 1
                errors.append(f"Row {row_num}: {exc}")
                continue

            # --- Product ID ---
            # CSV may have: product_id, product, product_name, sku, item_code
            product_external_id = _get_first(
                row,
                "product_id", "product", "product_name", "sku", "item_code",
            )
            product_name = _get_first(
                row,
                "product_name", "product", "name", "description",
                default="Unknown",
            )

            if not product_external_id:
                rows_skipped += 1
                errors.append(f"Row {row_num}: missing product_id")
                continue

            # If CSV only has product *name* (like "Mechanical Keyboard"),
            # derive a stable ID from it (slug + hash) so re-uploads dedupe.
            if not product_external_id.startswith(("P", "SKU", "ITEM")):
                # Generate deterministic ID from product name
                import hashlib
                digest = hashlib.md5(product_name.encode()).hexdigest()[:8]
                product_external_id = f"P-{digest}"

            product = existing_products.get(product_external_id)
            if product is None:
                try:
                    unit_price = _get_first(row, "selling_price", "unit_price", default="0")
                    cost_price = _get_first(row, "cost_price", "unit_cost", default="0")
                    product = Product(
                        product_id=product_external_id[:20],
                        product_name=product_name[:200],
                        category=(_get_first(row, "category", "region") or None),
                        cost_price=float(cost_price),
                        selling_price=float(unit_price),
                        current_stock=0,
                    )
                except (ValueError, TypeError) as exc:
                    rows_skipped += 1
                    errors.append(f"Row {row_num}: bad numeric value ({exc})")
                    continue
                db.add(product)
                existing_products[product.product_id] = product

            # --- Sale header ---
            # CSV may have: order_id, sale_id, invoice_no
            invoice_no = _get_first(row, "order_id", "sale_id", "invoice_no")
            if not invoice_no:
                invoice_no = uuid.uuid4().hex[:20]

            sale_id = f"INV-{invoice_no}"[:20]

            sale = existing_sales.get(sale_id)
            if sale is None:
                sale = Sale(
                    sale_id=sale_id,
                    date=order_date,
                    customer_id=(_get_first(row, "customer_id") or None),
                )
                db.add(sale)
                existing_sales[sale_id] = sale

            # --- SaleItem (dedup) ---
            key = (sale.sale_id, product.product_id)
            if key in existing_items:
                rows_duplicate += 1
                continue

            try:
                quantity = int(float(_get_first(row, "quantity", "qty", default="1")))
                if quantity < 1:
                    raise ValueError("quantity must be >= 1")
            except (ValueError, TypeError) as exc:
                rows_skipped += 1
                errors.append(f"Row {row_num}: bad quantity ({exc})")
                continue

            try:
                discount = float(_get_first(row, "discount", default="0"))
                if discount < 0:
                    discount = 0.0
            except (ValueError, TypeError):
                discount = 0.0

            db.add(
                SaleItem(
                    sale_id=sale.sale_id,
                    product_id=product.product_id,
                    quantity=quantity,
                    discount=discount,
                )
            )
            existing_items.add(key)
            rows_inserted += 1

        db.commit()

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        logger.exception("CSV upload failed")
        raise HTTPException(
            status_code=500, detail=f"Error processing file: {exc}"
        ) from exc

    return UploadResponse(
        filename=file.filename,
        rows_total=rows_total,
        rows_inserted=rows_inserted,
        rows_skipped=rows_skipped,
        rows_duplicate=rows_duplicate,
        errors=errors[:50],
        status="success",
    )