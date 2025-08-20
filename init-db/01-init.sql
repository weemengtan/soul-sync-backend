-- Initialize Soul Sync Database
-- This script runs when the PostgreSQL container starts

-- Create the soulsync database
CREATE DATABASE soulsync;

-- Create the soulsync user
CREATE USER soulsync WITH PASSWORD 'soulsync_dev_password';

-- Grant all privileges on the soulsync database to the soulsync user
GRANT ALL PRIVILEGES ON DATABASE soulsync TO soulsync;

-- Connect to the soulsync database
\c soulsync;

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO soulsync;

-- Grant table privileges (for future tables)
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO soulsync;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO soulsync;

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
