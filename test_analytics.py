"""Test analytics endpoint directly"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from database.config import get_db, engine, Base
from database.models import Call, CallLog, ConversationMessage
from sqlalchemy import text

# Test database connection
print("Testing database connection...")
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print(f"✓ Database connected: {result.scalar()}")

# Test querying Call table
print("\nTesting Call query...")
try:
    from sqlalchemy.orm import Session
    db = Session(bind=engine)
    calls = db.query(Call).all()
    print(f"✓ Found {len(calls)} calls")
    
    # Test the metadata field
    if calls:
        call = calls[0]
        print(f"  - call_metadata: {call.call_metadata}")
    else:
        print("  - No calls in database")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Test analytics query
print("\nTesting analytics query...")
try:
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    days = 30
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    total_calls = db.query(Call).filter(
        Call.start_time >= start_date
    ).count()
    print(f"✓ Total calls in last {days} days: {total_calls}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n✓ All tests completed!")
