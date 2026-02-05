# 🔍 Analytics Panel Issue - Diagnostic Report

## ✅ **GOOD NEWS: No Firebase Issue!**

**MongoDB is working perfectly!** Data is stored in MongoDB Atlas as originally designed.

---

## 📊 **Database Status: HEALTHY**

### **MongoDB Atlas Data:**
```
tra050_analysis: 13 documents ✅
tra010_analysis: 7 documents ✅
tra020_analysis: 7 documents ✅
vehicles: 13 documents ✅
Total sessions: 2 ✅
```

### **Sample Session Data:**
```
Session ID: session_1770235407685_onuci
Vehicles: 11 ✅
TRA050: 11 ✅
TRA010: 5 ✅
TRA020: 5 ✅
```

---

## ✅ **API Endpoints: WORKING**

### **Test Results:**

#### 1. Combined Summary API
```bash
curl -H "X-Session-ID: session_1770235407685_onuci" \
  http://localhost:5000/api/combined-summary
```

**Response:**
```json
{
  "success": true,
  "summary": {
    "total_vehicles": 11,
    "tra050": {
      "eligible": 9,
      "total_cae_eur": 392926.94,
      "total_kwh_savings": 314341.55
    },
    "tra010": {
      "eligible": 3,
      "total_cae_eur": 3440.28
    },
    "tra020": {
      "eligible": 3,
      "total_cae_eur": 9556.35
    }
  }
}
```

#### 2. Analytics API
```bash
curl "http://localhost:5000/api/analytics?session_id=session_1770235407685_onuci"
```

**Response:**
```json
{
  "analytics": {
    "overview": {
      "total_vehicles": 11,
      "total_eligible": 15,
      "total_cae_eur": 405923.57,
      "total_kwh_savings": 338805.8,
      "eligibility_rate": 136.4
    },
    "by_category": [...],
    "top_performers": [...]
  }
}
```

**✅ Both APIs returning correct data from MongoDB!**

---

## 🔍 **Frontend Architecture**

### **File Structure:**
```
static/index.html
├── Defines: API_BASE = window.location.origin + '/api'
├── Defines: SESSION_ID (from localStorage)
├── Loads: analytics_v2_loader_dgt_fixed.js
└── Calls: loadAnalyticsV2()

static/analytics_v2_loader_dgt_fixed.js
├── Uses: API_BASE (from index.html global scope)
├── Uses: SESSION_ID (from index.html global scope)
├── Fetches: ${API_BASE}/analytics?session_id=${SESSION_ID}
└── Renders: Charts, KPIs, Map
```

---

## ⚠️ **Likely Issues**

### **Issue 1: CORS Configuration**
If deployed to Cloud Run without proper CORS, the frontend won't be able to fetch from the backend.

**Check if:**
- Frontend URL: `https://dgtparser.web.app`
- Backend URL: `https://ayudaselectricas-api-xxxxx-ew.a.run.app`
- CORS needs to allow Firebase domains

### **Issue 2: Session ID Mismatch**
The frontend might be using a different session_id than what's in MongoDB.

**Check:**
```javascript
// In browser console:
localStorage.getItem('session_id')
// Should match one of: session_1770235407685_onuci
```

### **Issue 3: API_BASE Configuration**
After deployment, `API_BASE` needs to point to Cloud Run backend.

**Current (Local):**
```javascript
const API_BASE = window.location.origin + '/api';
// Result: http://localhost:5000/api ✅
```

**After Deployment:**
```javascript
const API_BASE = 'https://ayudaselectricas-api-xxxxx-ew.a.run.app/api';
// Must be updated by deploy.sh
```

### **Issue 4: JavaScript Loading Order**
If `analytics_v2_loader_dgt_fixed.js` loads before `API_BASE` is defined, it will fail.

**Check:**
```html
<!-- index.html -->
<script>
    const API_BASE = window.location.origin + '/api'; // Line 879
</script>
<script src="/static/analytics_v2_loader_dgt_fixed.js" defer></script> <!-- Line 16 -->
```

**Problem:** Script tag at line 16, but API_BASE defined at line 879!

---

## 🔧 **Root Cause: Script Loading Order**

### **The Problem:**

```html
Line 16:  <script src="/static/analytics_v2_loader_dgt_fixed.js" defer></script>
...
Line 879: const API_BASE = window.location.origin + '/api';
```

**The analytics script is loaded BEFORE API_BASE is defined!**

When `analytics_v2_loader_dgt_fixed.js` tries to use `API_BASE`, it's `undefined`.

---

## ✅ **Solution: Fix Script Loading Order**

### **Option 1: Define API_BASE Earlier**

Move the API_BASE definition to the `<head>` section before any scripts:

```html
<head>
    <script>
        // Define API_BASE early
        const API_BASE = window.location.origin + '/api';
        
        // Define SESSION_ID early
        let SESSION_ID = localStorage.getItem('session_id');
        if (!SESSION_ID) {
            SESSION_ID = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
            localStorage.setItem('session_id', SESSION_ID);
        }
    </script>
    
    <!-- Now load analytics script -->
    <script src="/static/analytics_v2_loader_dgt_fixed.js" defer></script>
</head>
```

### **Option 2: Use DOMContentLoaded**

In `analytics_v2_loader_dgt_fixed.js`, wait for API_BASE to be defined:

```javascript
// At the start of analytics_v2_loader_dgt_fixed.js
function waitForGlobals() {
    return new Promise((resolve) => {
        if (window.API_BASE && window.SESSION_ID) {
            resolve();
        } else {
            setTimeout(() => waitForGlobals().then(resolve), 100);
        }
    });
}

async function loadAnalyticsV2() {
    await waitForGlobals();
    // ... rest of the code
}
```

---

## 🎯 **Recommended Fix**

**Move API_BASE and SESSION_ID definitions to `<head>` section:**

This ensures they're available before any other scripts load.

---

## 📊 **Firebase Note**

**Firebase was introduced ONLY for hosting** (frontend deployment), not for data storage.

- ✅ **Data Storage:** MongoDB Atlas (unchanged)
- ✅ **Backend API:** Cloud Run (Python Flask)
- ✅ **Frontend Hosting:** Firebase Hosting (static files only)

**No data goes to Firebase!** All data stays in MongoDB.

---

## 🧪 **Quick Test**

### **In Browser Console:**

```javascript
// Check if API_BASE is defined
console.log('API_BASE:', window.API_BASE);

// Check if SESSION_ID is defined
console.log('SESSION_ID:', window.SESSION_ID);

// Manually fetch analytics
fetch(`${API_BASE}/analytics?session_id=${SESSION_ID}`)
    .then(r => r.json())
    .then(d => console.log('Analytics:', d));
```

If `API_BASE` or `SESSION_ID` is `undefined`, that's the issue!

---

## 🔧 **Next Steps**

1. ✅ Fix script loading order (move API_BASE to `<head>`)
2. ✅ Test locally first
3. ✅ Commit and push to GitHub
4. ✅ Deploy with fixed `deploy.sh`
5. ✅ Test analytics panel on live site

---

**Status:** Issue identified - Script loading order problem  
**MongoDB:** Working perfectly ✅  
**Firebase:** Only used for hosting, not data ✅  
**Fix:** Move API_BASE definition before analytics script
