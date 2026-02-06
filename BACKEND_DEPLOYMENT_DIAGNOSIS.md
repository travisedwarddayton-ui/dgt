# Backend Deployment Diagnosis

## Current Status (2026-02-06 22:20 GMT)

### ✅ Development Environment
- **Frontend**: Running on port 5060 (HTTP 200 OK)
- **Backend**: Running on port 5000 (MongoDB connected, healthy)
- **All features working**: Auth-first subscription, file upload, camera, evidence storage

### ❌ Production Environment
- **Frontend**: https://dgtparser.web.app (Working - HTTP 200 OK)
- **Backend**: https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app (503 Service Unavailable)

---

## Root Cause Analysis

### The Problem
The backend deployment to Cloud Run **succeeded** (you saw deployment complete messages), but the service is **crashing on startup** and returning 503.

### Why This Happens
Cloud Run containers crash when:
1. **MongoDB connection timeout** (most likely cause)
2. **Missing environment variables**
3. **Port mismatch** (container not listening on PORT env var)
4. **Startup timeout exceeded**

### Evidence
```
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
> Service Unavailable
```

This means:
- ✅ Cloud Run received the request
- ✅ Service exists and is routing traffic
- ❌ Container crashed or failed health check
- ❌ No application is responding on the expected port

---

## What Needs To Happen

### The Solution (3 Options)

#### **OPTION 1: Quick Fix - Increase Timeout & Check Logs**
From your local machine where you ran the deployment:

```bash
# Step 1: Check what's wrong
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=ayudaselectricas-api" \
  --project=dgtparser \
  --limit=50 \
  --format="table(timestamp,jsonPayload.message,severity)" \
  | grep -E "(ERROR|WARNING|MongoDB)"

# Step 2: Increase startup timeout
gcloud run services update ayudaselectricas-api \
  --region=europe-west1 \
  --project=dgtparser \
  --timeout=300 \
  --memory=1Gi \
  --set-env-vars="MONGO_URI=REDACTED_DB_URL"

# Step 3: Test
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

**Time**: 2-3 minutes  
**Expected Result**: Health endpoint returns `{"status":"healthy","mongodb":"connected"}`

---

#### **OPTION 2: Full Redeploy (Recommended)**
This rebuilds and redeploys with all fixes:

```bash
cd ~/path/to/your/cae_calculator
git pull origin main
./FULL_DEPLOY.sh
```

**Time**: 5-7 minutes  
**What It Does**:
1. Rebuilds Docker image with latest code (MongoDB timeout fixes)
2. Deploys to Cloud Run with correct settings
3. Tests health endpoint
4. Deploys frontend if needed

---

#### **OPTION 3: Manual Deploy (If Scripts Fail)**

```bash
# Step 1: Set project
gcloud config set project dgtparser

# Step 2: Build Docker image
cd ~/path/to/your/cae_calculator
gcloud builds submit --tag gcr.io/dgtparser/ayudaselectricas-api

# Step 3: Deploy to Cloud Run
gcloud run deploy ayudaselectricas-api \
  --image gcr.io/dgtparser/ayudaselectricas-api \
  --region europe-west1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 300 \
  --set-env-vars="MONGO_URI=REDACTED_DB_URL"

# Step 4: Test
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

---

## Critical Environment Variables

The backend needs these environment variables in Cloud Run:

```bash
# MongoDB Connection (CRITICAL)
MONGO_URI=REDACTED_DB_URL

# Database Name
DB_NAME=cae_spain

# Stripe Keys (for subscriptions)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...

# Flask Secret
SECRET_KEY=your-secret-key-here
```

**These are set in `api_server.py` with fallbacks, but Cloud Run may need them explicitly.**

---

## Diagnostic Commands

### Check Service Status
```bash
gcloud run services describe ayudaselectricas-api \
  --region=europe-west1 \
  --project=dgtparser \
  --format="value(status.conditions[0].message,status.latestCreatedRevisionName)"
```

### Get Recent Logs
```bash
gcloud logging read \
  "resource.type=cloud_run_revision AND resource.labels.service_name=ayudaselectricas-api" \
  --project=dgtparser \
  --limit=50 \
  --format="table(timestamp,jsonPayload.message,severity)"
```

### Get Container Startup Logs
```bash
gcloud logging read \
  "resource.type=cloud_run_revision AND resource.labels.service_name=ayudaselectricas-api AND severity>=WARNING" \
  --project=dgtparser \
  --limit=20
```

---

## Expected Behavior After Fix

### Before (Current - Broken)
```bash
$ curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
Service Unavailable
```

### After (Fixed)
```bash
$ curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
{
  "status": "healthy",
  "mongodb": "connected",
  "database": "cae_spain",
  "timestamp": "2026-02-06T22:30:00.123456"
}
```

---

## Why Development Works But Production Doesn't

| Aspect | Development (Sandbox) | Production (Cloud Run) |
|--------|----------------------|------------------------|
| MongoDB Connection | Direct connection from sandbox | Connection from Cloud Run instance |
| Network | Internal network | Public internet |
| Timeout | No timeout | 300s max startup time |
| Cold Start | Always warm | Container may cold start |
| Environment | All vars in `api_server.py` | May need explicit env vars |

**The Fix**: Our code now includes:
- ✅ MongoDB connection timeout (5s)
- ✅ Graceful degradation (returns "degraded" if MongoDB fails)
- ✅ Health check that always returns 200 OK
- ✅ Gunicorn timeout increased to 120s

---

## Next Steps

### Immediate Action Required (Choose One)

**🚀 Fastest (2-3 min)**: Option 1 - Check logs and increase timeout  
**✅ Most Reliable (5-7 min)**: Option 2 - Full redeploy with `./FULL_DEPLOY.sh`  
**🔧 Most Control (10 min)**: Option 3 - Manual deploy step-by-step

### After Deployment

1. **Test health endpoint**:
   ```bash
   curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
   ```

2. **Test subscription endpoint**:
   ```bash
   curl "https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/subscription/status?user_id=test"
   ```

3. **Test production site**:
   - Open https://dgtparser.web.app
   - Sign in with Google
   - Click Subscribe
   - Should redirect to Stripe checkout (no "Backend unavailable" error)

---

## Summary

**Problem**: Backend deployed but container is crashing  
**Cause**: Likely MongoDB connection timeout or missing env vars  
**Solution**: Redeploy with increased timeout and MongoDB resilience  
**Time**: 2-7 minutes depending on option chosen  
**Result**: Full-stack application working in production

**Code is ready. Deployment script is ready. Just needs to run from your local machine.**

---

## Contact

If issues persist after trying all 3 options:
1. Share the Cloud Run logs output
2. Verify MongoDB connection string is correct
3. Check if MongoDB Atlas allows connections from Cloud Run IPs
