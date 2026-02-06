# 🚀 PRODUCTION DEPLOYMENT - Cloud Storage Integrated

## ✅ What's Ready

### Backend Code (Commit: 1e515a2)
- ✅ Cloud Storage service integrated (`storage_service.py`)
- ✅ API endpoints updated with Cloud Storage support
- ✅ Service account configured: `/opt/flutter/studio-service-account.json`
- ✅ Dependencies updated: `google-cloud-storage==3.4.1`
- ✅ Folder structure: `{Filiación}/{Session}/{Matricula}/dgt|evidence/`

### Frontend Code (Commit: 56ed283)
- ✅ API_BASE points to production Cloud Run backend
- ✅ Custom domain: https://ayudaselectricas.ai configured

### Development Status
- ✅ Backend running with Cloud Storage enabled
- ✅ MongoDB connected to cae_spain
- ✅ Health check: HEALTHY
- ✅ All services operational

## 📋 Production Deployment Steps

### 1. Update Dockerfile (Required)

Add service account and environment variable to Dockerfile:

```dockerfile
# Add before CMD instruction
COPY studio-service-account.json /opt/service-accounts/studio-service-account.json
ENV GOOGLE_APPLICATION_CREDENTIALS=/opt/service-accounts/studio-service-account.json
```

### 2. Deploy Backend to Cloud Run

```bash
# Navigate to project
cd ~/Desktop/cae_calculator

# Pull latest code
git pull origin main

# Ensure service account is in project directory
cp /path/to/studio-service-account.json .

# Build and deploy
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

### 3. Verify Backend Deployment

```bash
# Check health
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health

# Expected response:
{
  "database": "cae_spain",
  "mongodb": "connected",
  "status": "healthy",
  "timestamp": "2026-02-06T..."
}
```

### 4. Update Frontend (Required)

Frontend needs to send `filiacion` and `session_id` in upload requests.

#### Update PDF Upload (static/index.html)

Find the `savePdfDataToBackend()` function and update:

```javascript
async function savePdfDataToBackend(vehicles, filename, filesize, pdfBase64) {
    try {
        // ... existing code ...
        
        const response = await fetch(`${API_BASE}/save-pdf-data`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: currentUser.uid,
                email: currentUser.email,
                display_name: currentUser.displayName,
                photo_url: currentUser.photoURL,
                is_authenticated: true,
                vehicles: vehicles,
                filename: filename,
                filesize: filesize,
                pdf_data: pdfBase64,              // ← Already exists
                filiacion: 'TRA050',              // ← ADD THIS
                session_id: SESSION_ID            // ← ADD THIS
            })
        });
        
        const result = await response.json();
        
        // Log Cloud Storage status
        if (result.cloud_storage_enabled) {
            console.log('✅ PDF uploaded to Cloud Storage');
            console.log('   URLs:', result.cloud_storage_urls);
        }
        
        // ... rest of existing code ...
    } catch (error) {
        console.error('Error saving PDF data:', error);
    }
}
```

#### Update Evidence Upload (static/index.html)

Find the evidence upload function and update:

```javascript
async function uploadEvidenceToBackend(file, matricula, documentId, analysis) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = async function(e) {
            try {
                const response = await fetch(`${API_BASE}/evidence/upload`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        session_id: SESSION_ID,
                        user_id: currentUser ? currentUser.uid : null,
                        user_email: currentUser ? currentUser.email : null,
                        matricula: matricula,
                        filiacion: 'TRA050',              // ← ADD THIS
                        filename: file.name,
                        file_type: file.type,
                        file_data: e.target.result,
                        document_id: documentId,
                        timestamp: new Date().toISOString(),
                        analysis: analysis
                    })
                });
                
                const result = await response.json();
                
                // Log Cloud Storage status
                if (result.cloud_storage_enabled) {
                    console.log('✅ Evidence uploaded to Cloud Storage');
                    console.log('   Path:', result.cloud_storage_path);
                }
                
                resolve(result);
            } catch (error) {
                console.error('Evidence upload error:', error);
                reject(error);
            }
        };
        reader.readAsDataURL(file);
    });
}
```

### 5. Deploy Frontend to Firebase

```bash
# Navigate to project
cd ~/Desktop/cae_calculator

# Make frontend changes
# (Add filiacion and session_id to upload functions as shown above)

# Commit changes
git add static/index.html
git commit -m "Frontend: Add filiacion and session_id to Cloud Storage uploads"
git push origin main

# Deploy to Firebase Hosting
firebase deploy --only hosting --project=dgtparser
```

### 6. Test Production End-to-End

#### Test 1: Backend Health
```bash
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
```
Expected: `{"status":"healthy","mongodb":"connected"}`

#### Test 2: Frontend Load
Open https://ayudaselectricas.ai in browser and check console:
```
✅ Global variables initialized
   API_BASE: 'https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api'
   SESSION_ID: '...'
```

#### Test 3: PDF Upload
1. Sign in with Google
2. Upload a vehicle PDF
3. Check browser console for:
   ```
   ✅ PDF uploaded to Cloud Storage
      URLs: ["gs://spain-dgt/TRA050/.../dgt/...pdf"]
   ```

#### Test 4: Evidence Upload
1. Add supporting evidence (photo)
2. Check browser console for:
   ```
   ✅ Evidence uploaded to Cloud Storage
      Path: gs://spain-dgt/TRA050/.../evidence/...jpg
   ```

#### Test 5: List Files
```bash
# Replace with actual values from upload
curl "https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/files/TRA050/SESSION_ID/MATRICULA"
```

Expected response:
```json
{
  "success": true,
  "files": {
    "dgt": [...],
    "evidence": [...]
  },
  "cloud_storage_enabled": true
}
```

## 🔍 Troubleshooting

### Backend Shows "Cloud Storage not enabled"

**Check 1**: Service account file in container
```bash
# In Cloud Run logs
ls -la /opt/service-accounts/studio-service-account.json
```

**Check 2**: Environment variable set
```bash
# Check Cloud Run configuration
gcloud run services describe ayudaselectricas-api \
  --region europe-west1 \
  --project dgtparser \
  --format="value(spec.template.spec.containers[0].env)"
```

**Fix**: Rebuild and redeploy with service account

### Frontend Upload Fails

**Check 1**: Browser console errors
- Open DevTools → Console
- Look for network errors or CORS issues

**Check 2**: Verify API_BASE
```javascript
console.log('API_BASE:', API_BASE);
// Should be: https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api
```

**Check 3**: Verify request payload
```javascript
// Before fetch, log the request
console.log('Upload payload:', {
  filiacion: 'TRA050',
  session_id: SESSION_ID,
  // ... other fields
});
```

### Files Not Appearing in Cloud Storage

**Check 1**: Verify upload success
- Check backend logs in Cloud Run
- Look for "📤 PDF uploaded to Cloud Storage: gs://..."

**Check 2**: Check bucket directly
```bash
# List files in bucket
gsutil ls -r gs://spain-dgt/TRA050/
```

**Check 3**: Check MongoDB records
- Verify `cloud_storage_path` field is populated
- Check `cloud_storage_enabled` is `true`

## 📊 Monitoring

### Cloud Run Logs
```bash
# View recent logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=ayudaselectricas-api" \
  --project=dgtparser \
  --limit=50 \
  --format="table(timestamp,jsonPayload.message,severity)"
```

### Cloud Storage Usage
```bash
# Check bucket size
gsutil du -sh gs://spain-dgt

# Count files
gsutil ls -r gs://spain-dgt/ | wc -l
```

### Application Logs
1. Open Cloud Run console: https://console.cloud.google.com/run
2. Select `ayudaselectricas-api`
3. Click "LOGS" tab
4. Filter for "Cloud Storage" messages

## 🎯 Success Criteria

✅ **Backend Deployment**
- Cloud Run service is running
- Health check returns 200 OK
- MongoDB connected
- Cloud Storage initialized message in logs

✅ **Frontend Deployment**
- Firebase Hosting updated
- API_BASE points to Cloud Run
- No console errors on page load

✅ **End-to-End Flow**
- User can sign in with Google
- PDF upload completes successfully
- Browser console shows Cloud Storage upload
- Evidence upload works
- Files are accessible via signed URLs

✅ **Cloud Storage**
- Files appear in `gs://spain-dgt/TRA050/.../` structure
- MongoDB contains `cloud_storage_path` references
- Signed URLs work for file access

## 📝 Current Status

### Development Environment ✅
- Backend: Running with Cloud Storage
- Frontend: Running on port 5060
- MongoDB: Connected
- Cloud Storage: Initialized (gs://spain-dgt)
- Latest Commit: 1e515a2

### Production Environment ⏳
- Backend: Needs redeploy with Cloud Storage (commit 1e515a2)
- Frontend: Needs update for filiacion/session_id fields
- Cloud Storage: Service account ready (studio-service-account.json)

## 🚀 Quick Deploy Commands

```bash
# 1. Pull latest code
cd ~/Desktop/cae_calculator
git pull origin main

# 2. Update frontend (add filiacion/session_id)
# Edit static/index.html as shown in Section 4

# 3. Deploy everything
./DEPLOY_PRODUCTION.sh

# 4. Test
curl https://ayudaselectricas-api-ny52or4cvq-ew.a.run.app/api/health
open https://ayudaselectricas.ai
```

## 📚 Documentation

- **Complete Integration Guide**: `CLOUD_STORAGE_INTEGRATION_COMPLETE.md`
- **API Endpoints**: See integration guide for detailed API documentation
- **Frontend Examples**: See Section 4 above
- **Troubleshooting**: See Section above

## 🎉 Summary

**What's Been Done**:
- ✅ Cloud Storage service integrated
- ✅ Backend endpoints updated
- ✅ Folder structure: Filiación/Session/Matricula
- ✅ MongoDB stores metadata only
- ✅ Automatic signed URL generation
- ✅ Complete documentation created
- ✅ Code committed and pushed (1e515a2)

**What's Needed**:
- ⏳ Deploy backend to Cloud Run
- ⏳ Update frontend with filiacion/session_id
- ⏳ Deploy frontend to Firebase
- ⏳ Test end-to-end flow

**Estimated Time**: 15-20 minutes

---

**Ready to deploy!** 🚀
