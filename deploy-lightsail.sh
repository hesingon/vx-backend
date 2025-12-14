#!/bin/bash

# AWS Lightsail Deployment Script for VX Backend
# This script automates the setup of your FastAPI backend on AWS Lightsail

set -e  # Exit on error

echo "================================================"
echo "  VX Backend - AWS Lightsail Deployment Setup  "
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Ubuntu/Debian
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$NAME
fi

echo -e "${GREEN}Step 1: Updating system packages...${NC}"
sudo apt-get update -y
sudo apt-get upgrade -y

echo -e "${GREEN}Step 2: Installing Docker...${NC}"
# Install Docker
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    echo -e "${YELLOW}Docker installed. You may need to log out and back in for group changes to take effect.${NC}"
else
    echo "Docker already installed."
fi

echo -e "${GREEN}Step 3: Installing Docker Compose...${NC}"
# Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
else
    echo "Docker Compose already installed."
fi

echo -e "${GREEN}Step 4: Installing Git...${NC}"
# Install Git if not present
if ! command -v git &> /dev/null; then
    sudo apt-get install -y git
else
    echo "Git already installed."
fi

echo -e "${GREEN}Step 5: Setting up firewall...${NC}"
# Configure UFW firewall
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw --force enable

echo -e "${GREEN}Step 6: Creating application directory...${NC}"
# Create app directory
APP_DIR="/home/$USER/vx-backend"
mkdir -p $APP_DIR

echo ""
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}  Server Setup Complete! ✓${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. Clone your repository to: $APP_DIR"
echo "   git clone <your-repo-url> $APP_DIR"
echo ""
echo "2. Edit the production environment file:"
echo "   cd $APP_DIR"
echo "   nano .env.production"
echo ""
echo "3. Start the application:"
echo "   docker-compose -f docker-compose.prod.yml up -d"
echo ""
echo "4. Check logs:"
echo "   docker-compose -f docker-compose.prod.yml logs -f"
echo ""
echo -e "${GREEN}Your API will be available at: http://<your-server-ip>${NC}"
echo ""


