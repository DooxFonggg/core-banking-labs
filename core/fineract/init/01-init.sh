#!/bin/bash
# Chỉ chạy 1 lần, khi Postgres initdb (volume data còn rỗng).
# Tạo role cho Fineract + 2 database rỗng: tenants (metadata) và default (dữ liệu tenant).
set -e   # Lệnh nào lỗi là dừng script luôn

# Mở psql bằng superuser; ON_ERROR_STOP=1: 1 câu SQL lỗi là bỏ chạy phần còn lại
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
  -- User mà Fineract dùng để kết nối (tách khỏi superuser root)
  CREATE ROLE $FINERACT_DB_USER WITH LOGIN PASSWORD '$FINERACT_DB_PASS';
  -- DB metadata: danh sách tenant, user, quyền
  CREATE DATABASE $FINERACT_TENANTS_DB_NAME OWNER $FINERACT_DB_USER;
  -- DB nghiệp vụ của tenant "default": client, tài khoản, sổ cái
  CREATE DATABASE $FINERACT_TENANT_DEFAULT_DB_NAME OWNER $FINERACT_DB_USER;
  -- Chuyển sang DB tenants
  \c $FINERACT_TENANTS_DB_NAME
  -- Postgres 15 chặn PUBLIC tạo bảng trong schema public -> phải cấp quyền
  GRANT ALL ON SCHEMA public TO $FINERACT_DB_USER;
  -- Chuyển sang DB default, cấp quyền y như trên
  \c $FINERACT_TENANT_DEFAULT_DB_NAME
  GRANT ALL ON SCHEMA public TO $FINERACT_DB_USER;
EOSQL
