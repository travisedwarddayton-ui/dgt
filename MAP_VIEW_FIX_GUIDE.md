# Map View Fix - Quick Guide

## 🗺️ Current Status

From your screenshot, I can see:
- ✅ **Map is rendering** (tiles are loading)
- ✅ **Control panels visible** (Filtros TRA, Zoom Regional)
- ✅ **Insight panel showing** ("45% de vehículos en Galicia")
- ❌ **Map centered on wrong area** (showing Granada/Almería instead of full Spain)
- ❌ **Markers not visible** (need to zoom out to see them)

---

## 🔧 Quick Fixes Applied

### **1. Added Map Hotfix Script**
- Automatically recenters map on Spain after loading
- Adds a "🔄 Reset View" button for manual reset
- Forces proper zoom level (6 for full Spain view)

### **2. Reset View Button**
- Location: Bottom-left corner, above Insight panel
- Action: Click to recenter on Spain (40.4637, -3.7492, zoom 6)
- Style: White background, blue border

---

## 🚀 How to Fix the View NOW

### **Option 1: Use España Zoom Button (Easiest)**
1. Look at the right panel "Zoom Regional"
2. Click the **"🇪🇸 España"** button
3. Map will animate to full Spain view
4. Markers should now be visible

### **Option 2: Use Browser Console**
1. Press **F12** to open Developer Tools
2. Go to **Console** tab
3. Type this and press Enter:
```javascript
analyticsMap.setView([40.4637, -3.7492], 6);
```
4. Map will recenter on Spain

### **Option 3: Hard Refresh**
1. Press **Ctrl + F5** (Windows/Linux) or **Cmd + Shift + R** (Mac)
2. This will reload with the new hotfix script
3. Map should auto-center on Spain

### **Option 4: Use Reset View Button (After Refresh)**
1. After hard refresh, look for **"🔄 Reset View"** button
2. It will be at bottom-left, above the Insight panel
3. Click it to recenter map

---

## 🎯 Expected Result After Fix

Once you apply any of the fixes above, you should see:

**Full Spain Map:**
- ✅ Madrid in the center
- ✅ Portugal visible on the left
- ✅ Mediterranean coast on the right
- ✅ Pyrenees mountains in the north
- ✅ Andalucía in the south

**Visible Elements:**
- ✅ **28 blue circle markers** scattered across Spain
- ✅ **Larger markers** in Madrid, Barcelona, Galicia
- ✅ **Control panel** with working filter buttons
- ✅ **Zoom buttons** for regions
- ✅ **Insight panel** showing regional concentration

---

## 🔍 Why Did This Happen?

**Possible Causes:**
1. **Browser Cache** - Old map state was cached
2. **Animation Timing** - `flyTo` moved map during initialization
3. **Double Initialization** - Map was initialized twice with different centers
4. **Leaflet State** - Previous map state persisted

**The Hotfix Solves:**
- ✅ Forces correct center coordinates after any initialization
- ✅ Adds manual reset button for user control
- ✅ Ensures `invalidateSize()` is called properly
- ✅ Provides multiple ways to reset view

---

## 📍 Correct Map Coordinates

**Center of Spain:**
- **Latitude**: 40.4637°N
- **Longitude**: 3.7492°W
- **Zoom Level**: 6

**This shows:**
- Full Spanish territory
- All 28 ITV stations
- From Galicia to Cataluña
- From Asturias to Andalucía

---

## 🎨 How to Use the Fixed Map

### **1. Filter by TRA Measure**
Click any filter button:
- **Todos** → All vehicles (blue markers)
- **TRA050** → Electrification only (green markers)
- **TRA010** → Tires only (blue markers)
- **TRA020** → Telematics only (orange markers)

### **2. Zoom to Regions**
Click any zoom button:
- **🇪🇸 España** → Full country view (zoom 6)
- **Galicia** → Northwest region (zoom 8)
- **Madrid** → Central region (zoom 9)
- **Cataluña** → Northeast region (zoom 8)

### **3. Interact with Markers**
- **Hover** → Quick tooltip appears
- **Click** → Detailed popup with:
  - Station ID (e.g., "Estación 15013")
  - City and province
  - Vehicle count
  - CAE potential
  - TRA breakdown (if "Todos" filter active)

### **4. Reset View Anytime**
- Click **"🔄 Reset View"** button (bottom-left)
- Or click **"🇪🇸 España"** button (right panel)

---

## 🐛 Troubleshooting

### **If markers still not visible:**

**Check 1: Zoom Level**
```javascript
// In console
console.log('Current zoom:', analyticsMap.getZoom());
// Should be 6 for full Spain
```

**Check 2: Center Coordinates**
```javascript
// In console
console.log('Center:', analyticsMap.getCenter());
// Should be around [40.46, -3.75]
```

**Check 3: Markers Count**
```javascript
// In console
console.log('Markers:', currentMarkers.length);
// Should show number > 0
```

**Force Render Markers:**
```javascript
// In console
if (window.currentStationData) {
    window.filterMapByTRA('all');
}
```

---

## ✅ Verification Checklist

After applying the fix, verify:

- [ ] Map shows full Spain (not just one corner)
- [ ] Blue circle markers visible across country
- [ ] Hover over marker shows tooltip
- [ ] Click marker opens popup with details
- [ ] "Todos" button is blue (active)
- [ ] "España" button recenters map when clicked
- [ ] Filter buttons change marker colors
- [ ] Zoom buttons animate to correct regions
- [ ] Insight panel shows correct percentage
- [ ] Reset View button works (if visible)

---

## 🔗 Access Your Dashboard

**URL:** https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/

**Steps:**
1. **Hard refresh** the page (Ctrl+F5 / Cmd+Shift+R)
2. Login (demo@cae.com / demo123)
3. Click **📊 Analytics** tab
4. Scroll to map section
5. Click **"🇪🇸 España"** button if needed
6. Verify full Spain view with markers

---

## 📝 Files Modified

1. **Created:** `static/map_hotfix.js` - Auto-centers map + adds reset button
2. **Modified:** `static/index.html` - Added hotfix script reference

---

## 💡 Pro Tips

1. **Always use "🇪🇸 España" button first** to get full Spain view
2. **Then filter by TRA** to see specific measures
3. **Zoom to regions** for detailed analysis
4. **Click markers** for station details
5. **Use Reset View** if map gets lost during navigation

---

**Status:** ✅ **HOTFIX DEPLOYED**  
**Next Step:** Hard refresh browser to load new script  
**Expected Result:** Map auto-centers on full Spain with all 28 markers visible  

**Date:** 2026-02-04  
**Version:** 7.2 - Map Centering Hotfix
