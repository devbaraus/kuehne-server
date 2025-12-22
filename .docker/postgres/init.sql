-- This file is executed after the default database is created
-- The main database and user are already created by POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

-- Create test database
CREATE DATABASE test_kuehne_nagel;

-- Grant privileges on test database to the default user
GRANT ALL PRIVILEGES ON DATABASE test_kuehne_nagel TO postgres;
