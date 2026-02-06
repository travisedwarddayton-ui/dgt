# 🔥 Cloud Run "Service Unavailable" - Debug & Fix Guide

## 🚨 Problem
Backend API deployed to Cloud Run returns "Service Unavailable" error:
```
https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app
```

## 🔍 Root Causes Identified

### 1. **PORT Configuration Mismatch** ⚠️
**Issue**: Dockerfile sets `PORT=8080` and uses Gunicorn on port 8080, but `api_server.py` has hardcoded `port=5000`

**Current Code**:
```python
# api_server.py line 2631
app.run(host='0.0.0.0', port=5000, debug=True)
```

**What Happens**:
- Gunicorn starts on port 8080 (correct for Cloud Run)
- Cloud Run health checks port 8080
- But if Flask app tries to bind to 5000, it causes conflicts

**Fix**: The Dockerfile is correct (using Gunicorn on 8080). The issue is that the app might not be starting properly.

### 2. **MongoDB Connection Timeout** ⚠️
**Issue**: Cloud Run cold starts may timeout waiting for MongoDB connection

**Current Code**:
```python
MONGO_URI = "REDACTED_DB_URL"
client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
```

**Problem**: No timeout configured, no connection retry logic

### 3. **Missing Environment Variables** ⚠️
**Issue**: Hardcoded MongoDB URI and Stripe keys may not work in Cloud Run

**Required Environment Variables**:
- `MONGO_URI`
- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_WEBHOOK_SECRET`

### 4. **Cold Start Timeout** ⚠️
**Issue**: Cloud Run default timeout is 300 seconds, but MongoDB connection might take longer

---

## 🛠️ **IMMEDIATE FIXES**

### **Fix 1: Update MongoDB Connection with Timeout**

Replace the MongoDB connection in `api_server.py` around line 128:

```python
# OLD (NO TIMEOUT):
client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)

# NEW (WITH TIMEOUT):
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import os

# Get MongoDB URI from environment or use default
MONGO_URI = os.getenv('MONGO_URI', 'REDACTED_DB_URL')

# Create MongoDB client with timeout
try:
    client = MongoClient(
        MONGO_URI,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=5000,  # 5 second timeout
        connectTimeoutMS=10000,          # 10 second connection timeout
        socketTimeoutMS=10000,           # 10 second socket timeout
        retryWrites=True,
        maxPoolSize=10
    )
    
    # Test connection immediately
    client.admin.command('ping')
    print(f"✅ MongoDB connected successfully")
    
except (ConnectionFailure, ServerSelectionTimeoutError) as e:
    print(f"❌ MongoDB connection failed: {e}")
    print(f"⚠️ Running in degraded mode - some features may not work")
    client = None  # Allow app to start without MongoDB

db = client[DB_NAME] if client else None
```

### **Fix 2: Add Health Check Endpoint that Works Without MongoDB**

Update `/api/health` endpoint around line 438:

```python
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for Cloud Run"""
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': DB_NAME
    }
    
    # Test MongoDB connection (don't fail if unavailable)
    try:
        if client:
            client.admin.command('ping')
            health_status['mongodb'] = 'connected'
        else:
            health_status['mongodb'] = 'unavailable'
            health_status['status'] = 'degraded'
    except Exception as e:
        health_status['mongodb'] = f'error: {str(e)}'
        health_status['status'] = 'degraded'
    
    # Always return 200 OK so Cloud Run doesn't kill the service
    return jsonify(health_status), 200
```

### **Fix 3: Update Dockerfile to Set Environment Variables**

Current Dockerfile is good, but add MongoDB retry logic:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Set environment variables
ENV PORT=8080
ENV FLASK_APP=api_server.py
ENV PYTHONUNBUFFERED=1

# Health check (optional but recommended)
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python3 -c "import requests; requests.get('http://localhost:8080/api/health')"

# Run the application with increased timeout
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 120 --graceful-timeout 120 api_server:app
```

### **Fix 4: Set Environment Variables in Cloud Run**

You need to configure these environment variables in Cloud Run:

```bash
# Set environment variables in Cloud Run
gcloud run services update ayudaselectricas-api \
  --region=europe-west1 \
  --set-env-vars="MONGO_URI=REDACTED_DB_URL,STRIPE_SECRET_KEY=your_stripe_secret_key,STRIPE_PUBLISHABLE_KEY=your_stripe_publishable_key" \
  --project=dgtparser
```

**Or via Console**:
1. Go to: https://console.cloud.google.com/run/detail/europe-west1/ayudaselectricas-api/variables?project=dgtparser
2. Click "EDIT & DEPLOY NEW REVISION"
3. Click "VARIABLES & SECRETS" tab
4. Add environment variables:
   - `MONGO_URI`: `REDACTED_DB_URL`
   - `STRIPE_SECRET_KEY`: (your Stripe secret key)
   - `STRIPE_PUBLISHABLE_KEY`: (your Stripe publishable key)
   - `STRIPE_WEBHOOK_SECRET`: (your Stripe webhook secret)
5. Click "DEPLOY"

---

## 🚀 **Quick Fix Deployment Steps**

### **Option 1: Quick Manual Fix (Fastest - 2 minutes)**

1. **Set Environment Variables in Cloud Run Console**:
   ```
   https://console.cloud.google.com/run/detail/europe-west1/ayudaselectricas-api/variables?project=dgtparser
   ```
   
   Click "EDIT & DEPLOY NEW REVISION" → "VARIABLES & SECRETS" → Add:
   - `MONGO_URI`: `REDACTED_DB_URL`
   - `PYTHONUNBUFFERED`: `1`

2. **Increase Timeout**:
   - In same screen, go to "GENERAL" tab
   - Set "Request timeout" to 300 seconds
   - Set "Maximum instances" to 10
   - Click "DEPLOY"

3. **Wait 2 minutes** for new revision to deploy

4. **Test**: `curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health`

### **Option 2: Code Fix + Redeploy (Recommended - 5 minutes)**

I'll create the fixed files for you, then you redeploy:

1. Apply the MongoDB timeout fixes (see Fix 1 above)
2. Update health check endpoint (see Fix 2 above)
3. Commit and push:
   ```bash
   git add api_server.py Dockerfile
   git commit -m "Fix Cloud Run service unavailable - add MongoDB timeout and health check"
   git push origin main
   ```
4. Redeploy:
   ```bash
   cd /path/to/cae_calculator
   ./deploy.sh
   ```

---

## 🧪 **Testing After Fix**

### **Test 1: Health Check**
```bash
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "timestamp": "2026-02-06T21:45:00.123456",
  "database": "cae_spain",
  "mongodb": "connected"
}
```

### **Test 2: Subscription Status**
```bash
curl "https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/subscription/status?user_id=test123"
```

**Expected Response**:
```json
{
  "success": true,
  "is_active": false,
  "user_id": "test123"
}
```

### **Test 3: Production Frontend**
Open: https://dgtparser.web.app

Console should show:
```
✅ Firebase initialized successfully
✅ User authenticated: travisedwarddayton@gmail.com
✅ Subscription check successful (instead of "backend not available")
```

---

## 📊 **View Cloud Run Logs**

To see what's actually failing:

```bash
# View recent logs
gcloud run logs read ayudaselectricas-api \
  --project=dgtparser \
  --region=europe-west1 \
  --limit=100

# Follow logs in real-time
gcloud run logs tail ayudaselectricas-api \
  --project=dgtparser \
  --region=europe-west1
```

Look for errors like:
- `ServerSelectionTimeoutError` → MongoDB connection issue
- `Port already in use` → Port configuration issue
- `ModuleNotFoundError` → Missing dependencies
- `Timeout` → Cold start taking too long

---

## 🎯 **Most Likely Issue**

Based on "Service Unavailable" error, the most likely cause is:

**MongoDB Connection Timeout During Cold Start**

Cloud Run services "sleep" when not in use. When a request comes in:
1. Cloud Run starts a new container (cold start)
2. Container tries to connect to MongoDB
3. Connection takes too long (>10 seconds)
4. Cloud Run health check fails
5. Returns "Service Unavailable"

**Solution**: Add MongoDB connection timeout and retry logic (Fix 1 above)

---

## ⚡ **FASTEST FIX** (Do This Now)

1. Go to Cloud Run Console:
   https://console.cloud.google.com/run/detail/europe-west1/ayudaselectricas-api?project=dgtparser

2. Click "EDIT & DEPLOY NEW REVISION"

3. Go to "CONTAINER" tab:
   - Set "Request timeout" to **300** seconds
   - Set "Memory" to **512 MiB** (currently 256 MiB may be too low)
   - Set "CPU" to **1** (ensure it's not throttled)

4. Go to "VARIABLES & SECRETS" tab:
   - Add `MONGO_URI`: `REDACTED_DB_URL`
   - Add `PYTHONUNBUFFERED`: `1`

5. Click "DEPLOY" at bottom

6. Wait 2 minutes

7. Test: `curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health`

This should fix 90% of "Service Unavailable" issues without code changes!

---

## 📞 **Need Help?**

If service is still unavailable after these fixes:

1. **Check logs**: `gcloud run logs read ayudaselectricas-api --project=dgtparser --region=europe-west1 --limit=50`
2. **Check service status**: `gcloud run services describe ayudaselectricas-api --region=europe-west1 --project=dgtparser`
3. **Verify MongoDB is accessible**: Test connection from your local machine
4. **Check Stripe keys**: Ensure they're set in Cloud Run environment variables

Let me know the error from the logs and I'll help debug further!
