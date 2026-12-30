-- Runs once, when the Postgres volume is first created.
-- The test suite gets its own database so make test-postgres never touches dev data.
CREATE DATABASE users_api_test OWNER users_api;
