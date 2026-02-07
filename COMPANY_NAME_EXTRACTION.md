# 🏢 Company Name Extraction - FIXED

**Date**: 2026-02-07  
**Status**: ✅ FIXED - Extracts company name from PDF  
**Commit**: d3bfbc0

---

## 🚨 Problem Identified

**Issue**: All uploads were going to "AyudasElectricas" folder because the company name was hardcoded in the frontend.

**Root Cause**:
```javascript
// ❌ OLD CODE (hardcoded)
company_name: 'AyudasElectricas'
```

**Result**: All PDF uploads from different companies (e.g., PETIT FORESTIER ESPAÑA SL) were stored under the same "AyudasElectricas" folder.

---

## ✅ Solution Implemented

### 1. **New Function: `extractCompanyName()`**

Added a new function to extract company name from PDF text using multiple patterns:

```javascript
function extractCompanyName(text) {
    const lines = text.split('\n');
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        
        // Pattern 1: "Filiación: COMPANY NAME"
        if (line.includes('Filiación:')) {
            const companyName = line.split('Filiación:')[1]?.trim();
            if (companyName && companyName.length > 3) {
                return companyName.split('Cotitulares')[0].trim();
            }
        }
        
        // Pattern 2: Line after "DATOS DEL TITULAR"
        if (line.includes('DATOS DEL TITULAR')) {
            if (i + 1 < lines.length) {
                const nextLine = lines[i + 1].trim();
                if (nextLine && nextLine.length > 3) {
                    return nextLine;
                }
            }
        }
        
        // Pattern 3: "Nombre:" or "Razón Social:"
        if (line.includes('Nombre:') || line.includes('Razón Social:')) {
            const companyName = line.split(/Nombre:|Razón Social:/)[1]?.trim();
            if (companyName && companyName.length > 3) {
                return companyName;
            }
        }
    }
    
    // Default fallback
    return 'AyudasElectricas';
}
```

### 2. **Extract Company Name During PDF Upload**

```javascript
// Extract company name (Filiación) from PDF text
const companyName = extractCompanyName(fullText);
console.log(`🏢 Extracted company name: ${companyName}`);

// Parse vehicle data from text
const vehicles = parseVehicleDataFromText(fullText);
```

### 3. **Store Company Name with PDF Data**

```javascript
// Store parsed data with company name
uploadedFilesData.push({
    name: file.name,
    size: (file.size / 1024).toFixed(2) + ' KB',
    data: {
        success: true,
        vehicles: vehicles,
        count: vehicles.length,
        companyName: companyName  // ← Store company name
    }
});
```

### 4. **Use Extracted Company Name in Uploads**

```javascript
// PDF Upload
body: JSON.stringify({
    company_name: companyName || 'AyudasElectricas',  // ← Use extracted name
    // ... other fields
})

// Evidence Upload
let companyName = 'AyudasElectricas';  // Default
if (uploadedFilesData.length > 0) {
    const latestPdf = uploadedFilesData[uploadedFilesData.length - 1];
    if (latestPdf.data && latestPdf.data.companyName) {
        companyName = latestPdf.data.companyName;
    }
}

body: JSON.stringify({
    company_name: companyName,  // ← Use extracted company name
    // ... other fields
})
```

---

## 📊 Expected Behavior

### **Before Fix** (Hardcoded):
```
gs://spain-dgt/
└── AyudasElectricas/
    ├── 1234ABC/ (PETIT FORESTIER ESPAÑA SL vehicle)
    ├── 5678DEF/ (Another company's vehicle)
    └── 9999XYZ/ (Yet another company's vehicle)
```
❌ All companies mixed in one folder!

### **After Fix** (Extracted):
```
gs://spain-dgt/
├── PETIT FORESTIER ESPAÑA SL/
│   ├── 1234ABC/
│   │   ├── TRA010/
│   │   ├── TRA020/
│   │   ├── TRA050/
│   │   └── evidence/
│   └── 5678DEF/
│       └── TRA050/
├── AyudasElectricas/
│   └── 9999XYZ/
│       └── TRA050/
└── OTRA EMPRESA SL/
    └── 1111AAA/
        └── TRA050/
```
✅ Each company has its own folder!

---

## 🧪 How to Test

### Test 1: Upload PDF from PETIT FORESTIER ESPAÑA SL

1. **Open app**: https://5060-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai
2. **Sign in** with your Google account
3. **Upload a DGT PDF** with "Filiación: PETIT FORESTIER ESPAÑA SL"
4. **Check console** - should see:
   ```
   🏢 Extracted company name: PETIT FORESTIER ESPAÑA SL
   ✅ PDF data saved to backend with user association
   ☁️ Cloud Storage: ENABLED
   📤 PDF uploaded to: PETIT FORESTIER ESPAÑA SL/1234ABC/TRA050/...
   ```

### Test 2: Verify in GCP Console

1. **Open GCP Console**: https://console.cloud.google.com/storage/browser/spain-dgt
2. **Check folder structure** - should see:
   ```
   📁 PETIT FORESTIER ESPAÑA SL/
      📁 1234ABC/
         📁 TRA050/
            📄 20260207_203500_vehicle.pdf
   ```

### Test 3: Multiple Companies

Upload PDFs from different companies and verify each creates its own folder:
- PETIT FORESTIER ESPAÑA SL → Own folder ✅
- AyudasElectricas → Own folder ✅
- TRANSPORTES GARCÍA SL → Own folder ✅

---

## 🔍 Console Logging

The frontend now logs company name extraction:

```javascript
console.log(`🏢 Extracted company name: ${companyName}`);
```

**Example Console Output**:
```
🏢 Extracted company name: PETIT FORESTIER ESPAÑA SL
📋 Parsed 1 vehicle entries, found 1 unique vehicle(s)
✅ PDF data saved to backend with user association
☁️ Cloud Storage: ENABLED
📤 PDF uploaded to: PETIT FORESTIER ESPAÑA SL/1234ABC/TRA050/20260207_203522_vehicle.pdf
```

---

## 📝 PDF Patterns Supported

### Pattern 1: "Filiación: COMPANY NAME"
```
Filiación: PETIT FORESTIER ESPAÑA SL
Cotitulares: ---
```
**Extracted**: `PETIT FORESTIER ESPAÑA SL`

### Pattern 2: Line after "DATOS DEL TITULAR"
```
DATOS DEL TITULAR
PETIT FORESTIER ESPAÑA SL
```
**Extracted**: `PETIT FORESTIER ESPAÑA SL`

### Pattern 3: "Nombre:" or "Razón Social:"
```
Nombre: PETIT FORESTIER ESPAÑA SL
```
**Extracted**: `PETIT FORESTIER ESPAÑA SL`

### Fallback: Default Company
If no pattern matches:
**Extracted**: `AyudasElectricas` (default)

---

## ⚠️ Important Notes

1. **Company Name Validation**: 
   - Must be at least 4 characters long
   - Removes "Cotitulares" suffix if present
   - Trims whitespace

2. **Evidence Uploads**:
   - Use company name from the most recently uploaded PDF
   - If no PDF uploaded yet, defaults to "AyudasElectricas"

3. **Spaces in Company Names**:
   - Fully supported (e.g., "PETIT FORESTIER ESPAÑA SL")
   - Google Cloud Storage handles spaces correctly in folder names

4. **Console Logging**:
   - Always logs extracted company name for debugging
   - Helps verify correct extraction during development

---

## 🚀 Production Impact

### Before Fix:
- ❌ All companies mixed in "AyudasElectricas" folder
- ❌ No way to distinguish between companies
- ❌ Difficult to manage multi-company data

### After Fix:
- ✅ Each company gets its own folder
- ✅ Clear company-based organization
- ✅ Easy to manage multi-company uploads
- ✅ Proper data segregation by company

---

## 🔗 Related Files

- **Frontend**: `/home/user/cae_calculator/static/index.html`
  - Added `extractCompanyName()` function (line ~2677)
  - Modified PDF upload handler (line ~2323)
  - Updated evidence upload (line ~2545)

- **Backend**: `/home/user/cae_calculator/api_server.py`
  - Already configured to use `company_name` parameter
  - Uploads to `gs://spain-dgt/{company_name}/{matricula}/{fisur}/`

- **Storage Service**: `/home/user/cae_calculator/storage_service.py`
  - `upload_document(company_name, matricula, fisur, ...)`
  - Validates FISUR types
  - Creates company folders automatically

---

## ✅ Verification Checklist

- [x] `extractCompanyName()` function implemented
- [x] Company name extracted during PDF upload
- [x] Company name stored in uploadedFilesData
- [x] Company name used in PDF upload request
- [x] Company name used in evidence upload request
- [x] Console logging added for debugging
- [x] Multiple PDF patterns supported
- [x] Default fallback implemented
- [x] Spaces in company names supported
- [x] Frontend restarted with new code
- [x] Changes committed to GitHub (d3bfbc0)

---

## 📦 Commit Details

**Commit**: d3bfbc0  
**Message**: "CRITICAL: Extract company name from PDF Filiación field - create separate bucket folders per company"  
**Files Changed**: 1 (static/index.html)  
**Lines Changed**: +59, -4

---

## 🎯 Next Steps

1. ✅ **Code deployed** to development environment
2. ⏭️ **Test with real PDF** from PETIT FORESTIER ESPAÑA SL
3. ⏭️ **Verify folder creation** in GCP Console
4. ⏭️ **Test multiple companies** to confirm separate folders
5. ⏭️ **Deploy to production** once verified

---

**Status**: ✅ READY FOR TESTING

Upload a PDF from PETIT FORESTIER ESPAÑA SL and verify it creates a separate company folder in the bucket! 🚀
