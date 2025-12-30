"""
API utility functions for response formatting.
"""
from typing import List, Optional
from fastapi.responses import JSONResponse
from fastapi import status as http_status

from api.schemas.common import PaginationMeta, SuccessResponse, ErrorResponse, ErrorDetail


def success_response(data, status_code: int = http_status.HTTP_200_OK) -> JSONResponse:
    """Create standardized success response."""
    return JSONResponse(
        status_code=status_code,
        content={"data": data}
    )


def paginated_response(
    data: List,
    page: int,
    limit: int,
    total: int,
    status_code: int = http_status.HTTP_200_OK
) -> JSONResponse:
    """Create standardized paginated response."""
    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    
    pagination = {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }
    
    return JSONResponse(
        status_code=status_code,
        content={
            "data": data,
            "pagination": pagination
        }
    )


def error_response(
    code: str,
    message: str,
    details: Optional[dict] = None,
    status_code: int = http_status.HTTP_400_BAD_REQUEST
) -> JSONResponse:
    """Create standardized error response."""
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or {}
            }
        }
    )

