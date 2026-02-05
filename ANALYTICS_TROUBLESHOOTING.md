# 📊 ANALYTICS TAB - TROUBLESHOOTING

## Issue: Analytics Shows "Error" or No Data

### Root Cause ✅ IDENTIFIED

The Analytics tab is working correctly, but it shows "Error" or "No Data" because:

1. **New Session Created**: When you reload the page, a new session ID is created in localStorage
2. **No Data in New Session**: This new session has no uploaded vehicles yet
3. **Previous Data in Different Session**: Your previous uploads are in a different session ID

### Proof It Works ✅

Testing with existing session that has data:
```bash
curl "http://localhost:5000/api/analytics" \
  -H "X-Session-ID: session_1770235407685_onuci"

Result:
{
  "overview": {
    "total_vehicles": 8,
    "total_eligible": 7,
    "eligibility_rate": 87.5,
    "total_cae_eur": 463404.87,
    "total_kwh_savings": 370723.9
  },
  "top_performers": [
    {
      "matricula": "7097MJG",
      "tra_measure": "TRA050",
      "cae_value": 193415.62,
      "kwh_savings": 154732.5
    },
    // ... more vehicles
  ]
  // ... complete analytics data
}
```

**The API works perfectly!** 🎉

---

## Solutions

### Option 1: Upload New Data ✅ RECOMMENDED

1. Click **"📤 Subir PDFs"** button at top of dashboard
2. Upload DGT vehicle PDF files
3. System will analyze and store in your current session
4. Return to Analytics tab to see data

### Option 2: Use Existing Session Data

If you have previously uploaded data, you need to use that session ID:

**Manual Method:**
1. Open browser console (F12)
2. Type: `localStorage.getItem('cae_session_id')`
3. Note the session ID
4. If you know an old session ID with data, set it:
   ```javascript
   localStorage.setItem('cae_session_id', 'session_1770235407685_onuci')
   ```
5. Reload page

### Option 3: Test with Existing Data Session

There's a session with 8 vehicles already analyzed:
- **Session ID**: `session_1770235407685_onuci`
- **Vehicles**: 8
- **Eligible**: 7 (87.5%)
- **Total CAE**: €463,404.87

To use it:
1. Open browser console (F12)
2. Type:
   ```javascript
   localStorage.setItem('cae_session_id', 'session_1770235407685_onuci');
   location.reload();
   ```
3. Click Analytics tab

---

## What Was Fixed ✅

### 1. Better Error Messages
**Before:**
```
Error
Error
Error
Error
```

**After:**
```
📊 No hay datos para analizar
Sube archivos PDF desde la pestaña de arriba para comenzar el análisis.

Session ID: session_xxxxx
```

### 2. Console Logging
Now shows detailed logs:
```javascript
console.log('Loading analytics for session:', SESSION_ID);
console.log('Analytics response:', data);
```

### 3. Graceful No-Data Handling
- Shows "0" instead of "Error"
- Displays helpful message
- Shows current session ID
- Provides retry button

---

## Current Database State

```
Total sessions: 3

1. session_1770235407685_onuci: 8 vehicles ✅ HAS DATA
   - 7 eligible (87.5%)
   - €463,404.87 total CAE
   - Top vehicle: 7097MJG (€193,415.62)

2. session_1770241937166_9v7c4a: 1 vehicle
3. test_mobile_session: 1 vehicle (test data)
```

---

## How Analytics Works

### Flow:
```
1. User clicks "📈 Analytics" tab
   ↓
2. switchTab('analytics') called
   ↓
3. loadAnalytics() triggered
   ↓
4. Fetch API: GET /api/analytics
   Headers: { X-Session-ID: current_session }
   ↓
5. Backend queries MongoDB:
   - vehicles collection (session_id filter)
   - tra050_analysis (session_id filter)
   - tra010_analysis (session_id filter)
   - tra020_analysis (session_id filter)
   ↓
6. MongoDB aggregation pipelines:
   - Group by category
   - Group by fuel
   - Calculate averages
   - Find top performers
   - Calculate distributions
   ↓
7. Return JSON with all analytics
   ↓
8. Frontend updates all displays
```

### Session-Based Isolation

Every API call includes:
```javascript
headers: {
  'X-Session-ID': SESSION_ID
}
```

This ensures:
- Each user sees only their data
- No data mixing between sessions
- Clean multi-user support

---

## Testing Analytics

### Method 1: With Real Data
```bash
# Upload PDFs via UI
https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/upload.html

# Then view analytics
https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/
Click: 📈 Analytics
```

### Method 2: With Test Session
```bash
# Use existing session with data
localStorage.setItem('cae_session_id', 'session_1770235407685_onuci');
location.reload();
```

### Method 3: Via API
```bash
curl "http://localhost:5000/api/analytics" \
  -H "X-Session-ID: session_1770235407685_onuci" \
  | python3 -m json.tool
```

---

## Expected Analytics Display

When you have data, you'll see:

### Overview Stats:
- Total Vehículos Analizados: 8
- Tasa de Elegibilidad Global: 87.5%
- Valor Total CAE Potencial: €463,405
- Ahorro Energético Total: 370,724 kWh

### By Category:
- N2: 3 vehicles (48,560 km avg)
- N1: 2 vehicles (18,819 km avg)
- M2: 2 vehicles (67,232 km avg)
- M1: 1 vehicle

### By Fuel:
- Diesel: 7 vehicles
- Híbrido: 1 vehicle

### TRA Comparison:
- TRA050: X eligible, €XXX,XXX
- TRA010: X eligible, €XXX,XXX
- TRA020: X eligible, €XXX,XXX
- Combined: Total stackable value

### Top 10 Performers:
1. 🥇 7097MJG (TRA050): €193,416
2. 🥈 2387JBT (TRA050): €136,096
3. 🥉 2860LZG (TRA050): €50,079
... and more

---

## Summary

**Problem**: Analytics showing "Error"  
**Root Cause**: New session with no uploaded data  
**Solution**: Upload PDFs or use existing session  
**Status**: ✅ Analytics functionality is WORKING CORRECTLY

**The system is working as designed!** You just need to:
1. Upload vehicle PDFs to your current session, OR
2. Use an existing session ID that has data

---

## Next Steps

**To See Analytics with Data:**

1. **Quick Test** (use existing session):
   ```javascript
   // In browser console
   localStorage.setItem('cae_session_id', 'session_1770235407685_onuci');
   location.reload();
   ```
   Then click Analytics tab → Should show full data!

2. **Real Usage** (upload your data):
   - Click "📤 Subir PDFs"
   - Upload your DGT vehicle PDFs
   - Return to main dashboard
   - Click "📈 Analytics" tab
   - See your fleet analytics!

---

**Analytics is ready and working! Just needs data in the session.** 📊✅
