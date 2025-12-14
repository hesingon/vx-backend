#!/bin/bash

# Database Backup Script for VX Backend
# Run this script regularly to backup your PostgreSQL database

set -e

# Configuration
BACKUP_DIR="/home/$(whoami)/vx-backend/backups"
CONTAINER_NAME="vx-postgres-prod"
DB_USER="postgres"
DB_NAME="vx_app"
RETENTION_DAYS=7

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

# Generate timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/vx_backup_$TIMESTAMP.sql"

echo "Starting database backup..."
echo "Backup file: $BACKUP_FILE"

# Create backup
docker exec $CONTAINER_NAME pg_dump -U $DB_USER $DB_NAME > $BACKUP_FILE

# Compress backup
gzip $BACKUP_FILE
echo "Backup compressed: $BACKUP_FILE.gz"

# Delete old backups (older than RETENTION_DAYS)
find $BACKUP_DIR -name "vx_backup_*.sql.gz" -type f -mtime +$RETENTION_DAYS -delete
echo "Old backups cleaned up (older than $RETENTION_DAYS days)"

# Show backup size
BACKUP_SIZE=$(du -h "$BACKUP_FILE.gz" | cut -f1)
echo "Backup completed successfully! Size: $BACKUP_SIZE"

# Optional: Upload to S3 for off-site backup
# Uncomment and configure if you want to store backups in S3
# aws s3 cp "$BACKUP_FILE.gz" s3://your-backup-bucket/database-backups/


