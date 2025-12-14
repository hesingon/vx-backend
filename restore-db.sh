#!/bin/bash

# Restore Database Script for VX Backend
# Usage: ./restore-db.sh backup_file.sql.gz

set -e

CONTAINER_NAME="vx-postgres-prod"
DB_USER="postgres"
DB_NAME="vx_app"

if [ -z "$1" ]; then
    echo "Usage: ./restore-db.sh <backup_file.sql.gz>"
    echo ""
    echo "Available backups:"
    ls -lh backups/
    exit 1
fi

BACKUP_FILE=$1

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "WARNING: This will restore the database from: $BACKUP_FILE"
echo "Current database will be DROPPED and recreated!"
read -p "Are you sure you want to continue? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Restore cancelled."
    exit 0
fi

echo "Decompressing backup..."
gunzip -c $BACKUP_FILE > /tmp/restore_temp.sql

echo "Stopping API container..."
docker-compose -f docker-compose.prod.yml stop api

echo "Restoring database..."
cat /tmp/restore_temp.sql | docker exec -i $CONTAINER_NAME psql -U $DB_USER $DB_NAME

echo "Cleaning up..."
rm /tmp/restore_temp.sql

echo "Starting API container..."
docker-compose -f docker-compose.prod.yml start api

echo "Database restored successfully!"


