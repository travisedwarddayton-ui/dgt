# 🔧 FIX SUBSCRIPTIONS IN PRODUCTION

## 🚨 **PROBLEM**

Subscription buttons show WhatsApp fallback message instead of redirecting to Stripe checkout.

**Root Cause:** Backend API is not deployed to production.

---

## ✅ **SOLUTION: Deploy Backend API**

### **Quick Fix (Run on Your Local Machine):**

```bash
cd /path/to/cae_calculator
git pull origin main
./deploy.sh
```

**That's it!** The script handles everything automatically.

---

## 📋 **WHAT THE DEPLOYMENT SCRIPT DOES**

### **Automatic Steps:**

1. ✅ **Verifies Prerequisites**
   - Checks for gcloud CLI
   - Checks for Firebase CLI
   - Installs missing tools

2. ✅ **Authenticates**
   - Google Cloud authentication
   - Firebase authentication
   - Sets correct project (dgtparser)

3. ✅ **Enables APIs**
   - Cloud Run API
   - Container Registry API
   - Cloud Build API

4. ✅ **Deploys Backend**
   - Builds Docker container
   - Deploys to Cloud Run
   - Region: europe-west1
   - Service: ayudaselectricas-api

5. ✅ **Gets Backend URL**
   - Retrieves Cloud Run service URL
   - Example: https://ayudaselectricas-api-xxxxx.a.run.app

6. ✅ **Updates Frontend**
   - Replaces API_BASE with backend URL
   - Updates static/index.html

7. ✅ **Deploys Frontend**
   - Deploys to Firebase Hosting
   - URL: https://dgtparser.web.app

---

## 🎯 **EXPECTED RESULT**

### **After Deployment:**

**Frontend:**
- URL: https://dgtparser.web.app
- API_BASE: https://ayudaselectricas-api-xxxxx.a.run.app/api

**Backend:**
- URL: https://ayudaselectricas-api-xxxxx.a.run.app
- Endpoints: /api/subscription/create-checkout-session

**Subscriptions:**
- Click "Suscribirse Ahora" → Opens modal ✅
- Select plan → Creates Stripe checkout ✅
- Redirects to Stripe payment page ✅
- **NO MORE WhatsApp fallback message** ✅

---

## 🔧 **MANUAL DEPLOYMENT (If Script Fails)**

### **Step 1: Deploy Backend to Cloud Run**

```bash
cd /home/user/cae_calculator

# Build and push Docker image
gcloud builds submit --tag gcr.io/dgtparser/ayudaselectricas-api

# Deploy to Cloud Run
gcloud run deploy ayudaselectricas-api \
  --image gcr.io/dgtparser/ayudaselectricas-api \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --timeout 300s \
  --min-instances 0 \
  --max-instances 10
```

### **Step 2: Get Backend URL**

```bash
BACKEND_URL=$(gcloud run services describe ayudaselectricas-api \
  --region europe-west1 \
  --format='value(status.url)')

echo "Backend URL: $BACKEND_URL"
# Output: https://ayudaselectricas-api-xxxxx.a.run.app
```

### **Step 3: Update Frontend with Backend URL**

```bash
# Edit static/index.html
# Find line ~331:
# OLD: const API_BASE = window.location.origin.replace(':5060', ':5000').replace('5060-', '5000-') + '/api';
# NEW: const API_BASE = 'https://ayudaselectricas-api-xxxxx.a.run.app/api';
```

### **Step 4: Deploy Frontend to Firebase**

```bash
firebase login
firebase deploy --only hosting --project dgtparser
```

---

## 🧪 **TESTING AFTER DEPLOYMENT**

### **1. Test Backend API**

```bash
curl https://ayudaselectricas-api-xxxxx.a.run.app/api/health
```

**Expected Response:**
```json
{
  "database": "cae_spain",
  "status": "healthy",
  "timestamp": "2026-02-06T21:00:00.000000"
}
```

### **2. Test Frontend**

Visit: https://dgtparser.web.app

**Check Browser Console:**
```javascript
// Should show backend URL
console.log(API_BASE);
// Output: "https://ayudaselectricas-api-xxxxx.a.run.app/api"
```

### **3. Test Subscription Flow**

1. **Click** "Suscribirse Ahora" button
2. **Select** any plan (Starter/Professional/Premium)
3. **Verify** redirects to Stripe checkout
4. **Check** no WhatsApp fallback message

---

## 🔍 **TROUBLESHOOTING**

### **Issue 1: "Backend not available" message still shows**

**Cause:** Frontend not updated with backend URL

**Fix:**
```bash
# Check current API_BASE in production
# Open browser console on https://dgtparser.web.app
console.log(API_BASE);

# If it shows "https://dgtparser.web.app/api" (wrong)
# Redeploy with correct backend URL
```

### **Issue 2: Backend deployment fails**

**Cause:** Authentication or permissions issue

**Fix:**
```bash
# Re-authenticate
gcloud auth login
gcloud config set project dgtparser

# Check permissions
gcloud projects get-iam-policy dgtparser

# You need: roles/run.admin or roles/owner
```

### **Issue 3: CORS errors in production**

**Cause:** CORS not configured for production domain

**Fix:**
Already configured in api_server.py:
```python
CORS(app, supports_credentials=True)  # Allows all origins
```

### **Issue 4: Stripe keys not working**

**Cause:** Using test keys in production

**Fix:**
Set environment variables before deploying:
```bash
export STRIPE_SECRET_KEY="sk_live_YOUR_LIVE_KEY"
export STRIPE_PUBLISHABLE_KEY="pk_live_YOUR_LIVE_KEY"

# Then redeploy
./deploy.sh
```

---

## 💰 **COST ESTIMATE**

### **Google Cloud Run Pricing:**

**Free Tier (per month):**
- 2 million requests
- 360,000 GB-seconds
- 180,000 vCPU-seconds

**Paid (after free tier):**
- $0.40 per million requests
- $0.00002400 per GB-second
- $0.00001000 per vCPU-second

**Estimated Cost:**
- Low traffic (< 10,000 requests/month): **FREE**
- Medium traffic (100,000 requests/month): **~$5-10/month**
- High traffic (1,000,000 requests/month): **~$30-50/month**

---

## 🎯 **QUICK CHECKLIST**

Before deploying, ensure you have:

- [ ] Google Cloud account with billing enabled
- [ ] gcloud CLI installed
- [ ] Firebase CLI installed
- [ ] Authenticated to Google Cloud
- [ ] Authenticated to Firebase
- [ ] Project: dgtparser (access)
- [ ] Stripe API keys (test or live)

---

## 🚀 **DEPLOYMENT COMMAND**

**One command to deploy everything:**

```bash
cd /home/user/cae_calculator
./deploy.sh
```

**Time:** 5-10 minutes  
**Result:** Fully functional subscriptions in production  

---

## 📊 **CURRENT vs. AFTER DEPLOYMENT**

### **Current (Production):**
```
Frontend: https://dgtparser.web.app ✅
Backend: (none) ❌
API_BASE: https://dgtparser.web.app/api ❌
Subscriptions: WhatsApp fallback ⚠️
```

### **After Deployment:**
```
Frontend: https://dgtparser.web.app ✅
Backend: https://ayudaselectricas-api-xxxxx.a.run.app ✅
API_BASE: https://ayudaselectricas-api-xxxxx.a.run.app/api ✅
Subscriptions: Stripe checkout ✅
```

---

## 🎉 **SUMMARY**

**Problem:** Backend not deployed → Subscriptions show WhatsApp fallback  
**Solution:** Run `./deploy.sh` → Deploys backend + frontend  
**Result:** Subscriptions work with Stripe checkout  

**Ready to deploy?** Just run:
```bash
./deploy.sh
```

That's it! 🚀
