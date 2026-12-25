import sys
sys.path.insert(0, 'C:\\\\Users\\\\Arijit Mondal\\\\Desktop\\\\e commerce\\\\backend')

import os
os.chdir('C:\\\\Users\\\\Arijit Mondal\\\\Desktop\\\\e commerce\\\\backend')

# Import all models first so SQLAlchemy knows about them
import app.models.base  # noqa: F401 - creates Base
import app.models.organization  # noqa: F401
import app.models.user  # noqa: F401
import app.models.product  # noqa: F401
import app.models.variant  # noqa: F401
import app.models.offer  # noqa: F401
import app.models.quote  # noqa: F401
import app.models.order  # noqa: F401
import app.models.stock_reservation  # noqa: F401
import app.models.feed  # noqa: F401
import app.models.feed_run  # noqa: F401
import app.models.feed_row_error  # noqa: F401

from sqlalchemy.ext.asyncio import create_async_engine
import asyncio

DB_URL = "sqlite+aiosqlite:///shopsherpa_demo.db"
engine = create_async_engine(DB_URL, echo=False)

async def init_db():
    async with engine.begin() as conn:
        # Create all tables based on the SQLAlchemy models
        await conn.run_sync(app.models.base.Base.metadata.create_all)
    print("Database tables created successfully!")

asyncio.run(init_db())
engine.dispose()
print("Done")