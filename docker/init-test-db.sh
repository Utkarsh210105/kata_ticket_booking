#!/bin/sh
# Creates a separate database for the automated test suite.
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<SQL
CREATE DATABASE ${POSTGRES_TEST_DB:-ticketing_test};
SQL
