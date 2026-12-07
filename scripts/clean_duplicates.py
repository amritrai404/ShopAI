"""One-time cleanup: remove duplicate sale_items."""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text  # noqa: E402

from app.db.session import SessionLocal  # noqa: E402


def main() -> int:
    with SessionLocal() as db:
        before = db.execute(text("SELECT COUNT(*) FROM sale_items")).scalar_one()
        db.execute(
            text(
                """
                DELETE FROM sale_items a
                USING sale_items b
                WHERE a.id > b.id
                  AND a.sale_id = b.sale_id
                  AND a.product_id = b.product_id
                """
            )
        )
        db.commit()
        after = db.execute(text("SELECT COUNT(*) FROM sale_items")).scalar_one()

    print(f"Before: {before} rows")
    print(f"After:  {after} rows")
    print(f"Removed: {before - after} duplicates")
    return 0


if __name__ == "__main__":
    sys.exit(main())