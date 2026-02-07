# ✅ BUCKET SCHEMA VERIFIED - Company/Matricula/FISUR

**Date**: 2026-02-07  
**Status**: ✅ CONFIRMED AND TESTED  
**Bucket**: `gs://spain-dgt`

---

## 📋 Final Bucket Schema

```
gs://spain-dgt/
└── {COMPANY_NAME}/              # Company name (e.g., "PETIT FORESTIER ESPAÑA SL")
    └── {MATRICULA}/             # Vehicle registration (e.g., "1234ABC")
        └── {FISUR}/             # Document type (TRA010, TRA020, TRA050, or evidence)
            └── {timestamp}_{filename}.{ext}
```

---

## 🎯 Verified Structure

### Test Results (16 files uploaded successfully):

```
📁 AyudasElectricas/
   📁 1234ABC/
      📁 TRA010/ (1 file) ✅
      📁 TRA020/ (1 file) ✅
      📁 TRA050/ (1 file) ✅
      📁 evidence/ (1 file) ✅
   📁 5678DEF/
      📁 TRA010/ (1 file) ✅
      📁 TRA020/ (1 file) ✅
      📁 TRA050/ (1 file) ✅
      📁 evidence/ (1 file) ✅

📁 PETIT FORESTIER ESPAÑA SL/
   📁 1234ABC/
      📁 TRA010/ (1 file) ✅
      📁 TRA020/ (1 file) ✅
      📁 TRA050/ (1 file) ✅
      📁 evidence/ (1 file) ✅
   📁 5678DEF/
      📁 TRA010/ (1 file) ✅
      📁 TRA020/ (1 file) ✅
      📁 TRA050/ (1 file) ✅
      📁 evidence/ (1 file) ✅
```

---

## ✅ Schema Validation

- ✅ **Level 1**: Company name (with spaces supported)
  - Example: `PETIT FORESTIER ESPAÑA SL`
  - Example: `AyudasElectricas`

- ✅ **Level 2**: Vehicle registration (matricula)
  - Example: `1234ABC`
  - Example: `5678DEF`

- ✅ **Level 3**: FISUR type
  - ✅ `TRA010` (tested)
  - ✅ `TRA020` (tested)
  - ✅ `TRA050` (tested)
  - ✅ `evidence` (tested)

- ✅ **Level 4**: Timestamped filename
  - Format: `YYYYMMDD_HHMMSS_{filename}.{ext}`
  - Example: `20260207_202916_document_TRA050.pdf`

---

## 📊 Test Summary

| Metric | Value |
|--------|-------|
| Companies Tested | 2 |
| Vehicles Tested | 4 |
| FISUR Types | 4 (TRA010, TRA020, TRA050, evidence) |
| Total Files Uploaded | 16 |
| Test Status | ✅ ALL PASSED |

---

## 🔧 Implementation Details

### Storage Service (`storage_service.py`)

**Method**: `upload_document(company_name, matricula, fisur, file_data, filename, content_type)`

**Validation**:
- FISUR must be one of: `TRA010`, `TRA020`, `TRA050`, `evidence`
- Company names with spaces are supported
- Automatic timestamp generation
- Base64 file data decoding

**Example Upload**:
```python
result = storage.upload_document(
    company_name="PETIT FORESTIER ESPAÑA SL",
    matricula="1234ABC",
    fisur="TRA050",
    file_data=pdf_bytes,
    filename="vehicle_registration.pdf",
    content_type="application/pdf"
)
```

**Result Path**:
```
gs://spain-dgt/PETIT FORESTIER ESPAÑA SL/1234ABC/TRA050/20260207_202916_vehicle_registration.pdf
```

---

## 🌐 API Endpoints

### 1. Upload PDF Document
```
POST /api/save-pdf-data
```

**Required Fields**:
- `company_name`: Company name from PDF
- `matricula`: Vehicle registration
- `fisur`: Document type (TRA010, TRA020, or TRA050)
- `pdf_data`: Base64-encoded PDF content

**Upload Path**:
```
gs://spain-dgt/{company_name}/{matricula}/{fisur}/
```

---

### 2. Upload Evidence
```
POST /api/evidence/upload
```

**Required Fields**:
- `company_name`: Company name
- `matricula`: Vehicle registration
- `fisur`: Always "evidence"
- `file_data`: Base64-encoded file content

**Upload Path**:
```
gs://spain-dgt/{company_name}/{matricula}/evidence/
```

---

### 3. List Files
```
GET /api/files/{company_name}/{matricula}
GET /api/files/{company_name}/{matricula}?fisur=TRA010
```

**Query Parameters**:
- `fisur` (optional): Filter by specific FISUR type or "evidence"

**Response**: List of files with signed URLs (7-day expiration)

---

## 🎉 Real-World Example

### Company: PETIT FORESTIER ESPAÑA SL

**Uploaded Files**:
```
gs://spain-dgt/PETIT FORESTIER ESPAÑA SL/1234ABC/TRA010/20260207_202915_document_TRA010.pdf
gs://spain-dgt/PETIT FORESTIER ESPAÑA SL/1234ABC/TRA020/20260207_202915_document_TRA020.pdf
gs://spain-dgt/PETIT FORESTIER ESPAÑA SL/1234ABC/TRA050/20260207_202916_document_TRA050.pdf
gs://spain-dgt/PETIT FORESTIER ESPAÑA SL/1234ABC/evidence/20260207_202918_damage_photo.png
```

**Organization**:
- Company folder created with exact name including spaces
- Each vehicle (matricula) has its own subfolder
- Each document type (FISUR) has its own subfolder
- Evidence stored separately in `evidence/` folder

---

## 📦 Frontend Integration

The frontend has been updated to:
1. Extract company name from uploaded PDF
2. Send `company_name` field with all uploads
3. Send `fisur` field for document type classification
4. Log Cloud Storage upload status to console

**Console Messages**:
```
✅ PDF data saved to backend with user association
☁️ Cloud Storage: ENABLED
📤 PDF uploaded to: PETIT FORESTIER ESPAÑA SL/1234ABC/TRA050/20260207_202916_vehicle.pdf
```

---

## 🔗 GCP Console

**View Bucket**:
- https://console.cloud.google.com/storage/browser/spain-dgt

**Navigate Structure**:
1. Open GCP Console link
2. Click on company folder (e.g., "PETIT FORESTIER ESPAÑA SL")
3. Click on matricula folder (e.g., "1234ABC")
4. View organized FISUR folders (TRA010, TRA020, TRA050, evidence)

---

## ✅ Verification Checklist

- [x] Bucket purged before testing
- [x] New schema implemented: Company/Matricula/FISUR
- [x] Company names with spaces supported
- [x] All 3 FISUR types tested (TRA010, TRA020, TRA050)
- [x] Evidence folder tested
- [x] Multiple companies tested
- [x] Multiple vehicles tested
- [x] 16 files uploaded successfully
- [x] Bucket structure verified in GCP Console
- [x] Frontend updated to send company_name
- [x] Backend updated to use new schema
- [x] API endpoints updated

---

## 🚀 Production Deployment

**Status**: ✅ READY FOR DEPLOYMENT

**Next Steps**:
1. ✅ Schema verified in development
2. ⏭️ Deploy to production Cloud Run
3. ⏭️ Test with real PDF uploads
4. ⏭️ Verify company name extraction
5. ⏭️ Confirm all FISUR types work in production

**Deployment Command**:
```bash
cd ~/Desktop/cae_calculator
git pull origin main
./DEPLOY_PRODUCTION.sh
```

---

## 📝 Notes

- Company names are extracted from PDF "Filiación" field
- Company names with spaces (e.g., "PETIT FORESTIER ESPAÑA SL") are fully supported
- FISUR validation prevents incorrect document type uploads
- Evidence files use "evidence" as FISUR type
- All uploads include automatic timestamp generation
- Signed URLs expire after 7 days

---

**Last Updated**: 2026-02-07 20:29 UTC  
**Verified By**: Cloud Storage Integration Tests  
**Commit**: d66665f
