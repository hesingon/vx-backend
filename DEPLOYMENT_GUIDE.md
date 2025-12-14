# AWS Lightsail Deployment Guide - VX Backend

Complete step-by-step guide to deploy your FastAPI backend on AWS Lightsail using Docker Compose.

---

## 📋 Prerequisites

- AWS Account
- GitHub repository (or way to transfer files)
- Basic command line knowledge
- Your WeChat Mini Program credentials

---

## 💰 Cost Estimate

- **Lightsail Instance**: $12-20/month (2GB RAM recommended)
- **S3 Storage**: ~$1-3/month
- **Total**: ~$15-25/month

---

## 🚀 Part 1: Create AWS Lightsail Instance

### Step 1: Create Instance

1. Go to [AWS Lightsail Console](https://lightsail.aws.amazon.com/)
2. Click **"Create instance"**
3. Select:
   - **Instance location**: Singapore (ap-southeast-1) - closest to your users
   - **Platform**: Linux/Unix
   - **Blueprint**: OS Only → **Ubuntu 22.04 LTS**
   - **Instance plan**: 
     - For testing: **$5/month** (512MB RAM, 1 vCPU)
     - **Recommended**: **$12/month** (2GB RAM, 1 vCPU) ✅
     - For production: **$20/month** (4GB RAM, 2 vCPU)

4. Name your instance: `vx-backend-prod`
5. Click **"Create instance"**

### Step 2: Configure Networking

1. Go to your instance → **Networking** tab
2. Under **IPv4 Firewall**, add rules:
   - ✅ SSH (22) - Already added
   - ✅ HTTP (80) - Click "Add rule" → Custom → TCP → 80
   - ✅ HTTPS (443) - Click "Add rule" → Custom → TCP → 443

3. (Optional) Create a **Static IP**:
   - Go to **Networking** tab
   - Click "Create static IP"
   - Attach to your instance
   - Note: First static IP is FREE!

---

## 🔧 Part 2: Initial Server Setup

### Step 1: Connect to Your Server

Option A: **Using Lightsail Console** (easiest)
```bash
# Click "Connect using SSH" button in Lightsail console
```

Option B: **Using SSH from your computer**
```bash
# Download the SSH key from Lightsail
# Then connect:
ssh -i /path/to/key.pem ubuntu@YOUR_SERVER_IP
```

### Step 2: Run Deployment Script

On your **LOCAL MACHINE**, upload the deployment script:

```bash
# Upload the script to your server
scp -i /path/to/key.pem deploy-lightsail.sh ubuntu@YOUR_SERVER_IP:~/

# Or if using Lightsail console, paste the script content directly
```

On your **SERVER**, run the script:

```bash
# Make it executable
chmod +x deploy-lightsail.sh

# Run it
./deploy-lightsail.sh
```

**Note**: After the script completes, you may need to log out and back in for Docker permissions to take effect:
```bash
exit
# Then reconnect
```

---

## 📦 Part 3: Deploy Your Application

### Step 1: Transfer Your Code

**Option A: Using Git (Recommended)**

```bash
# On your server
cd ~
git clone https://github.com/YOUR_USERNAME/vx-backend.git
cd vx-backend
```

**Option B: Using SCP from your local machine**

```bash
# On your LOCAL machine, from your project directory
scp -i /path/to/key.pem -r /Users/dariushe/Desktop/side/vx-backend ubuntu@YOUR_SERVER_IP:~/
```

### Step 2: Configure Environment Variables

```bash
# On your server
cd ~/vx-backend

# Edit the production environment file
nano .env.production
```

**IMPORTANT: Update these values:**

1. **Database Password** (REQUIRED):
   ```
   DB_PASSWORD=YourStrongPassword123!@#
   ```

2. **JWT Secret Key** (REQUIRED):
   ```bash
   # Generate a secure key
   openssl rand -hex 32
   # Copy the output and paste it as SECRET_KEY
   SECRET_KEY=your_generated_key_here
   ```

3. **WeChat Credentials** (REQUIRED):
   ```
   WECHAT_APP_ID=your_actual_app_id
   WECHAT_APP_SECRET=your_actual_app_secret
   ```

4. **AWS S3 Credentials** (for image uploads):
   ```
   S3_ACCESS_KEY_ID=your_aws_access_key
   S3_SECRET_ACCESS_KEY=your_aws_secret_key
   S3_BUCKET_NAME=vx-app-photos
   S3_REGION=ap-southeast-1
   ```

5. **CORS Origins** (Optional but recommended):
   ```
   CORS_ORIGINS=https://yourdomain.com,https://servicewechat.com
   ```

Save and exit (Ctrl+X, then Y, then Enter)

### Step 3: Build and Start the Application

```bash
# Build the Docker images
docker-compose -f docker-compose.prod.yml build

# Start the services in detached mode
docker-compose -f docker-compose.prod.yml up -d

# Check if containers are running
docker ps
```

You should see two containers:
- `vx-postgres-prod` (database)
- `vx-api-prod` (your API)

### Step 4: Verify Deployment

```bash
# Check logs
docker-compose -f docker-compose.prod.yml logs -f api

# Test the API
curl http://localhost/health

# Test from outside
curl http://YOUR_SERVER_IP/health
```

Expected response:
```json
{"status":"healthy"}
```

---

## 🌐 Part 4: Set Up Domain (Optional but Recommended)

### Option 1: Using Lightsail DNS

1. Go to Lightsail Console → **Networking** → **DNS zones**
2. Click **"Create DNS zone"**
3. Enter your domain: `yourdomain.com`
4. Create an **A record**:
   - Subdomain: `api` (or leave blank for root)
   - Resolves to: Your Lightsail instance
5. Update your domain registrar's nameservers to Lightsail's nameservers

### Option 2: Using Your Existing DNS Provider

1. Add an **A record** pointing to your Lightsail static IP:
   ```
   Type: A
   Name: api (or @)
   Value: YOUR_STATIC_IP
   TTL: 3600
   ```

---

## 🔒 Part 5: Enable HTTPS (SSL/TLS)

### Using Let's Encrypt (Free SSL)

```bash
# On your server
cd ~/vx-backend

# Install certbot
sudo apt-get update
sudo apt-get install -y certbot

# Stop the API temporarily
docker-compose -f docker-compose.prod.yml down

# Get SSL certificate
sudo certbot certonly --standalone -d api.yourdomain.com

# Create SSL directory
mkdir -p ssl

# Copy certificates
sudo cp /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem ssl/
sudo cp /etc/letsencrypt/live/api.yourdomain.com/privkey.pem ssl/
sudo chmod 644 ssl/*

# Start with Nginx (includes HTTPS)
docker-compose -f docker-compose.prod.yml --profile with-nginx up -d
```

**Auto-renewal**:
```bash
# Add to crontab
sudo crontab -e

# Add this line:
0 0 1 * * certbot renew --quiet && docker-compose -f /home/ubuntu/vx-backend/docker-compose.prod.yml restart nginx
```

---

## 🔍 Part 6: Monitoring & Maintenance

### Check Application Status

```bash
# Check running containers
docker ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# View specific service logs
docker-compose -f docker-compose.prod.yml logs -f api
docker-compose -f docker-compose.prod.yml logs -f db

# Check resource usage
docker stats
```

### Common Commands

```bash
# Restart services
docker-compose -f docker-compose.prod.yml restart

# Stop services
docker-compose -f docker-compose.prod.yml down

# Update application (after git pull)
git pull
docker-compose -f docker-compose.prod.yml up -d --build

# View database
docker exec -it vx-postgres-prod psql -U postgres -d vx_app
```

### Backup Database

```bash
# Create backup
docker exec vx-postgres-prod pg_dump -U postgres vx_app > backup_$(date +%Y%m%d).sql

# Restore backup
cat backup_20231214.sql | docker exec -i vx-postgres-prod psql -U postgres vx_app
```

---

## 📊 Part 7: AWS S3 Setup for Image Uploads

### Step 1: Create S3 Bucket

1. Go to [AWS S3 Console](https://s3.console.aws.amazon.com/)
2. Click **"Create bucket"**
3. Settings:
   - **Bucket name**: `vx-app-photos` (must be globally unique)
   - **Region**: Asia Pacific (Singapore) - ap-southeast-1
   - **Block Public Access**: Uncheck (we need public read access for images)
   - Click "Create bucket"

### Step 2: Configure Bucket Policy

1. Go to bucket → **Permissions** → **Bucket Policy**
2. Add this policy (replace `vx-app-photos` with your bucket name):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::vx-app-photos/*"
    }
  ]
}
```

### Step 3: Create IAM User for API Access

1. Go to [AWS IAM Console](https://console.aws.amazon.com/iam/)
2. Click **Users** → **Add users**
3. User name: `vx-backend-s3-user`
4. Access type: **Programmatic access**
5. Attach policy: **AmazonS3FullAccess** (or create a custom policy for just your bucket)
6. **Save the Access Key ID and Secret Access Key** (you'll need these for `.env.production`)

---

## 🧪 Part 8: Testing Your Deployment

### Test Endpoints

```bash
# Health check
curl http://YOUR_SERVER_IP/health

# API root
curl http://YOUR_SERVER_IP/

# API documentation
# Open in browser: http://YOUR_SERVER_IP/docs
```

### Test from WeChat Mini Program

Update your WeChat Mini Program config:
```javascript
const API_BASE_URL = 'http://YOUR_SERVER_IP/api/v1';
// Or with domain: 'https://api.yourdomain.com/api/v1'
```

---

## 🛠️ Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose -f docker-compose.prod.yml logs

# Check if ports are in use
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep :5432

# Rebuild from scratch
docker-compose -f docker-compose.prod.yml down -v
docker-compose -f docker-compose.prod.yml up -d --build
```

### Database connection issues

```bash
# Check if database is running
docker ps | grep postgres

# Test database connection
docker exec vx-postgres-prod psql -U postgres -d vx_app -c "SELECT 1;"

# Check database logs
docker-compose -f docker-compose.prod.yml logs db
```

### Out of memory

```bash
# Check memory usage
free -h
docker stats

# Solution: Upgrade to larger Lightsail plan
```

### Permission denied errors

```bash
# Fix Docker permissions
sudo usermod -aG docker $USER
# Log out and back in
```

---

## 📈 Performance Optimization Tips

1. **Enable connection pooling** (already configured in SQLAlchemy)
2. **Use Redis for caching** (optional, add to docker-compose)
3. **Monitor logs** regularly
4. **Set up automated backups**
5. **Use CloudFlare** for DDoS protection and CDN (optional)

---

## 🔐 Security Checklist

- ✅ Changed default database password
- ✅ Generated secure SECRET_KEY
- ✅ Configured firewall (UFW)
- ✅ Only exposed necessary ports (80, 443, 22)
- ✅ Disabled DEBUG mode in production
- ✅ Set up CORS properly
- ✅ Keep Docker images updated
- ✅ Regular security patches: `sudo apt-get update && sudo apt-get upgrade`

---

## 📞 Support & Resources

- **AWS Lightsail Docs**: https://docs.aws.amazon.com/lightsail/
- **Docker Docs**: https://docs.docker.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/

---

## 🎉 You're Done!

Your WeChat Mini Program backend is now running on AWS Lightsail!

**Your API is available at:**
- `http://YOUR_SERVER_IP/`
- `http://YOUR_SERVER_IP/docs` (API documentation)
- `http://YOUR_SERVER_IP/api/v1/` (API endpoints)

**Next Steps:**
1. Test all your endpoints
2. Update WeChat Mini Program to use your production API
3. Monitor logs and performance
4. Set up regular backups

Good luck! 🚀


