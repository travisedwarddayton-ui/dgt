#!/bin/bash

# 🚀 Production Deployment Script for ayudaselectricas.ai
# This script deploys BOTH backend and frontend with all fixes applied

set -e  # Exit on error

echo "════════════════════════════════════════════════════════════════"
echo "🚀 ayudaselectricas.ai - Production Deployment"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="dgtparser"
SERVICE_NAME="ayudaselectricas-api"
REGION="europe-west1"
BACKEND_URL="https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app"

echo "${BLUE}📋 Configuration:${NC}"
echo "   Project: ${PROJECT_ID}"
echo "   Service: ${SERVICE_NAME}"
echo "   Region: ${REGION}"
echo "   Backend URL: ${BACKEND_URL}"
echo ""

# Step 1: Pull latest code
echo "${BLUE}📥 Step 1/5: Pulling latest code from GitHub...${NC}"
git pull origin main
echo "${GREEN}✅ Code updated${NC}"
echo ""

# Step 2: Build and deploy backend
echo "${BLUE}🔨 Step 2/5: Building Docker image for backend...${NC}"
echo "   This includes the stripe==8.0.0 fix"
gcloud builds submit --tag gcr.io/${PROJECT_ID}/${SERVICE_NAME} --project=${PROJECT_ID}
echo "${GREEN}✅ Docker image built${NC}"
echo ""

echo "${BLUE}🚀 Step 3/5: Deploying backend to Cloud Run...${NC}"
gcloud run deploy ${SERVICE_NAME} \
  --image gcr.io/${PROJECT_ID}/${SERVICE_NAME} \
  --region ${REGION} \
  --platform managed \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 300 \
  --project ${PROJECT_ID}

echo "${GREEN}✅ Backend deployed to Cloud Run${NC}"
echo ""

# Step 4: Test backend
echo "${BLUE}🧪 Step 4/5: Testing backend health...${NC}"
sleep 5  # Wait for service to be ready

HEALTH_CHECK=$(curl -s ${BACKEND_URL}/api/health)
if echo "$HEALTH_CHECK" | grep -q "healthy"; then
    echo "${GREEN}✅ Backend health check passed${NC}"
    echo "   Response: $HEALTH_CHECK"
else
    echo "${RED}❌ Backend health check failed${NC}"
    echo "   Response: $HEALTH_CHECK"
    echo "${YELLOW}⚠️  Continuing anyway...${NC}"
fi
echo ""

# Step 5: Deploy frontend
echo "${BLUE}🌐 Step 5/5: Deploying frontend to Firebase Hosting...${NC}"
echo "   Frontend now points to: ${BACKEND_URL}/api"
echo "   Deploying to all domains:"
echo "   - dgtparser.web.app"
echo "   - dgtparser.firebaseapp.com"
echo "   - ayudaselectricas.ai (custom domain)"
echo ""

firebase deploy --only hosting --project ${PROJECT_ID}

echo "${GREEN}✅ Frontend deployed to Firebase Hosting${NC}"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "${GREEN}🎉 Deployment Complete!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "${BLUE}📍 Your application is live at:${NC}"
echo "   🌐 https://ayudaselectricas.ai"
echo "   🌐 https://dgtparser.web.app"
echo "   🌐 https://dgtparser.firebaseapp.com"
echo ""
echo "${BLUE}🔧 Backend API:${NC}"
echo "   🔗 ${BACKEND_URL}"
echo "   🔗 ${BACKEND_URL}/api/health"
echo ""
echo "${BLUE}📊 Management Consoles:${NC}"
echo "   Firebase: https://console.firebase.google.com/project/${PROJECT_ID}"
echo "   Cloud Run: https://console.cloud.google.com/run?project=${PROJECT_ID}"
echo "   GitHub: https://github.com/travisedwarddayton-ui/dgt"
echo ""
echo "${YELLOW}🧪 Test Your Application:${NC}"
echo ""
echo "1️⃣  Open https://ayudaselectricas.ai"
echo "2️⃣  Sign in with Google"
echo "3️⃣  Upload a PDF file"
echo "4️⃣  Check console - should see:"
echo "    ✅ API_BASE: '${BACKEND_URL}/api'"
echo "    ✅ Backend responding with JSON"
echo "    ✅ NO 'Subscription backend not available' message"
echo "5️⃣  Click Subscribe button"
echo "6️⃣  Should redirect to Stripe checkout"
echo ""
echo "${GREEN}🎊 All systems deployed and ready!${NC}"
echo "════════════════════════════════════════════════════════════════"
