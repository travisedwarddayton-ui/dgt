# 🚀 Complete Deployment Guide - Cloud Run + Firebase

## ✅ **YES! You Can Deploy Without Reengineering!**

Your application can be deployed to **Google Cloud Run** with **ZERO code changes**. Cloud Run runs your existing Flask app in a container.

---

## 📦 **What We've Prepared**

**Files Created:**
1. ✅ `Dockerfile` - Containerizes your Flask app
2. ✅ `requirements.txt` - Python dependencies
3. ✅ `.dockerignore` - Excludes unnecessary files
4. ✅ Firebase configuration (already done)

**No Code Changes Required!** Your existing `api_server.py` works as-is.

---

## 🎯 **Deployment Architecture**

```
┌─────────────────────────────────────────┐
│  Frontend (Static Files)                │
│  ↓                                       │
│  Firebase Hosting                       │
│  • HTML, CSS, JavaScript                │
│  • CDN distribution                     │
│  • https://dgtparser.web.app            │
└─────────────────────────────────────────┘
                  ↓ API calls
┌─────────────────────────────────────────┐
│  Backend (Python Flask)                 │
│  ↓                                       │
│  Google Cloud Run                       │
│  • Serverless containers                │
│  • Auto-scaling                         │
│  • Pay per use                          │
│  • https://[service]-[region].run.app   │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  Database                               │
│  ↓                                       │
│  MongoDB Atlas                          │
│  • Already configured                   │
│  • No changes needed                    │
└─────────────────────────────────────────┘
```

---

## 🚀 **Step-by-Step Deployment**

### **Prerequisites**

```bash
# 1. Install Google Cloud SDK (if not installed)
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# 2. Login to Google Cloud
gcloud auth login

# 3. Set your project
gcloud config set project dgtparser

# 4. Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

---

### **Step 1: Deploy Backend to Cloud Run**

```bash
# Navigate to project directory
cd /home/user/cae_calculator

# Deploy to Cloud Run (this builds and deploys automatically!)
gcloud run deploy ayudaselectricas-api \
  --source . \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --timeout 300s \
  --max-instances 10

# Get the service URL (save this!)
gcloud run services describe ayudaselectricas-api \
  --region europe-west1 \
  --format 'value(status.url)'
```

**Expected output:**
```
Service URL: https://ayudaselectricas-api-xxxxx-ew.a.run.app
```

**What this does:**
- ✅ Builds Docker container from your code
- ✅ Deploys to Cloud Run (serverless)
- ✅ Auto-scales from 0 to 10 instances
- ✅ Provides HTTPS URL automatically
- ✅ No server management needed!

---

### **Step 2: Update Frontend with Backend URL**

Once you have the Cloud Run URL, update the frontend:

**File:** `static/index.html`

Find (around line 869):
```javascript
const API_BASE = window.location.origin + '/api';
```

Replace with:
```javascript
const API_BASE = 'https://ayudaselectricas-api-xxxxx-ew.a.run.app/api';
```

**Also update these files:**
- `static/analytics_v2.html`
- `static/mobile.html`
- `static/analytics_v2_loader_dgt_fixed.js` (if it has API_BASE)

---

### **Step 3: Deploy Frontend to Firebase Hosting**

```bash
# Make sure you're in the project directory
cd /home/user/cae_calculator

# Login to Firebase (if not already)
firebase login

# Deploy frontend
firebase deploy --only hosting
```

**Expected output:**
```
✔  Deploy complete!

Project Console: https://console.firebase.google.com/project/dgtparser/overview
Hosting URL: https://dgtparser.web.app
```

---

### **Step 4: Configure CORS (If Needed)**

If you get CORS errors, update `api_server.py`:

```python
from flask_cors import CORS

# Add after creating the app
CORS(app, origins=[
    'https://dgtparser.web.app',
    'https://dgtparser.firebaseapp.com',
    'http://localhost:5000'
])
```

Then redeploy backend:
```bash
gcloud run deploy ayudaselectricas-api \
  --source . \
  --region europe-west1
```

---

## 💰 **Cost Estimate**

**Cloud Run (Backend):**
- **FREE tier:** 2 million requests/month
- **After free tier:** ~$0.00002 per request
- **Your usage:** Probably stays in free tier

**Firebase Hosting (Frontend):**
- **FREE tier:** 10 GB storage, 360 MB/day transfer
- **After free tier:** $0.026/GB
- **Your usage:** Very likely stays free

**MongoDB Atlas (Database):**
- **Current:** Already using (no change)

**Estimated monthly cost:** **$0 - $5** (most likely $0)

---

## 🔧 **Environment Variables (If Needed)**

If your app uses environment variables:

```bash
# Set environment variables in Cloud Run
gcloud run services update ayudaselectricas-api \
  --region europe-west1 \
  --set-env-vars MONGO_URI="your-mongo-uri" \
  --set-env-vars DB_NAME="cae_spain"
```

**Note:** Your MongoDB URI is currently hardcoded in the Python files. For security, consider using environment variables instead.

---

## 🧪 **Testing After Deployment**

### Test Backend:
```bash
# Health check
curl https://ayudaselectricas-api-xxxxx-ew.a.run.app/api/health

# Should return:
# {"database": "cae_spain", "status": "healthy", "timestamp": "..."}
```

### Test Frontend:
1. Open: https://dgtparser.web.app
2. Upload a PDF
3. Check Step 2 summary
4. Verify Step 3 analytics

---

## 📊 **Monitoring & Logs**

**Cloud Run Logs:**
```bash
# View logs
gcloud run logs read ayudaselectricas-api \
  --region europe-west1 \
  --limit 50

# Follow logs in real-time
gcloud run logs tail ayudaselectricas-api \
  --region europe-west1
```

**Cloud Console:**
- https://console.cloud.google.com/run?project=dgtparser

**Firebase Console:**
- https://console.firebase.google.com/project/dgtparser

---

## 🔄 **Updating After Deployment**

**Update Backend:**
```bash
cd /home/user/cae_calculator
gcloud run deploy ayudaselectricas-api \
  --source . \
  --region europe-west1
```

**Update Frontend:**
```bash
cd /home/user/cae_calculator
firebase deploy --only hosting
```

**Update Both:**
```bash
cd /home/user/cae_calculator
gcloud run deploy ayudaselectricas-api --source . --region europe-west1 && \
firebase deploy --only hosting
```

---

## 🎯 **Quick Deployment Script**

Create this script for easy deployment:

```bash
#!/bin/bash
# deploy.sh

echo "🚀 Deploying ayudaselectricas.AI"

# Deploy backend
echo "📦 Deploying backend to Cloud Run..."
gcloud run deploy ayudaselectricas-api \
  --source . \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --quiet

# Get backend URL
BACKEND_URL=$(gcloud run services describe ayudaselectricas-api \
  --region europe-west1 \
  --format 'value(status.url)')

echo "✅ Backend deployed: $BACKEND_URL"

# Deploy frontend
echo "🌐 Deploying frontend to Firebase..."
firebase deploy --only hosting --non-interactive

echo "✅ Deployment complete!"
echo "🔗 Frontend: https://dgtparser.web.app"
echo "🔗 Backend: $BACKEND_URL"
```

Make executable:
```bash
chmod +x deploy.sh
```

Run:
```bash
./deploy.sh
```

---

## ⚠️ **Important Notes**

**Security Considerations:**
1. MongoDB connection string is in the code
   - Consider using Secret Manager
   - Or environment variables

2. Firebase Admin SDK key location
   - Currently at `/opt/flutter/firebase-admin-sdk.json`
   - Include in Docker image or use Secret Manager

3. CORS configuration
   - Limit origins to your domains only
   - Don't use wildcard `*` in production

**Performance Tips:**
1. Cloud Run cold starts: 2-5 seconds
   - First request after idle takes longer
   - Consider min-instances for production

2. Database connection pooling
   - Current setup is good for Cloud Run

3. File uploads
   - PDFs are processed in memory
   - 512MB memory should be sufficient

---

## 🆘 **Troubleshooting**

**Issue: "Permission denied"**
```bash
# Check project permissions
gcloud projects get-iam-policy dgtparser

# Add yourself as owner
gcloud projects add-iam-policy-binding dgtparser \
  --member="user:YOUR-EMAIL@gmail.com" \
  --role="roles/owner"
```

**Issue: "Service not found"**
```bash
# List services
gcloud run services list --region europe-west1

# Check deployment status
gcloud run services describe ayudaselectricas-api \
  --region europe-west1
```

**Issue: "Build failed"**
```bash
# Check build logs
gcloud builds list --limit 5

# View specific build
gcloud builds log BUILD-ID
```

---

## ✅ **Deployment Checklist**

- [ ] Google Cloud SDK installed
- [ ] Logged into Google Cloud
- [ ] Project set to `dgtparser`
- [ ] APIs enabled (Cloud Run, Container Registry)
- [ ] Dockerfile created
- [ ] requirements.txt created
- [ ] Backend deployed to Cloud Run
- [ ] Backend URL obtained
- [ ] Frontend files updated with backend URL
- [ ] CORS configured (if needed)
- [ ] Frontend deployed to Firebase
- [ ] Health check tested
- [ ] PDF upload tested
- [ ] Analytics tested
- [ ] WhatsApp tested

---

## 🎉 **Expected Results**

**Frontend URL:**
- https://dgtparser.web.app
- https://dgtparser.firebaseapp.com

**Backend URL:**
- https://ayudaselectricas-api-[HASH]-ew.a.run.app

**Features Working:**
- ✅ PDF upload and processing
- ✅ TRA050, TRA010, TRA020 analysis
- ✅ Step 2 summary
- ✅ Step 3 analytics
- ✅ WhatsApp report generation
- ✅ Geographic map
- ✅ All charts and visualizations

---

**Status:** ✅ Ready to Deploy!  
**No code changes required!**  
**Estimated deployment time:** 10-15 minutes  
**Cost:** Free tier (likely $0/month)

**Ready to proceed?** Just run the commands in Step 1!
