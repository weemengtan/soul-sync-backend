#!/bin/bash

# Deployment script for Soul Sync Backend on Render.com

echo "🚀 Starting Soul Sync Backend deployment..."

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
until pg_isready -h $DB_HOST -p $DB_PORT -U $DB_USER; do
  echo "Database is unavailable - sleeping"
  sleep 2
done

echo "✅ Database is ready!"

# Run database migrations
echo "🔄 Running database migrations..."
alembic upgrade head

if [ $? -eq 0 ]; then
    echo "✅ Database migrations completed successfully"
else
    echo "❌ Database migrations failed"
    exit 1
fi

# Start the application
echo "🚀 Starting Soul Sync Backend..."
exec uvicorn app.main:app --host 0.0.0.0 --port $PORT
