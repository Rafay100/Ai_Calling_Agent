"""Test analytics function directly"""
import sys
import asyncio
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from database.config import get_db, engine, SessionLocal
from routes.analytics_routes import get_analytics

async def test():
    print("Testing analytics function directly...")
    try:
        db = SessionLocal()
        result = await get_analytics(days=30, db=db)
        print(f"✓ Analytics result: {result}")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
