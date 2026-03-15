"""Test database and API"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from database.config_sqlite import init_db, engine, Base

print("Creating database tables...")
init_db()
print("✅ Database tables created!")

# Test query
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print("✅ Database query successful!")

print("\nNow restart the application:")
print("  uvicorn app.main:app --reload")
