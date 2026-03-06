"""
FastAPI main application entry point.
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from config import settings
from api.middleware import setup_cors, setup_rate_limiting, setup_error_handlers

# Create FastAPI app
app = FastAPI(
    title="MiniStore API",
    description="MiniStore Backend API for Admin, Cashier, and BackOfHouse portals",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Setup middleware
setup_cors(app)
setup_rate_limiting(app)
setup_error_handlers(app)

# Add request logging middleware
from api.middleware import RequestLoggingMiddleware
app.add_middleware(RequestLoggingMiddleware)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "MiniStore API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint. Includes DB connectivity check."""
    from sqlalchemy import text
    from db.session import engine
    db_ok = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        pass
    status = "healthy" if db_ok else "degraded"
    return {"status": status, "database": "ok" if db_ok else "error"}


# Import and register routers
from api.routes import (
    auth, orders, payments, stores, discounts, fulfillment, files,
    products, categories, users, receipts, tables, qr, store_branding,
    product_options, order_items, ui_labels, backofhouse, translations,
    reports, orders_fulfillment
)

# Register routers - specific routes first, catch-all routes last
# Tables router must be registered before stores router to avoid route conflicts
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(orders.router, prefix="/api/v1", tags=["orders"])
app.include_router(payments.router, prefix="/api/v1", tags=["payments"])
app.include_router(tables.router, prefix="/api/v1", tags=["tables"])  # Before stores to avoid conflicts
app.include_router(stores.router, prefix="/api/v1", tags=["stores"])
app.include_router(store_branding.router, prefix="/api/v1", tags=["stores"])
app.include_router(discounts.router, prefix="/api/v1", tags=["discounts"])
app.include_router(fulfillment.router, prefix="/api/v1", tags=["fulfillment"])
app.include_router(orders_fulfillment.router, prefix="/api/v1", tags=["fulfillment"])
app.include_router(products.router, prefix="/api/v1", tags=["products"])
app.include_router(categories.router, prefix="/api/v1", tags=["categories"])
app.include_router(product_options.router, prefix="/api/v1", tags=["product-options"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])
app.include_router(receipts.router, prefix="/api/v1", tags=["receipts"])
app.include_router(qr.router, prefix="/api/v1", tags=["qr"])
app.include_router(order_items.router, prefix="/api/v1", tags=["order-items"])
app.include_router(ui_labels.router, prefix="/api/v1", tags=["ui-labels"])
app.include_router(backofhouse.router, prefix="/api/v1", tags=["backofhouse"])
app.include_router(translations.router, prefix="/api/v1", tags=["translations"])
app.include_router(reports.router, prefix="/api/v1", tags=["reports"])
# Files router with catch-all route must be registered last
app.include_router(files.router, prefix="/api/v1", tags=["files"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )


