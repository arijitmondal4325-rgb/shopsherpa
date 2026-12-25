from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="ShopSherpa API",
    description="AI-powered commerce platform",
    version="0.1.0",
)

# CORS - configure for production origin later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers - register all API v1 endpoints
from app.routers import auth, products, feeds, search, quotes

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(feeds.router)
app.include_router(search.router)
app.include_router(quotes.router)


@app.on_event("startup")
async def startup():
    """Initialize application resources.
    
    Database table creation is best-effort; if PostgreSQL is not available
    the app still starts and health check works.
    """
    # Create all database tables if they don't already exist.
    # Uses the shared Base from app.models.base so all tables (organization,
    # app_user, product, etc.) are registered in the same metadata.
    from sqlalchemy import inspect
    from app.models.base import Base as SharedBase
    
    try:
        from app.core.database import engine as db_engine
        
        async def create_tables():
            async with db_engine.begin() as conn:
                # create_all will only create tables that don't already exist
                await conn.run_sync(SharedBase.metadata.create_all)
            print(f"Database tables initialized: {len(SharedBase.metadata.tables)} tables")
        
        # FastAPI startup event is async, so we can await directly
        await create_tables()
    except Exception as e:
        print(f"Database initialization warning: {e}")
        print("Tables may already exist from a previous run.")