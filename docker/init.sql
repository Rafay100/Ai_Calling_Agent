-- ===========================================
-- Database Initialization Script
-- AI Calling Agent
-- ===========================================
-- This script runs when the PostgreSQL container is first created

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For text similarity searches

-- Create indexes for better query performance
-- (Tables will be created by SQLAlchemy on first run)

-- Create view for call statistics
CREATE OR REPLACE VIEW call_stats_daily AS
SELECT 
    DATE(start_time) as call_date,
    COUNT(*) as total_calls,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_calls,
    AVG(duration_seconds) as avg_duration,
    AVG(sentiment_score) as avg_sentiment
FROM calls
GROUP BY DATE(start_time)
ORDER BY call_date DESC;

-- Create view for sentiment analysis
CREATE OR REPLACE VIEW sentiment_summary AS
SELECT 
    sentiment,
    COUNT(*) as call_count,
    AVG(sentiment_score) as avg_score,
    MIN(sentiment_score) as min_score,
    MAX(sentiment_score) as max_score
FROM calls
WHERE sentiment IS NOT NULL
GROUP BY sentiment;

-- Create function to clean up old call logs
CREATE OR REPLACE FUNCTION cleanup_old_logs(days_to_keep INTEGER DEFAULT 90)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM call_logs
    WHERE timestamp < NOW() - (days_to_keep || ' days')::INTERVAL;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Create indexes if tables exist
DO $$
BEGIN
    -- Indexes for calls table
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'calls') THEN
        CREATE INDEX IF NOT EXISTS idx_calls_status ON calls(status);
        CREATE INDEX IF NOT EXISTS idx_calls_start_time ON calls(start_time);
        CREATE INDEX IF NOT EXISTS idx_calls_from_number ON calls(from_number);
        CREATE INDEX IF NOT EXISTS idx_calls_sentiment ON calls(sentiment);
    END IF;
    
    -- Indexes for call_logs table
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'call_logs') THEN
        CREATE INDEX IF NOT EXISTS idx_call_logs_call_id ON call_logs(call_id);
        CREATE INDEX IF NOT EXISTS idx_call_logs_timestamp ON call_logs(timestamp);
        CREATE INDEX IF NOT EXISTS idx_call_logs_event_type ON call_logs(event_type);
    END IF;
    
    -- Indexes for conversation_messages table
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'conversation_messages') THEN
        CREATE INDEX IF NOT EXISTS idx_conv_messages_call_id ON conversation_messages(call_id);
        CREATE INDEX IF NOT EXISTS idx_conv_messages_timestamp ON conversation_messages(timestamp);
    END IF;
END
$$;

-- Insert sample data for testing (optional - comment out in production)
-- Uncomment the following lines to insert test data:
/*
INSERT INTO calls (call_sid, from_number, to_number, status, duration_seconds, summary, sentiment, sentiment_score)
VALUES 
    ('CA001', '+1234567890', '+1987654321', 'completed', 120.5, 'Customer inquired about business hours', 'positive', 0.85),
    ('CA002', '+1122334455', '+1987654321', 'completed', 85.3, 'Appointment booking request', 'neutral', 0.55),
    ('CA003', '+1555666777', '+1987654321', 'completed', 200.0, 'Service inquiry and pricing discussion', 'positive', 0.78);
*/
