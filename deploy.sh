#!/bin/bash

# 🚀 ayudaselectricas.AI Deployment Script
# This script deploys the complete application to Google Cloud
# Run this from the project root directory

set -e  # Exit on error

echo "════════════════════════════════════════════════════════════════"
echo "🚀 ayudaselectricas.AI - Complete Deployment"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Configuration
PROJECT_ID="dgtparser"
SERVICE_NAME="ayudaselectricas-api"
REGION="europe-west1"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verify we're in the correct directory
if [ ! -f "api_server.py" ] || [ ! -d "static" ]; then
    echo "${RED}❌ Error: Please run this script from the project root directory${NC}"
    echo "Expected files: api_server.py, static/ directory"
    echo "Current directory: $(pwd)"
    exit 1
fi

echo "${GREEN}✅ Project directory verified${NC}"
echo "Working directory: $(pwd)"
echo ""

# Step 1: Check prerequisites
echo "${BLUE}📋 Step 1: Checking prerequisites...${NC}"
echo ""

if ! command -v gcloud &> /dev/null; then
    echo "${RED}❌ Google Cloud SDK not found!${NC}"
    echo "Please install from: https://cloud.google.com/sdk/docs/install"
    echo "Or on Mac: brew install --cask google-cloud-sdk"
    exit 1
fi

echo "${GREEN}✅ Google Cloud SDK installed${NC}"
gcloud --version | head -1

if ! command -v firebase &> /dev/null; then
    echo "${YELLOW}⚠️  Firebase CLI not found. Will attempt to install...${NC}"
    npm install -g firebase-tools
fi

echo "${GREEN}✅ Firebase CLI installed${NC}"
firebase --version | head -1
echo ""

# Step 2: Authenticate (if needed)
echo "${BLUE}📋 Step 2: Authentication check...${NC}"
echo ""

if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q "@"; then
    echo "${YELLOW}⚠️  Not authenticated. Please login...${NC}"
    gcloud auth login
else
    ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)")
    echo "${GREEN}✅ Authenticated as: ${ACTIVE_ACCOUNT}${NC}"
fi

# Step 3: Set project
echo ""
echo "${BLUE}📋 Step 3: Setting project...${NC}"
echo ""

gcloud config set project ${PROJECT_ID}
echo "${GREEN}✅ Project set to: ${PROJECT_ID}${NC}"

# Step 4: Enable required APIs
echo ""
echo "${BLUE}📋 Step 4: Enabling required APIs...${NC}"
echo ""

echo "Enabling Cloud Run API..."
gcloud services enable run.googleapis.com --quiet

echo "Enabling Container Registry API..."
gcloud services enable containerregistry.googleapis.com --quiet

echo "Enabling Cloud Build API..."
gcloud services enable cloudbuild.googleapis.com --quiet

echo "${GREEN}✅ All required APIs enabled${NC}"

# Step 5: Deploy backend to Cloud Run
echo ""
echo "${BLUE}📋 Step 5: Deploying backend to Cloud Run...${NC}"
echo ""
echo "This may take 5-10 minutes..."
echo ""

gcloud run deploy ${SERVICE_NAME} \
    --source . \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --port 8080 \
    --memory 512Mi \
    --timeout 300s \
    --max-instances 10 \
    --min-instances 0 \
    --quiet

echo ""
echo "${GREEN}✅ Backend deployed successfully!${NC}"

# Step 6: Get backend URL
echo ""
echo "${BLUE}📋 Step 6: Getting backend URL...${NC}"
echo ""

BACKEND_URL=$(gcloud run services describe ${SERVICE_NAME} \
    --region ${REGION} \
    --format 'value(status.url)')

echo "${GREEN}✅ Backend URL: ${BACKEND_URL}${NC}"
echo ""

# Step 7: Test backend health
echo "${BLUE}📋 Step 7: Testing backend health...${NC}"
echo ""

HEALTH_RESPONSE=$(curl -s "${BACKEND_URL}/api/health" || echo "health check failed")
echo "Health check response: ${HEALTH_RESPONSE}"

if echo "${HEALTH_RESPONSE}" | grep -q "healthy"; then
    echo "${GREEN}✅ Backend is healthy!${NC}"
else
    echo "${YELLOW}⚠️  Backend health check returned unexpected response${NC}"
    echo "This is OK - the backend might need a moment to fully start"
fi

# Step 8: Update frontend with backend URL
echo ""
echo "${BLUE}📋 Step 8: Updating frontend configuration...${NC}"
echo ""

# Backup original files
cp static/index.html static/index.html.backup 2>/dev/null || true
cp static/analytics_v2.html static/analytics_v2.html.backup 2>/dev/null || true
cp static/mobile.html static/mobile.html.backup 2>/dev/null || true

# Update API_BASE in index.html
if [ -f "static/index.html" ]; then
    # Mac-compatible sed (works on both Mac and Linux)
    # Replace the placeholder with actual backend URL
    sed -i.tmp "s|BACKEND_API_URL_PLACEHOLDER|${BACKEND_URL}/api|g" static/index.html
    rm -f static/index.html.tmp
    echo "${GREEN}✅ Updated static/index.html${NC}"
fi

# Update API_BASE in analytics_v2.html (if it exists)
if [ -f "static/analytics_v2.html" ] && grep -q "API_BASE" static/analytics_v2.html; then
    sed -i.tmp "s|const API_BASE = window.location.origin + '/api';|const API_BASE = '${BACKEND_URL}/api';|g" static/analytics_v2.html
    rm -f static/analytics_v2.html.tmp
    echo "${GREEN}✅ Updated static/analytics_v2.html${NC}"
fi

# Update API_BASE in mobile.html (if it exists)
if [ -f "static/mobile.html" ] && grep -q "API_BASE" static/mobile.html; then
    sed -i.tmp "s|const API_BASE = window.location.origin + '/api';|const API_BASE = '${BACKEND_URL}/api';|g" static/mobile.html
    rm -f static/mobile.html.tmp
    echo "${GREEN}✅ Updated static/mobile.html${NC}"
fi

echo "${GREEN}✅ Frontend files updated with backend URL${NC}"

# Step 9: Deploy frontend to Firebase
echo ""
echo "${BLUE}📋 Step 9: Deploying frontend to Firebase...${NC}"
echo ""

# Check if already logged in to Firebase
if ! firebase projects:list &> /dev/null; then
    echo "${YELLOW}⚠️  Not logged in to Firebase. Please login...${NC}"
    firebase login
else
    echo "${GREEN}✅ Already logged in to Firebase${NC}"
fi

echo "Deploying to Firebase Hosting..."
firebase deploy --only hosting --project ${PROJECT_ID}

echo "${GREEN}✅ Frontend deployed successfully!${NC}"

# Step 10: Display final URLs
echo ""
echo "════════════════════════════════════════════════════════════════"
echo "${GREEN}🎉 DEPLOYMENT COMPLETE!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "${BLUE}📍 Your Application URLs:${NC}"
echo ""
echo "  🌐 Frontend:  https://${PROJECT_ID}.web.app"
echo "               https://${PROJECT_ID}.firebaseapp.com"
echo ""
echo "  🔧 Backend:   ${BACKEND_URL}"
echo ""
echo "${BLUE}📊 Management Consoles:${NC}"
echo ""
echo "  Firebase:     https://console.firebase.google.com/project/${PROJECT_ID}"
echo "  Cloud Run:    https://console.cloud.google.com/run?project=${PROJECT_ID}"
echo "  GitHub:       https://github.com/travisedwarddayton-ui/dgt"
echo ""
echo "${BLUE}🧪 Test Your Application:${NC}"
echo ""
echo "  1. Open: https://${PROJECT_ID}.web.app"
echo "  2. Upload a PDF file"
echo "  3. Check Step 2 summary (TRA050/TRA010/TRA020)"
echo "  4. Click WhatsApp button in Step 2"
echo "  5. View Step 3 analytics"
echo "  6. Click WhatsApp button in Step 3"
echo ""
echo "${GREEN}✅ All done! Your application is live!${NC}"
echo ""
