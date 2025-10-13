#!/bin/bash
# SheetCopilot Quick Deployment Script
# Supports: Docker, Cloud Run, Railway

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   SheetCopilot Deployment Script      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from example...${NC}"
    cp .env.example .env
    echo -e "${RED}❌ Please edit .env file with your API keys before deploying!${NC}"
    echo -e "${YELLOW}   Required: GEMINI_API_KEY, API_KEY${NC}"
    exit 1
fi

# Source environment variables
source .env

# Check required variables
if [ -z "$GEMINI_API_KEY" ]; then
    echo -e "${RED}❌ GEMINI_API_KEY not set in .env${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Environment variables loaded${NC}"
echo ""

# Main menu
echo "Choose deployment target:"
echo "  1) Local (Docker Compose)"
echo "  2) Google Cloud Run"
echo "  3) Railway"
echo "  4) Build Docker image only"
echo "  5) Run tests"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo -e "${BLUE}🐳 Starting local deployment with Docker Compose...${NC}"
        
        # Check if Docker is running
        if ! docker info > /dev/null 2>&1; then
            echo -e "${RED}❌ Docker is not running. Please start Docker.${NC}"
            exit 1
        fi
        
        # Build and start
        docker-compose up --build
        ;;
        
    2)
        echo -e "${BLUE}☁️  Deploying to Google Cloud Run...${NC}"
        
        # Check if gcloud is installed
        if ! command -v gcloud &> /dev/null; then
            echo -e "${RED}❌ gcloud CLI not found. Please install: https://cloud.google.com/sdk/docs/install${NC}"
            exit 1
        fi
        
        # Get project ID
        read -p "Enter GCP Project ID: " PROJECT_ID
        
        if [ -z "$PROJECT_ID" ]; then
            echo -e "${RED}❌ Project ID required${NC}"
            exit 1
        fi
        
        echo -e "${YELLOW}Building and pushing image...${NC}"
        gcloud builds submit --tag gcr.io/$PROJECT_ID/sheetcopilot-api
        
        echo -e "${YELLOW}Deploying to Cloud Run...${NC}"
        gcloud run deploy sheetcopilot-api \
            --image gcr.io/$PROJECT_ID/sheetcopilot-api \
            --platform managed \
            --region us-central1 \
            --allow-unauthenticated \
            --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY \
            --set-env-vars API_KEY=$API_KEY \
            --set-env-vars BACKEND_MODE=plan_only \
            --max-instances 10 \
            --memory 512Mi \
            --cpu 1
        
        echo ""
        echo -e "${GREEN}✅ Deployment complete!${NC}"
        echo -e "${YELLOW}Getting service URL...${NC}"
        gcloud run services describe sheetcopilot-api --region us-central1 --format 'value(status.url)'
        ;;
        
    3)
        echo -e "${BLUE}🚂 Deploying to Railway...${NC}"
        
        # Check if railway is installed
        if ! command -v railway &> /dev/null; then
            echo -e "${YELLOW}Installing Railway CLI...${NC}"
            npm install -g @railway/cli
        fi
        
        # Login
        railway login
        
        # Initialize project
        if [ ! -f railway.json ]; then
            railway init
        fi
        
        # Set environment variables
        railway variables set GEMINI_API_KEY=$GEMINI_API_KEY
        railway variables set API_KEY=$API_KEY
        railway variables set BACKEND_MODE=plan_only
        railway variables set ALLOWED_ORIGINS=https://script.google.com
        
        # Deploy
        railway up
        
        echo ""
        echo -e "${GREEN}✅ Deployment complete!${NC}"
        railway domain
        ;;
        
    4)
        echo -e "${BLUE}🔨 Building Docker image...${NC}"
        
        docker build -t sheetcopilot-api:latest .
        
        echo ""
        echo -e "${GREEN}✅ Image built successfully!${NC}"
        echo -e "${YELLOW}Run locally with:${NC}"
        echo "  docker run -p 8000:8000 --env-file .env sheetcopilot-api:latest"
        ;;
        
    5)
        echo -e "${BLUE}🧪 Running tests...${NC}"
        
        # Check if pytest is available
        if ! command -v pytest &> /dev/null; then
            echo -e "${YELLOW}Installing test dependencies...${NC}"
            pip install -r tests/requirements.txt
        fi
        
        pytest tests/test_api_endpoints.py -v --tb=short
        
        echo ""
        echo -e "${GREEN}✅ Tests complete!${NC}"
        ;;
        
    *)
        echo -e "${RED}❌ Invalid choice${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║        Deployment Complete! 🎉        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Note your deployment URL"
echo "  2. Update apps_script/Code.gs with BACKEND_URL"
echo "  3. Deploy Apps Script to Google Sheets"
echo "  4. Test end-to-end"
echo ""
echo -e "${GREEN}For detailed instructions, see: DEPLOYMENT_GUIDE.md${NC}"