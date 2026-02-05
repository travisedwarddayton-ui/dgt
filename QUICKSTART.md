# 🚀 Quick Deployment Guide

## Deploy in 3 Steps

### 1. Clone the Repository
```bash
git clone https://github.com/travisedwarddayton-ui/dgt.git
cd dgt
```

### 2. Run Deployment Script
```bash
chmod +x deploy.sh
./deploy.sh
```

### 3. Access Your Live App
- **Frontend:** https://dgtparser.web.app
- **Backend:** https://ayudaselectricas-api-xxxxx-ew.a.run.app (shown after deployment)

---

## Prerequisites

### Install Google Cloud SDK (Mac)
```bash
brew install --cask google-cloud-sdk

# Add to PATH
echo 'source "$(brew --prefix)/share/google-cloud-sdk/path.zsh.inc"' >> ~/.zshrc
source ~/.zshrc

# Verify
gcloud --version
```

### Install Firebase CLI
```bash
npm install -g firebase-tools

# Verify
firebase --version
```

---

## What the Script Does

1. ✅ Verifies you're in the correct directory
2. ✅ Checks prerequisites (gcloud, firebase)
3. 🔐 Prompts for authentication (if needed)
4. 🛠️ Enables required Google Cloud APIs
5. 🚀 Deploys backend to Cloud Run (~5-10 min)
6. 🧪 Tests backend health
7. 📝 Updates frontend with backend URL
8. 🔥 Deploys frontend to Firebase (~2-3 min)
9. 📊 Shows live URLs

**Total Time:** 10-15 minutes

---

## Manual Deployment (Alternative)

If the script fails, deploy manually:

### Step 1: Authenticate
```bash
gcloud auth login
gcloud config set project dgtparser
firebase login
```

### Step 2: Deploy Backend
```bash
gcloud run deploy ayudaselectricas-api \
    --source . \
    --platform managed \
    --region europe-west1 \
    --allow-unauthenticated \
    --port 8080 \
    --memory 512Mi
```

**Copy the backend URL shown!**

### Step 3: Update Frontend Files

Edit these files and replace `window.location.origin + '/api'` with your backend URL:
- `static/index.html`
- `static/analytics_v2.html`
- `static/mobile.html`

### Step 4: Deploy Frontend
```bash
firebase deploy --only hosting --project dgtparser
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `gcloud: command not found` | Install: `brew install --cask google-cloud-sdk` |
| `firebase: command not found` | Install: `npm install -g firebase-tools` |
| `Please run from project root` | `cd` to the directory containing `api_server.py` |
| Authentication error | Run: `gcloud auth login` and `firebase login` |
| Build fails | Check `Dockerfile` and `requirements.txt` exist |

---

## Cost

**Free Tier - $0/month**
- Cloud Run: 2M requests/month free
- Firebase Hosting: 10 GB storage + 360 MB/day free
- MongoDB Atlas: 512 MB storage free

---

## Support

- **Documentation:** See `DEPLOYMENT_COMPLETE_GUIDE.md`
- **GitHub:** https://github.com/travisedwarddayton-ui/dgt
- **Firebase Console:** https://console.firebase.google.com/project/dgtparser
- **Cloud Run Console:** https://console.cloud.google.com/run?project=dgtparser

---

**Status:** ✅ Ready to Deploy  
**Last Updated:** February 5, 2026
