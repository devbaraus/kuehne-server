#!/bin/bash
set -e

# The main database, user, and password are already created by docker-compose environment variables
# POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

# Create test database if it doesn't exist
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    SELECT 'CREATE DATABASE ${DATABASE_TEST_NAME:-test_kuehne_nagel}'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${DATABASE_TEST_NAME:-test_kuehne_nagel}');
EOSQL

echo "Database initialization completed successfully"

