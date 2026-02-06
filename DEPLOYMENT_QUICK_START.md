# 🚀 FULL STACK DEPLOYMENT - QUICK START

## ⚡ **ONE COMMAND DEPLOYMENT**

```bash
cd /path/to/your/cae_calculator
git pull origin main
./FULL_DEPLOY.sh
```

That's it! The script handles **EVERYTHING**.

---

## 📋 **What Gets Deployed**

### **Backend** → Google Cloud Run
- ✅ MongoDB resilient connection (5s timeout)
- ✅ Graceful degradation
- ✅ 512Mi memory, 1 CPU
- ✅ 300s timeout
- ✅ Gunicorn 120s timeout
- ✅ All API endpoints

### **Frontend** → Firebase Hosting
- ✅ Authentication-first subscription
- ✅ All file type evidence upload
- ✅ Mobile camera capture
- ✅ Subscription error handling
- ✅ Latest UI/UX improvements

---

## 🎯 **What the Script Does**

1. ✅ **Verifies Prerequisites**
   - Checks for gcloud CLI
   - Checks for firebase CLI
   - Validates project files

2. ✅ **Authenticates**
   - Google Cloud (browser popup if needed)
   - Firebase (browser popup if needed)
   - Sets correct project

3. ✅ **Enables APIs**
   - Cloud Run
   - Container Registry
   - Cloud Build

4. ✅ **Builds Backend**
   - Docker image with latest code
   - Includes all MongoDB fixes
   - Optimized for Cloud Run

5. ✅ **Deploys Backend**
   - To Cloud Run europe-west1
   - 512Mi memory, 1 CPU
   - 300s timeout
   - Auto-scaling (max 10 instances)

6. ✅ **Tests Backend**
   - Health check endpoint
   - Waits for startup
   - Shows logs if issues

7. ✅ **Deploys Frontend**
   - To Firebase Hosting
   - Latest code with all features
   - Global CDN distribution

8. ✅ **Verifies Everything**
   - End-to-end integration
   - Frontend accessibility
   - Backend connectivity

---

## ⏱️ **Deployment Time**

- **Backend Build**: 2-3 minutes
- **Backend Deploy**: 1-2 minutes
- **Frontend Deploy**: 30 seconds
- **Verification**: 30 seconds
- **Total**: ~5-7 minutes

---

## 🔧 **Prerequisites**

### **Required Tools**
1. **Google Cloud SDK**
   ```bash
   # macOS
   brew install google-cloud-sdk
   
   # Or download from:
   https://cloud.google.com/sdk/docs/install
   ```

2. **Firebase CLI**
   ```bash
   npm install -g firebase-tools
   ```

### **Required Access**
- Google Cloud account with billing enabled
- Owner/Editor role on `dgtparser` project
- Firebase project access

---

## 🚀 **Step-by-Step Execution**

### **Step 1: Navigate to Project**
```bash
cd /path/to/your/cae_calculator
```

### **Step 2: Get Latest Code**
```bash
git pull origin main
```

### **Step 3: Run Deployment Script**
```bash
./FULL_DEPLOY.sh
```

### **Step 4: Follow Prompts**
- If asked to login to Google Cloud: **Click the link, authorize**
- If asked to login to Firebase: **Click the link, authorize**
- If asked to enable APIs: **Press Y**

### **Step 5: Wait for Completion**
Watch the progress output. Should complete in 5-7 minutes.

### **Step 6: Verify**
```bash
# Test backend
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health

# Test frontend
open https://dgtparser.web.app
```

---

## ✅ **Expected Output**

```
════════════════════════════════════════════════════════════════
🚀 FULL STACK DEPLOYMENT - EVERYTHING!
════════════════════════════════════════════════════════════════

📋 STEP 1: Verifying Prerequisites
✅ Project files verified
✅ gcloud found: Google Cloud SDK 555.0.0
✅ firebase found: 14.20.0

🔐 STEP 2: Checking Authentication
✅ Authenticated as: your-email@gmail.com
✅ Project set to: dgtparser
✅ Firebase authenticated

🔌 STEP 3: Enabling Google Cloud APIs
✅ All required APIs enabled

🏗️  STEP 4: Building Backend Docker Image
Building Docker image with Cloud Build...
✅ Docker image built successfully

🚀 STEP 5: Deploying Backend to Cloud Run
Deploying to Cloud Run with optimized settings...
✅ Backend deployed to Cloud Run
   Backend URL: https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app

🧪 STEP 6: Testing Backend Deployment
✅ Backend health check PASSED
Response: {"status": "healthy", "mongodb": "connected"}

🔗 STEP 7: Updating Frontend with Backend URL
✅ Frontend uses dynamic API_BASE (no update needed)

🌐 STEP 8: Deploying Frontend to Firebase Hosting
✅ Frontend deployed to Firebase Hosting

🧪 STEP 9: Testing Frontend Deployment
✅ Frontend is accessible (HTTP 200)
✅ Latest frontend code deployed (auth-first subscription)

🔍 STEP 10: Verifying End-to-End Integration
✅ All systems verified

════════════════════════════════════════════════════════════════
🎉 DEPLOYMENT COMPLETE!
════════════════════════════════════════════════════════════════

📍 Your Application URLs:

  🌐 Frontend:  https://dgtparser.web.app
  🔧 Backend:   https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app

✅ All done! Your application is live!
```

---

## 🧪 **Post-Deployment Testing**

### **Test 1: Backend Health** (30 seconds)
```bash
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

**Expected**:
```json
{
  "status": "healthy",
  "mongodb": "connected",
  "database": "cae_spain"
}
```

### **Test 2: Frontend Accessibility** (30 seconds)
```bash
open https://dgtparser.web.app
# Or visit in browser
```

**Expected**: Site loads, no console errors

### **Test 3: Authentication-First Subscription** (2 minutes)
1. Open https://dgtparser.web.app
2. Upload a PDF file (or skip if signed in)
3. Click any locked chart or "Suscribirse Ahora"
4. **If not logged in**: Should prompt to login first ✅
5. Sign in with Google
6. **After login**: Subscription modal should auto-show ✅
7. Select a plan
8. **Expected**: Redirect to Stripe checkout (not WhatsApp) ✅

### **Test 4: Backend API Endpoints** (1 minute)
```bash
# Test subscription status
curl "https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/subscription/status?user_id=test123"

# Expected: JSON response (not "Service Unavailable")
```

---

## 🔍 **Troubleshooting**

### **Issue: "gcloud: command not found"**
**Solution**: Install Google Cloud SDK
```bash
# macOS
brew install google-cloud-sdk

# Or download:
https://cloud.google.com/sdk/docs/install
```

### **Issue: "firebase: command not found"**
**Solution**: Install Firebase CLI
```bash
npm install -g firebase-tools
```

### **Issue: "Permission denied"**
**Solution**: Make script executable
```bash
chmod +x FULL_DEPLOY.sh
```

### **Issue: "Authentication failed"**
**Solution**: Run authentication manually
```bash
gcloud auth login
firebase login
```

### **Issue: Backend returns 503 after deployment**
**Solution**: Check Cloud Run logs
```bash
gcloud run logs read ayudaselectricas-api --region europe-west1 --limit 100
```

**Common causes**:
- MongoDB connection timeout (should be fixed in latest code)
- Memory limit too low (script sets 512Mi)
- Startup timeout (script sets 300s)

### **Issue: Frontend shows old content**
**Solution**: Hard refresh browser
- Chrome/Firefox: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)
- Wait 1-2 minutes for CDN cache to clear

---

## 📊 **Deployment Checklist**

Before running deployment:
- [ ] On your local machine (not sandbox)
- [ ] In `/path/to/your/cae_calculator` directory
- [ ] Latest code pulled (`git pull origin main`)
- [ ] `gcloud` CLI installed
- [ ] `firebase` CLI installed
- [ ] Authenticated to Google Cloud
- [ ] Authenticated to Firebase

After deployment:
- [ ] Backend health check returns 200 OK
- [ ] Frontend loads without errors
- [ ] Console shows no "backend unavailable" warnings
- [ ] Subscription flow works (not WhatsApp fallback)
- [ ] Authentication-first flow works

---

## 💡 **Quick Tips**

1. **First Time Deployment**: May ask for authentication 2-3 times (normal)
2. **CDN Cache**: Frontend changes may take 1-2 minutes to appear globally
3. **Backend Cold Start**: First request after deployment may take 5-10 seconds
4. **Logs**: Use Cloud Console to view real-time logs if issues
5. **Rollback**: Can redeploy previous version if needed

---

## 🎊 **Summary**

**Command**:
```bash
cd /path/to/your/cae_calculator
git pull origin main
./FULL_DEPLOY.sh
```

**Time**: 5-7 minutes  
**Result**: Complete full-stack deployment  
**Includes**: Backend + Frontend + All features  

**Ready to deploy!** 🚀
