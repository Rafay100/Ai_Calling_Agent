from database.config import engine
from sqlalchemy import text

try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('✅ Database connection: OK')
        print('✅ Database URL:', engine.url)
except Exception as e:
    print('❌ Database connection: FAILED')
    print('Error:', str(e))
