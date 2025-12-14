# 纵横星洲 Backend API

## 🚀 Quick Links

- **Production Deployment**: See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for AWS Lightsail deployment
- **Quick Start**: See [QUICKSTART.md](QUICKSTART.md) for common commands
- **Local Development**: Continue reading below

---

Backend API service for the 纵横星洲 (Singapore Rental Listings) WeChat Mini Program.

## 🏗️ Tech Stack

- **Framework**: FastAPI (Python 3.10+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0 (Async)
- **Migrations**: Alembic
- **API Documentation**: OpenAPI/Swagger (auto-generated)

## 📋 Features

- ✅ CRUD operations for rental listings
- ✅ User management with WeChat Mini Program authentication
- ✅ Favorites system
- ✅ Advanced filtering (house type, region, price range, etc.)
- ✅ Photo management for listings
- ✅ RESTful API design
- ✅ Async/await for high performance
- ✅ Database migrations with Alembic
- ✅ CORS support for frontend integration

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- PostgreSQL 15
- pip or poetry

### Option 1: Local Development Setup

#### 1. Clone and Setup

```bash
cd vx-backend
```

#### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 4. Setup PostgreSQL Database

Create a PostgreSQL database:

```bash
# Using psql
psql -U postgres
CREATE DATABASE vx_app;
\q
```

Or using Docker:

```bash
docker run --name vx-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=vx_app \
  -p 5432:5432 \
  -d postgres:15
```

#### 5. Configure Environment Variables

Copy the example env file and update it:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=vx_app
DB_USER=postgres
DB_PASSWORD=postgres

# WeChat Mini Program credentials (get from WeChat MP Platform)
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_app_secret
```

#### 6. Run Database Migrations

```bash
# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

#### 7. Start the Development Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

### Option 2: Docker Setup (Recommended for Production)

#### 1. Prerequisites

- Docker
- Docker Compose

#### 2. Start All Services

```bash
cd vx-backend

# Start all services (API + PostgreSQL)
docker-compose up -d

# View logs
docker-compose logs -f api
```

This will:
- Start PostgreSQL on port 5432
- Start the API on port 8000
- Automatically run database migrations
- Enable hot-reload for development

#### 3. Stop Services

```bash
docker-compose down

# To remove volumes (database data) as well:
docker-compose down -v
```

---

## 📡 API Endpoints

### Health Check

```
GET /health
GET /
```

### Listings

```
POST   /api/v1/listings              # Create listing
GET    /api/v1/listings              # Get all listings (with filters)
GET    /api/v1/listings/{id}         # Get single listing
PUT    /api/v1/listings/{id}         # Update listing
DELETE /api/v1/listings/{id}         # Delete listing
POST   /api/v1/listings/{id}/photos  # Add photos to listing
DELETE /api/v1/listings/photos/{id}  # Delete photo
```

### Users

```
POST   /api/v1/users/wechat-login    # WeChat Mini Program login
POST   /api/v1/users                 # Create user (testing)
GET    /api/v1/users/{id}            # Get user
PUT    /api/v1/users/{id}            # Update user
DELETE /api/v1/users/{id}            # Delete user
```

### Favorites

```
POST   /api/v1/favorites             # Add to favorites
DELETE /api/v1/favorites             # Remove from favorites
GET    /api/v1/favorites             # Get user's favorites
GET    /api/v1/favorites/check       # Check if favorited
```

## 🔍 API Usage Examples

### Create a Listing

```bash
curl -X POST "http://localhost:8000/api/v1/listings" \
  -H "Content-Type: application/json" \
  -d '{
    "house_type": "Condo",
    "unit_type": "Whole Unit",
    "region": "Central",
    "nearest_mrt": "Orchard",
    "postal_code": "238801",
    "title": "Luxury 2BR Condo near Orchard",
    "description": "Beautiful condo with great amenities",
    "monthly_rent": 3500,
    "poster_id": "user-id-here",
    "latitude": 1.3048,
    "longitude": 103.8318,
    "photos": [
      {"url": "https://example.com/photo1.jpg", "order": 0},
      {"url": "https://example.com/photo2.jpg", "order": 1}
    ]
  }'
```

### Get Listings with Filters

```bash
# Filter by region and price range
curl "http://localhost:8000/api/v1/listings?regions=Central&regions=East&min_rent=2000&max_rent=4000&limit=20"

# Search in title/description
curl "http://localhost:8000/api/v1/listings?search=condo&sort_by=monthly_rent&sort_order=asc"

# Filter by house type
curl "http://localhost:8000/api/v1/listings?house_types=Condo&house_types=HDB"
```

### Add to Favorites

```bash
curl -X POST "http://localhost:8000/api/v1/favorites?user_id=user-123&listing_id=listing-456"
```

### WeChat Login

```bash
curl -X POST "http://localhost:8000/api/v1/users/wechat-login" \
  -H "Content-Type: application/json" \
  -d '{"code": "wechat-code-from-wx.login"}'
```

## 🗄️ Database Schema

### Users Table
- `id` (UUID, PK)
- `wechat_openid` (String, Unique)
- `name` (String)
- `avatar_url` (String, Optional)
- `created_at`, `updated_at`

### Listings Table
- `id` (UUID, PK)
- `house_type` (Enum: Landed, Apartment, Condo, HDB, Commercial, Office)
- `unit_type` (Enum: Whole Unit, Partial)
- `region` (Enum: North, South, East, West, Central)
- `nearest_mrt` (String)
- `postal_code` (String)
- `title` (String)
- `description` (Text)
- `monthly_rent` (Float)
- `poster_id` (FK → Users)
- `latitude`, `longitude` (Float, Optional)
- `created_at`, `updated_at`

### Photos Table
- `id` (UUID, PK)
- `listing_id` (FK → Listings)
- `url` (String)
- `order` (Integer)
- `created_at`

### Favorites Table
- `id` (UUID, PK)
- `user_id` (FK → Users)
- `listing_id` (FK → Listings)
- `created_at`

## 🔧 Database Migrations

### Create a New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade to specific revision
alembic upgrade <revision_id>

# Downgrade one revision
alembic downgrade -1

# Show current revision
alembic current

# Show migration history
alembic history
```

## 🧪 Testing

### Manual Testing with Swagger UI

Visit http://localhost:8000/docs to access the interactive API documentation where you can test all endpoints.

### Testing with curl

See the API Usage Examples section above.

### Create Test Data

```python
# Run Python shell
python

# Create a test user
import asyncio
from src.database.config import AsyncSessionLocal
from src.users.service import UserService
from src.users.schemas import UserCreate

async def create_test_user():
    async with AsyncSessionLocal() as db:
        service = UserService(db)
        user = await service.create_user(UserCreate(
            name="Test User",
            wechat_openid="test_openid_123"
        ))
        print(f"Created user: {user.id}")
        return user.id

asyncio.run(create_test_user())
```

## 🌐 Deployment

### Deploy to EC2 with Docker Compose

1. **SSH into your EC2 instance**

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

2. **Install Docker and Docker Compose**

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Logout and login again for group changes to take effect
exit
```

3. **Clone the repository**

```bash
git clone <your-repo-url>
cd vx-backend
```

4. **Configure environment**

```bash
cp .env.example .env
nano .env  # Edit with production values
```

5. **Start services**

```bash
docker-compose up -d
```

6. **Check logs**

```bash
docker-compose logs -f api
```

7. **Setup Nginx (Optional, for HTTPS)**

```bash
sudo apt update
sudo apt install nginx certbot python3-certbot-nginx

# Configure Nginx reverse proxy
sudo nano /etc/nginx/sites-available/vx-api

# Add configuration:
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/vx-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

## 📝 Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DB_HOST` | PostgreSQL host | localhost | Yes |
| `DB_PORT` | PostgreSQL port | 5432 | Yes |
| `DB_NAME` | Database name | vx_app | Yes |
| `DB_USER` | Database user | postgres | Yes |
| `DB_PASSWORD` | Database password | postgres | Yes |
| `API_V1_PREFIX` | API prefix | /api/v1 | No |
| `PROJECT_NAME` | Project name | 纵横星洲 API | No |
| `DEBUG` | Debug mode | False | No |
| `CORS_ORIGINS` | Allowed origins | * | No |
| `WECHAT_APP_ID` | WeChat Mini Program App ID | - | Yes (for login) |
| `WECHAT_APP_SECRET` | WeChat Mini Program Secret | - | Yes (for login) |
| `SECRET_KEY` | JWT secret key | - | Yes (production) |

## 🔐 WeChat Mini Program Setup

1. Register on [WeChat Mini Program Platform](https://mp.weixin.qq.com/)
2. Get your `AppID` and `AppSecret`
3. Configure server domain in MP settings:
   - Request domain: `https://your-api-domain.com`
4. Update `.env` with your credentials

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps  # If using Docker
# or
sudo systemctl status postgresql  # If using system PostgreSQL

# Test connection
psql -h localhost -U postgres -d vx_app
```

### Migration Issues

```bash
# Reset migrations (WARNING: This will delete all data)
alembic downgrade base
rm -rf alembic/versions/*
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000
# or
netstat -tulpn | grep 8000

# Kill the process
kill -9 <PID>
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [WeChat Mini Program Documentation](https://developers.weixin.qq.com/miniprogram/dev/framework/)

## 📄 License

MIT License

## 👥 Support

For issues and questions, please create an issue in the repository.


