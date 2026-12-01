#!/bin/bash
# Runs once, on first initdb only (empty postgres_data volume).
# Creates the Fineract application role and both required databases:
#   <tenants>  -> Fineract platform metadata (tenants, users, permissions)
#   <default>  -> per-tenant business schema (clients, accounts, ledger)
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
  CREATE ROLE $FINERACT_DB_USER WITH LOGIN PASSWORD '$FINERACT_DB_PASS';
  CREATE DATABASE $FINERACT_TENANTS_DB_NAME OWNER $FINERACT_DB_USER;
  CREATE DATABASE $FINERACT_TENANT_DEFAULT_DB_NAME OWNER $FINERACT_DB_USER;
  GRANT ALL PRIVILEGES ON DATABASE $FINERACT_TENANTS_DB_NAME TO $FINERACT_DB_USER;
  GRANT ALL PRIVILEGES ON DATABASE $FINERACT_TENANT_DEFAULT_DB_NAME TO $FINERACT_DB_USER;
  \c $FINERACT_TENANTS_DB_NAME
  GRANT ALL ON SCHEMA public TO $FINERACT_DB_USER;
  \c $FINERACT_TENANT_DEFAULT_DB_NAME
  GRANT ALL ON SCHEMA public TO $FINERACT_DB_USER;
EOSQL
