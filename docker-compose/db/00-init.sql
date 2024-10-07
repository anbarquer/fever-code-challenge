CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS events (
    id UUID DEFAULT gen_random_uuid(),
    event_id INTEGER,
    title TEXT NOT NULL,
    start_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_date DATE NOT NULL,
    end_time TIME NOT NULL,
    min_price FLOAT DEFAULT 0.0,
    max_price FLOAT DEFAULT 0.0
);

CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Create a hypertable optimized for start_date
SELECT create_hypertable('events', 'start_date', if_not_exists => TRUE);

-- Create indexes to optimize queries involving start_date, start_time, end_date, and end_time
CREATE INDEX IF NOT EXISTS idx_start_datetime ON events (start_date, start_time);
CREATE INDEX IF NOT EXISTS idx_end_datetime ON events (end_date, end_time);

-- Avoid duplicates: same event cannot start simultaneously having the same start and end
ALTER TABLE events ADD UNIQUE (event_id, start_date, start_time);

-- Increase max_connections allowing service scalling
ALTER SYSTEM SET max_connections = 10000;

