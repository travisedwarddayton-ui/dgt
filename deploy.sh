#!/bin/bash

# 🚀 ayudaselectricas.AI Deployment Script
# This script deploys the complete application to Google Cloud

set -e  # Exit on error

echo "════════════════════════════════════════════════════════════════"
echo "🚀 ayudaselectricas.AI - Complete Deployment"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Configuration
PROJECT_ID="dgtparser"
SERVICE_NAME="ayudaselectricas-api"
REGION="europe-west1"
APP_DIR="$(pwd)"  # Use current directory instead of hardcoded path

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Step 1: Check prerequisites
echo "${BLUE}📋 Step 1: Checking prerequisites...${NC}"
echo ""

if ! command -v gcloud &> /dev/null; then
    echo "${RED}❌ Google Cloud SDK not found!${NC}"
    echo "Please install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo "${GREEN}✅ Google Cloud SDK installed${NC}"
gcloud --version | head -1

# Step 2: Authenticate (if needed)
echo ""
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

cd ${APP_DIR}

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

HEALTH_RESPONSE=$(curl -s "${BACKEND_URL}/api/health")
echo "Health check response: ${HEALTH_RESPONSE}"

if echo "${HEALTH_RESPONSE}" | grep -q "healthy"; then
    echo "${GREEN}✅ Backend is healthy!${NC}"
else
    echo "${RED}⚠️  Backend health check failed${NC}"
fi

# Step 8: Update frontend with backend URL
echo ""
echo "${BLUE}📋 Step 8: Updating frontend configuration...${NC}"
echo ""

# Backup original files
cp ${APP_DIR}/static/index.html ${APP_DIR}/static/index.html.backup
cp ${APP_DIR}/static/analytics_v2.html ${APP_DIR}/static/analytics_v2.html.backup
cp ${APP_DIR}/static/mobile.html ${APP_DIR}/static/mobile.html.backup

# Update API_BASE in index.html
sed -i "s|const API_BASE = window.location.origin + '/api';|const API_BASE = '${BACKEND_URL}/api';|g" \
    ${APP_DIR}/static/index.html

# Update API_BASE in analytics_v2.html (if it exists)
if grep -q "API_BASE" ${APP_DIR}/static/analytics_v2.html; then
    sed -i "s|const API_BASE = window.location.origin + '/api';|const API_BASE = '${BACKEND_URL}/api';|g" \
        ${APP_DIR}/static/analytics_v2.html
fi

# Update API_BASE in mobile.html (if it exists)
if grep -q "API_BASE" ${APP_DIR}/static/mobile.html; then
    sed -i "s|const API_BASE = window.location.origin + '/api';|const API_BASE = '${BACKEND_URL}/api';|g" \
        ${APP_DIR}/static/mobile.html
fi

echo "${GREEN}✅ Frontend files updated with backend URL${NC}"

# Step 9: Deploy frontend to Firebase
echo ""
echo "${BLUE}📋 Step 9: Deploying frontend to Firebase...${NC}"
echo ""

if ! command -v firebase &> /dev/null; then
    echo "${RED}❌ Firebase CLI not found!${NC}"
    echo "Installing Firebase CLI..."
    npm install -g firebase-tools
fi

cd ${APP_DIR}

# Check if already logged in to Firebase
if ! firebase projects:list &> /dev/null; then
    echo "${YELLOW}⚠️  Not logged in to Firebase. Please login...${NC}"
    firebase login
fi

echo "Deploying to Firebase Hosting..."
firebase deploy --only hosting --non-interactive --project ${PROJECT_ID}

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
echo "  3. Check Step 2 summary"
echo "  4. View Step 3 analytics"
echo "  5. Test WhatsApp report"
echo ""
echo "${GREEN}✅ All done! Your application is live!${NC}"
echo ""
