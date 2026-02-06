# 🎯 DOMAIN CONFIGURATION ANALYSIS

## Firebase Hosting Domains (From Screenshot)

### Your Active Domains:
1. **dgtparser.web.app** (Default Firebase domain)
2. **dgtparser.firebaseapp.com** (Default Firebase domain)
3. **ayudaselectricas.ai** (Custom domain - Connected ✅)

---

## 🔍 Current Situation

### **Frontend Deployment:**
- Your app is deployed to **THREE domains**:
  - `https://dgtparser.web.app`
  - `https://dgtparser.firebaseapp.com`
  - `https://ayudaselectricas.ai` ← **Your custom domain**

All three serve **THE SAME** frontend files from Firebase Hosting.

### **Backend Deployment:**
- Cloud Run backend: `https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app`
- Status: **503 Service Unavailable** (needs stripe fix deployment)

---

## ⚠️ The Problem

### **Frontend Configuration (index.html line 349):**
```javascript
const API_BASE = window.location.origin.replace(':5060', ':5000').replace('5060-', '5000-') + '/api';
```

### **What This Produces:**

| Domain | `window.location.origin` | After replace | Final `API_BASE` |
|--------|-------------------------|---------------|------------------|
| **Development** | `http://localhost:5060` | `http://localhost:5000` | `http://localhost:5000/api` ✅ |
| **dgtparser.web.app** | `https://dgtparser.web.app` | `https://dgtparser.web.app` | `https://dgtparser.web.app/api` ❌ |
| **ayudaselectricas.ai** | `https://ayudaselectricas.ai` | `https://ayudaselectricas.ai` | `https://ayudaselectricas.ai/api` ❌ |

### **Result:**
- ✅ **Development**: Works (backend at localhost:5000)
- ❌ **Production**: Fails (no backend at dgtparser.web.app/api or ayudaselectricas.ai/api)

---

## 🎯 Why You're Seeing "Subscription backend not available"

### **Your Console Logs Show:**
```javascript
{API_BASE: 'https://ayudaselectricas.ai/api', SESSION_ID: '...'}
```

### **What Happens:**
1. User opens `https://ayudaselectricas.ai`
2. Frontend sets `API_BASE = 'https://ayudaselectricas.ai/api'`
3. Frontend tries: `fetch('https://ayudaselectricas.ai/api/subscription/status')`
4. Returns: **HTML page** (the frontend app itself), not JSON
5. Frontend detects: "This isn't JSON!" → Logs fallback message
6. Charts stay locked (safe default)

---

## ✅ Solutions

### **Option 1: Environment-Based API_BASE (Recommended)**

Update `static/index.html` line 349:

```javascript
// Old (broken in production)
const API_BASE = window.location.origin.replace(':5060', ':5000').replace('5060-', '5000-') + '/api';

// New (works everywhere)
const API_BASE = (window.location.hostname.includes('localhost') || window.location.hostname.includes('sandbox'))
    ? window.location.origin.replace(':5060', ':5000').replace('5060-', '5000-') + '/api'
    : 'https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api';
```

**Result:**
- ✅ Development: `http://localhost:5000/api`
- ✅ Production: `https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api`

---

### **Option 2: Use Custom Domain for Backend (Advanced)**

Set up a subdomain: `api.ayudaselectricas.ai` → Points to Cloud Run

**DNS Configuration:**
```
Type: CNAME
Name: api
Value: ghs.googlehosted.com
```

**Then update frontend:**
```javascript
const API_BASE = (window.location.hostname.includes('localhost') || window.location.hostname.includes('sandbox'))
    ? window.location.origin.replace(':5060', ':5000').replace('5060-', '5000-') + '/api'
    : 'https://api.ayudaselectricas.ai';
```

**Advantages:**
- ✅ Cleaner URL structure
- ✅ Professional domain setup
- ✅ Easier CORS configuration

---

### **Option 3: Firebase Functions Proxy (Alternative)**

Deploy Cloud Run backend as a Firebase Function, then it lives at:
```
https://ayudaselectricas.ai/api
```

But this requires rewriting backend deployment.

---

## 🚀 Recommended Action Plan

### **Step 1: Fix Backend (Add Stripe)**
```bash
cd ~/Desktop/cae_calculator
git pull origin main  # Get commit 1ea944e with stripe fix
gcloud builds submit --tag gcr.io/dgtparser/ayudaselectricas-api --project=dgtparser
gcloud run deploy ayudaselectricas-api \
  --image gcr.io/dgtparser/ayudaselectricas-api \
  --region europe-west1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 300 \
  --project=dgtparser
```

### **Step 2: Fix Frontend API_BASE**
```bash
cd ~/Desktop/cae_calculator
# Edit static/index.html line 349 (use Option 1 code above)
git add static/index.html
git commit -m "Fix: Point API_BASE to Cloud Run backend in production"
git push origin main
firebase deploy --only hosting --project=dgtparser
```

### **Step 3: Test**
```bash
# Test backend
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health

# Test frontend
open https://ayudaselectricas.ai
# Should see: ✅ User has active subscription (if subscribed)
# Or: Charts locked for free tier (if not subscribed)
```

---

## 📊 Summary

| Item | Current Status | After Fix |
|------|---------------|-----------|
| **Frontend Domain** | ayudaselectricas.ai ✅ | ayudaselectricas.ai ✅ |
| **Backend URL** | ayudaselectricas-api-ny52or4cvq-ew.a.run.app | Same |
| **Backend Status** | 503 (missing stripe) | 200 OK ✅ |
| **API_BASE Config** | ❌ Points to frontend domain | ✅ Points to Cloud Run |
| **Subscription Check** | ❌ "Backend not available" | ✅ Returns JSON |
| **Charts** | 🔒 Locked (fallback) | 🔓 Unlocked (with subscription) |

---

## 💡 Key Insight

**The "Subscription backend not available" message is NOT a bug** - it's working exactly as designed! Your frontend is correctly detecting that `ayudaselectricas.ai/api` doesn't return JSON, and gracefully falling back to locked charts.

**The fix**: Update `API_BASE` to point to your actual Cloud Run backend URL.

---

*Generated: 2026-02-06 22:35 GMT*  
*Custom Domain: ayudaselectricas.ai*  
*Backend: ayudaselectricas-api-ny52or4cvq-ew.a.run.app*
