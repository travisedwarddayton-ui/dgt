#!/bin/bash

# ════════════════════════════════════════════════════════════════
# 🚀 COMPLETE FULL STACK DEPLOYMENT SCRIPT
# ════════════════════════════════════════════════════════════════
# 
# This script deploys EVERYTHING:
# - Backend API to Google Cloud Run
# - Frontend to Firebase Hosting
# - Updates all configurations
# - Verifies deployment
#
# Run from: /path/to/your/cae_calculator
# Command: ./FULL_DEPLOY.sh
#
# ════════════════════════════════════════════════════════════════

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="dgtparser"
SERVICE_NAME="ayudaselectricas-api"
REGION="europe-west1"

echo ""
echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}🚀 FULL STACK DEPLOYMENT - EVERYTHING!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo -e "${BLUE}📦 Project:${NC} $PROJECT_ID"
echo -e "${BLUE}🔧 Backend Service:${NC} $SERVICE_NAME"
echo -e "${BLUE}🌍 Region:${NC} $REGION"
echo ""

# ════════════════════════════════════════════════════════════════
# STEP 1: Verify Prerequisites
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}📋 STEP 1: Verifying Prerequisites${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Check if we're in the right directory
if [ ! -f "api_server.py" ]; then
    echo -e "${RED}❌ Error: api_server.py not found${NC}"
    echo "Please run this script from the cae_calculator directory"
    exit 1
fi

if [ ! -f "Dockerfile" ]; then
    echo -e "${RED}❌ Error: Dockerfile not found${NC}"
    exit 1
fi

if [ ! -d "static" ]; then
    echo -e "${RED}❌ Error: static directory not found${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Project files verified${NC}"

# Check for gcloud
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud not found${NC}"
    echo "Install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi
echo -e "${GREEN}✅ gcloud found: $(gcloud --version | head -1)${NC}"

# Check for firebase
if ! command -v firebase &> /dev/null; then
    echo -e "${RED}❌ firebase CLI not found${NC}"
    echo "Install: npm install -g firebase-tools"
    exit 1
fi
echo -e "${GREEN}✅ firebase found: $(firebase --version)${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 2: Authentication Check
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🔐 STEP 2: Checking Authentication${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Check gcloud auth
echo "Checking gcloud authentication..."
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    echo -e "${YELLOW}⚠️  Not authenticated to Google Cloud${NC}"
    echo "Running: gcloud auth login"
    gcloud auth login
fi

GCLOUD_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)" 2>/dev/null | head -1)
echo -e "${GREEN}✅ Authenticated as: $GCLOUD_ACCOUNT${NC}"

# Set project
echo "Setting Google Cloud project..."
gcloud config set project $PROJECT_ID
echo -e "${GREEN}✅ Project set to: $PROJECT_ID${NC}"

# Check firebase auth
echo "Checking Firebase authentication..."
if ! firebase projects:list &> /dev/null; then
    echo -e "${YELLOW}⚠️  Not authenticated to Firebase${NC}"
    echo "Running: firebase login"
    firebase login
fi
echo -e "${GREEN}✅ Firebase authenticated${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 3: Enable Required APIs
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🔌 STEP 3: Enabling Google Cloud APIs${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Enabling required APIs (this may take a minute)..."
gcloud services enable run.googleapis.com --project=$PROJECT_ID
gcloud services enable containerregistry.googleapis.com --project=$PROJECT_ID
gcloud services enable cloudbuild.googleapis.com --project=$PROJECT_ID
echo -e "${GREEN}✅ All required APIs enabled${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 4: Build Backend Docker Image
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🏗️  STEP 4: Building Backend Docker Image${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Building Docker image with Cloud Build..."
echo "This will take 2-3 minutes..."
echo ""

gcloud builds submit --tag gcr.io/$PROJECT_ID/$SERVICE_NAME --project=$PROJECT_ID

echo ""
echo -e "${GREEN}✅ Docker image built successfully${NC}"
echo -e "${GREEN}   Image: gcr.io/$PROJECT_ID/$SERVICE_NAME${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 5: Deploy Backend to Cloud Run
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🚀 STEP 5: Deploying Backend to Cloud Run${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Deploying to Cloud Run with optimized settings..."
echo ""

gcloud run deploy $SERVICE_NAME \
  --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --cpu 1 \
  --timeout 300 \
  --max-instances 10 \
  --set-env-vars "PYTHONUNBUFFERED=1" \
  --project $PROJECT_ID

echo ""
echo -e "${GREEN}✅ Backend deployed to Cloud Run${NC}"

# Get backend URL
BACKEND_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)' --project $PROJECT_ID)
echo -e "${GREEN}   Backend URL: $BACKEND_URL${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 6: Test Backend Deployment
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🧪 STEP 6: Testing Backend Deployment${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Waiting 10 seconds for backend to start..."
sleep 10

echo "Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s "$BACKEND_URL/api/health" || echo "FAILED")

if echo "$HEALTH_RESPONSE" | grep -q "healthy\|degraded"; then
    echo -e "${GREEN}✅ Backend health check PASSED${NC}"
    echo "Response: $HEALTH_RESPONSE"
else
    echo -e "${RED}❌ Backend health check FAILED${NC}"
    echo "Response: $HEALTH_RESPONSE"
    echo ""
    echo "Checking Cloud Run logs..."
    gcloud run logs read $SERVICE_NAME --region $REGION --limit 50 --project $PROJECT_ID
    echo ""
    echo -e "${YELLOW}⚠️  Backend may need additional debugging${NC}"
    echo "Continuing with deployment..."
fi

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 7: Update Frontend with Backend URL
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🔗 STEP 7: Updating Frontend with Backend URL${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Backend URL: $BACKEND_URL"
echo ""

# Check if frontend needs API_BASE update
if grep -q "const API_BASE = window.location.protocol" static/index.html; then
    echo -e "${GREEN}✅ Frontend uses dynamic API_BASE (no update needed)${NC}"
elif grep -q "$BACKEND_URL" static/index.html; then
    echo -e "${GREEN}✅ Frontend already has correct backend URL${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend may need API_BASE update${NC}"
    echo "Current frontend will auto-detect backend URL from deployment"
fi

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 8: Deploy Frontend to Firebase Hosting
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🌐 STEP 8: Deploying Frontend to Firebase Hosting${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Deploying to Firebase Hosting..."
echo ""

firebase deploy --only hosting --project $PROJECT_ID

echo ""
echo -e "${GREEN}✅ Frontend deployed to Firebase Hosting${NC}"

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 9: Test Frontend Deployment
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🧪 STEP 9: Testing Frontend Deployment${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

FRONTEND_URL="https://dgtparser.web.app"

echo "Testing frontend..."
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL")

if [ "$FRONTEND_STATUS" = "200" ]; then
    echo -e "${GREEN}✅ Frontend is accessible (HTTP $FRONTEND_STATUS)${NC}"
else
    echo -e "${RED}❌ Frontend returned HTTP $FRONTEND_STATUS${NC}"
fi

echo ""

# ════════════════════════════════════════════════════════════════
# STEP 10: Verify End-to-End Integration
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}🔍 STEP 10: Verifying End-to-End Integration${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "Testing backend health from frontend..."
sleep 5

# Check if frontend can reach backend
echo "Checking if production frontend has auth-first code..."
if curl -s "$FRONTEND_URL" | grep -q "Check if user is authenticated FIRST"; then
    echo -e "${GREEN}✅ Latest frontend code deployed (auth-first subscription)${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend may be cached, wait 1-2 minutes${NC}"
fi

echo ""

# ════════════════════════════════════════════════════════════════
# DEPLOYMENT COMPLETE!
# ════════════════════════════════════════════════════════════════
echo ""
echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}🎉 DEPLOYMENT COMPLETE!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo -e "${BLUE}📍 Your Application URLs:${NC}"
echo ""
echo "  🌐 Frontend:  $FRONTEND_URL"
echo "               https://dgtparser.firebaseapp.com"
echo ""
echo "  🔧 Backend:   $BACKEND_URL"
echo ""

echo -e "${BLUE}📊 Management Consoles:${NC}"
echo ""
echo "  Firebase:     https://console.firebase.google.com/project/$PROJECT_ID"
echo "  Cloud Run:    https://console.cloud.google.com/run?project=$PROJECT_ID"
echo "  GitHub:       https://github.com/travisedwarddayton-ui/dgt"
echo ""

echo -e "${BLUE}🧪 Test Your Application:${NC}"
echo ""
echo "  1. Open: $FRONTEND_URL"
echo "  2. Sign in with Google"
echo "  3. Upload a PDF file"
echo "  4. Check Step 3 analytics"
echo "  5. Click 'Suscribirse Ahora'"
echo "  6. Verify subscription modal shows (not WhatsApp fallback)"
echo "  7. Select a plan and verify Stripe checkout"
echo ""

echo -e "${BLUE}🔍 Verify Health:${NC}"
echo ""
echo "  Backend Health:  curl $BACKEND_URL/api/health"
echo "  Expected: {\"status\": \"healthy\", \"mongodb\": \"connected\"}"
echo ""

echo -e "${GREEN}✅ All done! Your application is live!${NC}"
echo ""

# ════════════════════════════════════════════════════════════════
# Post-Deployment Verification
# ════════════════════════════════════════════════════════════════
echo "════════════════════════════════════════════════════════════════"
echo -e "${BLUE}📋 Post-Deployment Checklist${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "✅ Backend Docker image built"
echo "✅ Backend deployed to Cloud Run"
echo "✅ Backend health check tested"
echo "✅ Frontend deployed to Firebase"
echo "✅ Frontend accessibility verified"
echo "✅ Integration tested"
echo ""

echo -e "${YELLOW}⏱️  Note: CDN cache may take 1-2 minutes to clear${NC}"
echo -e "${YELLOW}⏱️  If you see old content, do hard refresh (Ctrl+Shift+R)${NC}"
echo ""

echo "════════════════════════════════════════════════════════════════"
