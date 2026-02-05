# 🚀 Manual Deployment Instructions

## ⚠️ Authentication Required

I cannot perform interactive authentication in this sandbox environment. You have **two options**:

---

## **Option A: Run the Automated Script** ⭐ Recommended

I've created a complete deployment script that handles everything automatically.

### Steps:

1. **Download the repository** (if not already local):
```bash
git clone https://github.com/travisedwarddayton-ui/dgt.git
cd dgt
```

2. **Run the deployment script**:
```bash
./deploy.sh
```

The script will:
- ✅ Check all prerequisites
- ✅ Authenticate with Google Cloud (prompts you)
- ✅ Enable required APIs
- ✅ Deploy backend to Cloud Run
- ✅ Update frontend with backend URL
- ✅ Deploy frontend to Firebase
- ✅ Show you the live URLs

**Estimated time:** 10-15 minutes

---

## **Option B: Manual Step-by-Step**

If you prefer to run commands manually:

### **1. Authenticate with Google Cloud**

```bash
gcloud auth login
```

This opens a browser for you to login with your Google account.

### **2. Set the project**

```bash
gcloud config set project dgtparser
```

### **3. Enable required APIs**

```bash
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### **4. Deploy backend to Cloud Run**

```bash
cd /path/to/cae_calculator

gcloud run deploy ayudaselectricas-api \
  --source . \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --timeout 300s
```

**This will take 5-10 minutes**. When done, you'll see:
```
Service [ayudaselectricas-api] revision [xxx] has been deployed and is serving 100 percent of traffic.
Service URL: https://ayudaselectricas-api-xxxxx-ew.a.run.app
```

**COPY THIS URL!** You need it for the next step.

### **5. Update frontend with backend URL**

Replace `YOUR_BACKEND_URL` with the URL from step 4:

**File: `static/index.html`** (around line 869)
```javascript
// Find this line:
const API_BASE = window.location.origin + '/api';

// Replace with:
const API_BASE = 'https://ayudaselectricas-api-xxxxx-ew.a.run.app/api';
```

**File: `static/analytics_v2.html`** (if it has API_BASE)
```javascript
const API_BASE = 'https://ayudaselectricas-api-xxxxx-ew.a.run.app/api';
```

**File: `static/mobile.html`** (if it has API_BASE)
```javascript
const API_BASE = 'https://ayudaselectricas-api-xxxxx-ew.a.run.app/api';
```

### **6. Test backend**

```bash
curl https://ayudaselectricas-api-xxxxx-ew.a.run.app/api/health
```

Should return:
```json
{"database": "cae_spain", "status": "healthy", "timestamp": "..."}
```

### **7. Login to Firebase**

```bash
firebase login
```

### **8. Deploy frontend**

```bash
firebase deploy --only hosting
```

**Expected output:**
```
✔  Deploy complete!

Hosting URL: https://dgtparser.web.app
```

### **9. Test your live application**

Open: https://dgtparser.web.app

Try:
- Upload a PDF
- Check Step 2 summary
- View Step 3 analytics
- Test WhatsApp report

---

## 🎯 Quick Command Summary

```bash
# 1. Authenticate
gcloud auth login

# 2. Set project
gcloud config set project dgtparser

# 3. Deploy backend
cd /path/to/cae_calculator
gcloud run deploy ayudaselectricas-api --source . --region europe-west1 --allow-unauthenticated

# 4. Get backend URL
gcloud run services describe ayudaselectricas-api --region europe-west1 --format 'value(status.url)'

# 5. Update frontend files with backend URL (manual edit)

# 6. Deploy frontend
firebase login
firebase deploy --only hosting
```

---

## 📊 Expected Results

**Backend URL:**
```
https://ayudaselectricas-api-[RANDOM]-ew.a.run.app
```

**Frontend URLs:**
```
https://dgtparser.web.app
https://dgtparser.firebaseapp.com
```

**Management Consoles:**
```
Firebase: https://console.firebase.google.com/project/dgtparser
Cloud Run: https://console.cloud.google.com/run?project=dgtparser
```

---

## 🆘 Troubleshooting

### "Permission denied"
```bash
# Check your permissions
gcloud projects get-iam-policy dgtparser

# If you need to add permissions, the project owner can run:
gcloud projects add-iam-policy-binding dgtparser \
  --member="user:YOUR-EMAIL@gmail.com" \
  --role="roles/owner"
```

### "API not enabled"
```bash
# Enable all required APIs at once
gcloud services enable run.googleapis.com containerregistry.googleapis.com cloudbuild.googleapis.com
```

### "Build failed"
```bash
# Check build logs
gcloud builds list --limit 5
gcloud builds log BUILD-ID
```

### "Firebase login issues"
```bash
# Logout and login again
firebase logout
firebase login
```

### "CORS errors after deployment"
If you see CORS errors in browser console, you may need to update `api_server.py`:

```python
from flask_cors import CORS

CORS(app, origins=[
    'https://dgtparser.web.app',
    'https://dgtparser.firebaseapp.com'
])
```

Then redeploy backend:
```bash
gcloud run deploy ayudaselectricas-api --source . --region europe-west1
```

---

## 📞 Support

**Documentation:**
- Deployment script: `/home/user/cae_calculator/deploy.sh`
- Complete guide: `DEPLOYMENT_COMPLETE_GUIDE.md`
- GitHub: https://github.com/travisedwarddayton-ui/dgt

**Consoles:**
- Firebase: https://console.firebase.google.com/project/dgtparser
- Google Cloud: https://console.cloud.google.com/run?project=dgtparser

---

## ✅ Deployment Checklist

- [ ] Google Cloud SDK installed (`gcloud --version`)
- [ ] Authenticated with Google (`gcloud auth login`)
- [ ] Project set to dgtparser
- [ ] APIs enabled (Run, Container Registry, Build)
- [ ] Backend deployed to Cloud Run
- [ ] Backend URL obtained
- [ ] Frontend files updated with backend URL
- [ ] Firebase CLI installed (`firebase --version`)
- [ ] Authenticated with Firebase (`firebase login`)
- [ ] Frontend deployed to Firebase Hosting
- [ ] Live site tested (https://dgtparser.web.app)

---

**Ready to deploy?** Run `./deploy.sh` or follow the manual steps above!
