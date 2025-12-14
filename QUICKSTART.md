# Quick Start Commands

## Local Development
```bash
docker-compose up
```

## Production Deployment on AWS Lightsail

### 1. Initial Setup (on server)
```bash
./deploy-lightsail.sh
```

### 2. Deploy Application
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

### 3. Monitor Application
```bash
# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Check health
./health-check.sh

# View running containers
docker ps
```

### 4. Backup & Restore
```bash
# Create backup
./backup-db.sh

# Restore from backup
./restore-db.sh backups/vx_backup_YYYYMMDD_HHMMSS.sql.gz
```

### 5. Update Application
```bash
git pull
docker-compose -f docker-compose.prod.yml up -d --build
```

## Important Files

- `docker-compose.prod.yml` - Production Docker Compose configuration
- `.env.production.example` - Template for environment variables (copy to `.env.production`)
- `deploy-lightsail.sh` - Server setup script
- `DEPLOYMENT_GUIDE.md` - Complete deployment guide
- `backup-db.sh` - Database backup script
- `restore-db.sh` - Database restore script
- `health-check.sh` - Health monitoring script
- `nginx.conf` - Nginx reverse proxy configuration (for HTTPS)

## Configuration Checklist

Before deploying, create `.env.production` from `.env.production.example` and update:

- [ ] DB_PASSWORD (use a strong password)
- [ ] SECRET_KEY (generate with: `openssl rand -hex 32`)
- [ ] WECHAT_APP_ID
- [ ] WECHAT_APP_SECRET
- [ ] S3_ACCESS_KEY_ID
- [ ] S3_SECRET_ACCESS_KEY
- [ ] CORS_ORIGINS (your domain)

## Automated Tasks

### Set up automated backups (run on server):
```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /home/ubuntu/vx-backend/backup-db.sh >> /home/ubuntu/vx-backend/backup.log 2>&1

# Add hourly health check
0 * * * * /home/ubuntu/vx-backend/health-check.sh >> /home/ubuntu/vx-backend/health.log 2>&1
```

See `DEPLOYMENT_GUIDE.md` for complete step-by-step instructions.


