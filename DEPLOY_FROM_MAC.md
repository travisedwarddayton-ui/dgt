# 🚀 Deploy ayudaselectricas.AI from Your Mac

## Quick Deploy Steps

### 1. Install Google Cloud SDK (Already Done ✅)
```bash
brew install --cask google-cloud-sdk
```

Add to your PATH in ~/.zshrc:
```bash
echo 'source "$(brew --prefix)/share/google-cloud-sdk/path.zsh.inc"' >> ~/.zshrc
echo 'source "$(brew --prefix)/share/google-cloud-sdk/completion.zsh.inc"' >> ~/.zshrc
source ~/.zshrc
```

Verify:
```bash
gcloud --version
```

### 2. Clone Repository & Navigate
```bash
cd ~/path/to/dgt  # You're already here based on the error
```

### 3. Run Deployment Script
```bash
chmod +x deploy.sh
./deploy.sh
```

**The script will:**
- ✅ Check prerequisites
- 🔐 Prompt for Google Cloud login (if needed)
- 🔐 Prompt for Firebase login (if needed)
- 🚀 Deploy backend to Cloud Run
- 🌐 Deploy frontend to Firebase Hosting
- 📊 Show you the live URLs

**Expected Time:** 10-15 minutes

---

## Alternative: Manual Deployment

If the automated script has issues, follow these steps:

### Step 1: Authenticate
```bash
# Google Cloud
gcloud auth login
gcloud config set project dgtparser

# Firebase
firebase login
```

### Step 2: Enable Required APIs
```bash
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### Step 3: Deploy Backend to Cloud Run
```bash
gcloud run deploy ayudaselectricas-api \
    --source . \
    --platform managed \
    --region europe-west1 \
    --allow-unauthenticated \
    --port 8080 \
    --memory 512Mi \
    --timeout 300s
```

**Save the backend URL shown after deployment!**

### Step 4: Update Frontend Configuration

Open these files and update the API_BASE constant:
- `static/index.html`
- `static/analytics_v2.html`
- `static/mobile.html`

Change:
```javascript
const API_BASE = window.location.origin + '/api';
```

To:
```javascript
const API_BASE = 'YOUR-BACKEND-URL/api';  // Use the Cloud Run URL from Step 3
```

### Step 5: Deploy Frontend to Firebase
```bash
firebase deploy --only hosting
```

---

## Live URLs After Deployment

**Frontend:**
- https://dgtparser.web.app
- https://dgtparser.firebaseapp.com

**Backend:**
- https://ayudaselectricas-api-xxxxx-ew.a.run.app (shown after Cloud Run deployment)

**Management:**
- Firebase Console: https://console.firebase.google.com/project/dgtparser
- Cloud Run Console: https://console.cloud.google.com/run?project=dgtparser
- GitHub: https://github.com/travisedwarddayton-ui/dgt

---

## Troubleshooting

### Issue: "gcloud: command not found"
**Solution:** Add gcloud to PATH (see Step 1 above)

### Issue: "firebase: command not found"
**Solution:**
```bash
npm install -g firebase-tools
# OR
curl -sL https://firebase.tools | bash
```

### Issue: Authentication Required
**Solution:** Run the auth commands:
```bash
gcloud auth login
firebase login
```

### Issue: API Not Enabled
**Solution:**
```bash
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

---

## Cost Estimate

**Monthly Cost:** ~$0 (Free Tier)
- Cloud Run: 2M requests/month free
- Firebase Hosting: 10 GB storage + 360 MB/day free
- MongoDB Atlas: Free tier (M0 cluster)

---

## What Gets Deployed

### Backend (Cloud Run)
- Python Flask API
- MongoDB Atlas connection
- TRA050/TRA010/TRA020 analysis
- PDF processing endpoints
- Health monitoring

### Frontend (Firebase Hosting)
- Responsive web interface
- 3-step workflow (Upload → Summary → Analytics)
- WhatsApp integration
- Interactive charts
- Geographic map with ITV stations

---

## Support

If you encounter issues:
1. Check deployment logs in Cloud Run console
2. Check browser console for frontend errors
3. Verify backend health: `curl YOUR-BACKEND-URL/api/health`
4. Check Firebase hosting status: `firebase hosting:channel:list`

---

**Status:** Ready to Deploy ✅  
**Last Updated:** February 5, 2026  
**Repository:** https://github.com/travisedwarddayton-ui/dgt
