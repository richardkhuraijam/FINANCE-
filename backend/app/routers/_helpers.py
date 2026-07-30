"""Pagination helper for list endpoints."""

import math


def paginate(total: int, page: int, page_size: int) -> dict[str, int]:
    pages = max(1, math.ceil(total / page_size)) if page_size else 1
    return {"total": total, "page": page, "page_size": page_size, "pages": pages}
