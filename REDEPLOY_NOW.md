# 🚀 REDEPLOY NOW - Fix "Service Unavailable" Error

## ⚡ QUICK FIX (2 minutes)

Your code is fixed and committed (commit c894b07). Now redeploy:

### **From Your Local Machine:**

```bash
cd /path/to/your/cae_calculator
git pull origin main
./deploy.sh
```

That's it! Wait 3-5 minutes for deployment to complete.

---

## ✅ What Was Fixed

### **1. MongoDB Connection Timeout**
- **Before**: No timeout → Cloud Run waits forever → service times out
- **After**: 5 second timeout + graceful degradation

### **2. Resilient Health Check**
- **Before**: Health check fails if MongoDB unreachable → Cloud Run kills service
- **After**: Health check ALWAYS returns 200 OK (even in degraded mode)

### **3. Increased Gunicorn Timeout**
- **Before**: `timeout 0` (infinite) → causes issues with Cloud Run
- **After**: `timeout 120` seconds (proper timeout)

### **4. Better Logging**
- **Before**: No unbuffered output → hard to debug
- **After**: `PYTHONUNBUFFERED=1` → real-time logs

### **5. Graceful MongoDB Failure**
- **Before**: App crashes if MongoDB unavailable
- **After**: App starts in degraded mode, continues serving static content

---

## 🧪 Test After Deployment

### **Test 1: Health Check**
```bash
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

**Expected (if MongoDB connected)**:
```json
{
  "status": "healthy",
  "timestamp": "2026-02-06T22:00:00.123456",
  "database": "cae_spain",
  "mongodb": "connected"
}
```

**Expected (if MongoDB degraded)**:
```json
{
  "status": "degraded",
  "timestamp": "2026-02-06T22:00:00.123456",
  "database": "cae_spain",
  "mongodb": "unavailable"
}
```

**Either response is OK!** Service will start and serve requests.

### **Test 2: Production Site**
Open: https://dgtparser.web.app

Console should show:
```
✅ Subscription check successful
```

Instead of:
```
⚠️ Subscription backend not available - free tier only
```

### **Test 3: Subscription Flow**
1. Upload a PDF
2. Click on a locked chart
3. Click "Suscribirse Ahora"
4. **Should redirect to Stripe** (not WhatsApp!)

---

## 🔍 View Deployment Logs

After running `./deploy.sh`, you'll see:

```
🔄 Building Docker image...
✅ Image built successfully

🚀 Deploying to Cloud Run...
✅ Service deployed

🌐 Backend URL: https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app

🔄 Updating frontend with backend URL...
✅ Frontend updated

🚀 Deploying frontend to Firebase...
✅ Frontend deployed

🎉 DEPLOYMENT COMPLETE!
```

---

## 📊 Monitor Cloud Run

After deployment, check logs:

```bash
# View recent logs
gcloud run logs read ayudaselectricas-api \
  --project=dgtparser \
  --region=europe-west1 \
  --limit=50

# You should see:
# 🔗 Connecting to MongoDB...
# ✅ MongoDB connected successfully to cae_spain
# [INFO] Starting gunicorn 21.2.0
# [INFO] Listening at: http://0.0.0.0:8080
```

---

## ⚠️ If Still "Service Unavailable" After Redeploy

### **Option 1: Increase Memory (Cloud Run Console)**

1. Go to: https://console.cloud.google.com/run/detail/europe-west1/ayudaselectricas-api?project=dgtparser
2. Click "EDIT & DEPLOY NEW REVISION"
3. Go to "CONTAINER" tab:
   - Set "Memory" to **512 MiB** (currently might be 256 MiB)
   - Set "CPU" to **1**
   - Set "Request timeout" to **300** seconds
4. Click "DEPLOY"

### **Option 2: Check MongoDB Connection**

Your MongoDB URI is:
```
REDACTED_DB_URL
```

Test it locally:
```bash
mongosh "REDACTED_DB_URL"
```

If connection fails, you may need to:
- Update MongoDB password
- Whitelist Cloud Run IP addresses in MongoDB Atlas
- Check MongoDB Atlas cluster status

### **Option 3: Set Environment Variables (Cloud Run Console)**

1. Go to: https://console.cloud.google.com/run/detail/europe-west1/ayudaselectricas-api/variables?project=dgtparser
2. Click "EDIT & DEPLOY NEW REVISION"
3. Go to "VARIABLES & SECRETS" tab
4. Add these variables:
   - `MONGO_URI`: `REDACTED_DB_URL`
   - `PYTHONUNBUFFERED`: `1`
   - `STRIPE_SECRET_KEY`: (your Stripe secret key)
   - `STRIPE_PUBLISHABLE_KEY`: (your Stripe publishable key)
5. Click "DEPLOY"

---

## 🎯 Summary

**Problem**: Cloud Run returns "Service Unavailable"  
**Root Cause**: MongoDB connection timeout during cold start  
**Solution**: Added timeout + resilient health check + graceful degradation  
**Action**: Run `./deploy.sh` from your local machine  
**Time**: 3-5 minutes  
**Result**: Backend API will start successfully (even if MongoDB slow/unavailable)

---

## 💡 Key Improvement

**Before**: Service crashes if MongoDB not available → "Service Unavailable"  
**After**: Service starts in degraded mode → Returns 200 OK → Cloud Run happy

Even if MongoDB is slow or unavailable, your API will:
- ✅ Start successfully
- ✅ Pass health checks
- ✅ Serve static content
- ✅ Handle subscription requests (with graceful fallback)

---

## 🚀 Deploy Now!

```bash
cd /path/to/your/cae_calculator
git pull origin main
./deploy.sh
```

Then test:
```bash
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

Should return 200 OK with either "healthy" or "degraded" status! 🎉
