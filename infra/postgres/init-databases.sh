#!/bin/sh
set -e

for db in identity question_bank billing ai_assistant learning statistics; do
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres -c "CREATE DATABASE $db"
done
