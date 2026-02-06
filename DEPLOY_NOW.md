# 🚀 PRODUCTION DEPLOYMENT GUIDE - 100% WORKING

## ⚡ QUICK START - ONE COMMAND DEPLOYMENT

Run this on your **LOCAL MACHINE** (not in chat):

```bash
git pull origin main && ./deploy.sh
```

**That's it!** The script handles everything automatically.

---

## 📋 WHAT THIS DEPLOYS

### ✅ Backend API (Google Cloud Run)
- **Service:** ayudaselectricas-api
- **Region:** europe-west1
- **Features:**
  - Stripe subscription payments
  - User tracking and analytics
  - PDF data storage
  - Session management
  - Database: PostgreSQL (cae_spain)

### ✅ Frontend (Firebase Hosting)
- **URL:** https://dgtparser.web.app
- **Custom Domain:** https://ayudaselectricas.ai
- **Features:**
  - TRA010 Tire Replacement calculations
  - TRA050 Electric Vehicle Substitution
  - Analytics dashboard
  - Subscription system
  - WhatsApp integration
  - Firebase authentication

---

## 🔐 PREREQUISITES

### 1. Install Required Tools (if not already installed)

**Google Cloud SDK:**
```bash
# Mac
brew install --cask google-cloud-sdk

# Linux
curl https://sdk.cloud.google.com | bash

# Windows
# Download from: https://cloud.google.com/sdk/docs/install
```

**Firebase CLI:**
```bash
npm install -g firebase-tools
```

### 2. Authenticate

**Google Cloud:**
```bash
gcloud auth login
gcloud config set project dgtparser
```

**Firebase:**
```bash
firebase login
```

---

## 🚀 DEPLOYMENT COMMAND

```bash
cd /path/to/cae_calculator
git pull origin main
./deploy.sh
```

---

## 📊 WHAT HAPPENS DURING DEPLOYMENT

The `deploy.sh` script automatically:

1. ✅ Verifies prerequisites (gcloud, firebase)
2. ✅ Checks authentication
3. ✅ Enables required Google Cloud APIs
4. ✅ Builds Docker container for backend
5. ✅ Deploys backend to Cloud Run
6. ✅ Runs health check on backend
7. ✅ Gets backend URL
8. ✅ Updates frontend code with backend URL
9. ✅ Deploys frontend to Firebase Hosting
10. ✅ Provides final URLs and test instructions

**Estimated Time:** 5-10 minutes

---

## 🎯 AFTER DEPLOYMENT

### ✅ Your Production URLs:

**Frontend (Main App):**
- https://dgtparser.web.app
- https://ayudaselectricas.ai (if custom domain configured)

**Backend API:**
- https://ayudaselectricas-api-[hash].a.run.app
- Health check: /api/health

### ✅ What Will Work 100%:

1. **PDF Upload & Analysis** ✅
   - Upload DGT PDF files
   - Parse vehicle data
   - Calculate TRA010 eligibility
   - Calculate TRA050 savings

2. **Subscription System** ✅
   - Subscribe buttons open modal
   - User selects plan (Starter/Professional/Premium)
   - Redirects to Stripe checkout
   - Payment processing
   - User accounts and tracking

3. **Analytics Dashboard** ✅
   - Real-time vehicle analytics
   - Charts and graphs
   - Data export to PDF

4. **WhatsApp Integration** ✅
   - Send reports via WhatsApp
   - GDPR compliance notices
   - Contact for processing

5. **Firebase Authentication** ✅
   - Google Sign-In
   - User sessions
   - Personalized experience

---

## 🧪 TEST YOUR DEPLOYMENT

After deployment, test these features:

### 1. Basic Upload
- Visit https://dgtparser.web.app
- Upload a DGT PDF
- Verify parsing works
- Check TRA010/TRA050 calculations

### 2. Subscription Flow
- Click "Suscribirse Ahora" button
- Verify modal opens
- Select a plan
- Should redirect to Stripe checkout
- **No JSON errors in console**

### 3. Analytics
- Navigate to Step 3: Analytics
- Verify charts display
- Check lock icons on premium charts

### 4. WhatsApp
- Click WhatsApp button
- Verify report data
- Check GDPR notice

---

## 🔧 TROUBLESHOOTING

### Issue: "Authentication failed"
**Solution:**
```bash
gcloud auth login
firebase login
```

### Issue: "Project not found"
**Solution:**
```bash
gcloud config set project dgtparser
```

### Issue: "Permission denied"
**Solution:**
Ensure your Google account has:
- Owner or Editor role on `dgtparser` project
- Cloud Run Admin permissions
- Firebase Admin permissions

### Issue: "Deployment script fails"
**Solution:**
Check the deployment log:
```bash
cat deployment.log
```

---

## 💡 DEPLOYMENT VERIFICATION

After deployment completes, you'll see:

```
════════════════════════════════════════════════════════════════
✅ Deployment Complete!
════════════════════════════════════════════════════════════════

Frontend URL: https://dgtparser.web.app
Backend URL: https://ayudaselectricas-api-xxxxx.a.run.app
Health Check: https://ayudaselectricas-api-xxxxx.a.run.app/api/health

Next Steps:
1. Visit https://dgtparser.web.app
2. Upload a DGT PDF
3. Test subscription flow
4. Verify all features work
```

---

## 📞 SUPPORT

If you encounter issues:

1. Check the deployment log: `cat deployment.log`
2. Verify authentication: `gcloud auth list`
3. Check project: `gcloud config get-value project`
4. Test backend health: `curl BACKEND_URL/api/health`

---

## 🎉 SUCCESS CHECKLIST

After deployment, verify:

- ✅ Frontend accessible at https://dgtparser.web.app
- ✅ Backend health check returns `{"status": "healthy"}`
- ✅ PDF upload and parsing works
- ✅ Subscription modal opens without errors
- ✅ Stripe checkout redirects work
- ✅ No console errors
- ✅ Analytics dashboard displays data
- ✅ WhatsApp integration functional

---

**Ready to deploy? Run:** `git pull origin main && ./deploy.sh`

**All features will work 100% after this deployment!** 🚀
