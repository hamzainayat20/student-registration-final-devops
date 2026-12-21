FROM postgres:16-alpine

COPY init.sql /docker-entrypoint-initdb.d/001-init.sql

HEALTHCHECK --interval=5s --timeout=5s --retries=10 \
  CMD pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" || exit 1
