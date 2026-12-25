import os
import sys

# Change to the backend directory
os.chdir('C:\\Users\\Arijit Mondal\\Desktop\\e commerce\\backend')

# IMPORT ALL MODELS BEFORE starting the server
# This is CRITICAL: SQLAlchemy's Base.metadata must know about all tables
# before the server starts handling requests.
# Without these imports, tables like "app_user" and "organization" would be missing.
import app.models.base  # Creates Base = declarative_base()
import app.models.organization  # Registers "organization" table
import app.models.user  # Registers "app_user" table
import app.models.product  # Registers "product" table
import app.models.variant  # Registers "variant" table
import app.models.offer  # Registers "offer" table
import app.models.quote  # Registers "quote" table
import app.models.order  # Registers "order" table
import app.models.stock_reservation  # Registers "stock_reservation" table
import app.models.feed  # Registers "feed" table
import app.models.feed_run  # Registers "feed_run" table
import app.models.feed_row_error  # Registers "feed_row_error" table

# Note: Do NOT call create_all() here.
# The FastAPI app handles table creation on first DB connection
# via alembic migrations or direct SQLAlchemy calls.
# Premature create_all() can cause issues with existing databases.

import uvicorn

if __name__ == '__main__':
    uvicorn.run(
        'app.main:app',
        host='0.0.0.0',
        port=8000,
        reload=False
    )