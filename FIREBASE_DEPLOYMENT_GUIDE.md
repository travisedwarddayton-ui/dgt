# 🚀 Firebase Deployment Guide - ayudaselectricas.AI

## 📋 Project Information

**Firebase Project:** dgtparser  
**Project ID:** dgtparser  
**Project Number:** 567222916987

---

## ⚠️ Important: Architecture Decision Required

Your application consists of:
1. **Frontend:** Static HTML/CSS/JavaScript files
2. **Backend:** Python Flask API server
3. **Database:** MongoDB Atlas (cloud-hosted)

Firebase Hosting is designed for **static websites only**. You need to choose a deployment strategy:

---

## 🎯 Deployment Options

### **Option 1: Static Frontend Only (Quickest)**

**What gets deployed:**
- ✅ Frontend files (`static/` folder)
- ✅ All HTML, CSS, JS, images

**What stays on current server:**
- 🔴 Python Flask API (`api_server.py`)
- 🔴 Backend logic (`mongodb_setup.py`, etc.)

**Configuration needed:**
- Update frontend API calls to point to your backend server URL
- Configure CORS on backend to allow Firebase domain

**Pros:**
- ✅ Fast deployment
- ✅ CDN benefits for frontend
- ✅ Minimal changes required

**Cons:**
- 🔴 Backend must remain on separate server
- 🔴 Need to manage CORS configuration

---

### **Option 2: Full Migration to Google Cloud**

**What gets deployed:**
- ✅ Frontend → Firebase Hosting
- ✅ Backend → Google Cloud Functions or Cloud Run
- ✅ Database → Already on MongoDB Atlas

**Configuration needed:**
- Refactor Flask API for Cloud Functions/Run
- Set up environment variables
- Configure authentication
- Update all API endpoints

**Pros:**
- ✅ Fully serverless
- ✅ Auto-scaling
- ✅ Unified Google Cloud ecosystem

**Cons:**
- 🔴 Complex migration
- 🔴 Learning curve for Cloud Functions
- 🔴 Potential costs

---

### **Option 3: Hybrid (Recommended)**

**What gets deployed:**
- ✅ Frontend → Firebase Hosting (CDN)

**What stays separate:**
- 🔴 Backend → Current server or deploy to Cloud Run

**Configuration:**
- Use Cloud Run for Python backend (easier than Functions)
- Firebase Hosting for static files
- MongoDB Atlas remains unchanged

**Pros:**
- ✅ Good balance of benefits
- ✅ Backend stays Python-based
- ✅ Frontend gets CDN benefits

**Cons:**
- 🔴 Two deployment processes
- 🔴 CORS configuration needed

---

## 🛠️ Quick Deployment: Frontend Only

If you want to deploy just the frontend immediately:

### Step 1: Update Frontend API Configuration

Your frontend currently calls `window.location.origin + '/api'`. You need to change this to your backend server URL.

**Current code (index.html):**
```javascript
const API_BASE = window.location.origin + '/api';
```

**Should become:**
```javascript
const API_BASE = 'https://YOUR-BACKEND-URL.com/api';
```

### Step 2: Configure Backend CORS

Update `api_server.py` to allow your Firebase domain:

```python
from flask_cors import CORS

# Allow Firebase domain
CORS(app, origins=[
    'https://dgtparser.web.app',
    'https://dgtparser.firebaseapp.com',
    'http://localhost:5000'  # for local testing
])
```

### Step 3: Deploy to Firebase

```bash
# Login to Firebase (if not already logged in)
firebase login

# Deploy hosting
firebase deploy --only hosting
```

---

## 📦 Current Configuration Files

**Created files:**
- ✅ `.firebaserc` - Project configuration
- ✅ `firebase.json` - Hosting configuration  
- ✅ `.firebaseignore` - Files to exclude from deployment

**Firebase Configuration:**
```json
{
  "hosting": {
    "public": "static",
    "rewrites": [
      {
        "source": "**",
        "destination": "/index.html"
      }
    ]
  }
}
```

---

## 🚀 Deployment Commands

### Deploy Everything:
```bash
firebase deploy
```

### Deploy Only Hosting:
```bash
firebase deploy --only hosting
```

### Preview Before Deploy:
```bash
firebase serve
```

### View Deployed Site:
```bash
firebase open hosting:site
```

---

## 🔗 Expected URLs After Deployment

**Primary URL:**
- https://dgtparser.web.app

**Alternative URL:**
- https://dgtparser.firebaseapp.com

**Custom Domain (if configured):**
- https://ayudaselectricas.ai

---

## ⚠️ Critical Tasks Before Deployment

### 1. Update API Endpoint in Frontend

**Files to modify:**
- `static/index.html`
- `static/analytics_v2.html`
- `static/mobile.html`
- Any other HTML files with API calls

**Find and replace:**
```javascript
// OLD
const API_BASE = window.location.origin + '/api';

// NEW
const API_BASE = 'https://YOUR-BACKEND-SERVER.com/api';
```

### 2. Configure CORS on Backend

Your Flask API must allow requests from Firebase domains.

### 3. Test Backend Accessibility

Ensure your backend server is accessible from external domains (not just localhost).

---

## 🧪 Testing Checklist

After deployment:

- [ ] Frontend loads on Firebase URL
- [ ] API calls reach backend server
- [ ] CORS allows requests
- [ ] PDF upload works
- [ ] Step 2 summary displays
- [ ] Step 3 analytics loads
- [ ] WhatsApp buttons work
- [ ] All charts render correctly

---

## 📊 Deployment Status

**Current Setup:**
- Firebase CLI: ✅ Installed (v14.20.0)
- Project Config: ✅ Created (.firebaserc)
- Hosting Config: ✅ Created (firebase.json)
- Ignore File: ✅ Created (.firebaseignore)

**Ready to Deploy:** ⚠️ **PENDING - Need Backend URL Configuration**

---

## 🔧 Alternative: Full Backend Migration to Cloud Run

If you want the complete application on Google Cloud:

### Step 1: Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "api_server.py"]
```

### Step 2: Deploy to Cloud Run

```bash
gcloud run deploy ayudaselectricas-api \
  --source . \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated
```

### Step 3: Update Frontend with Cloud Run URL

Then deploy frontend to Firebase Hosting.

---

## 📞 Support & Resources

**Firebase Console:**
https://console.firebase.google.com/project/dgtparser

**Firebase Hosting Docs:**
https://firebase.google.com/docs/hosting

**Cloud Run Docs:**
https://cloud.google.com/run/docs

---

## 🎯 Recommended Next Steps

**I recommend Option 3 (Hybrid Approach):**

1. **Keep backend on current server** (it's working)
2. **Deploy frontend to Firebase** (get CDN benefits)
3. **Configure CORS** to allow Firebase domain
4. **Update API_BASE** in frontend to point to backend server

This gives you:
- ✅ Fast, cached frontend delivery
- ✅ Minimal changes required
- ✅ Working backend stays as-is
- ✅ Easy to test and rollback

---

**Status:** ⏸️ Awaiting Backend URL Configuration  
**Next Action:** Provide backend server URL or choose deployment option  
**Created:** February 5, 2026
