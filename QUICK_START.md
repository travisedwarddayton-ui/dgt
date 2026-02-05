# CAE Calculator - Quick Start Guide

## 🚀 5-Minute Quick Start

### Step 1: Connect to MongoDB
```python
from pymongo import MongoClient

client = MongoClient(
    "REDACTED_DB_URL",
    tlsAllowInvalidCertificates=True
)
db = client['cae_spain']
```

### Step 2: Import New DGT PDFs
```bash
# Place PDF files in /home/user/uploaded_files/
cd /home/user/cae_calculator
python3 mongodb_setup.py
```

### Step 3: Query Results
```bash
# Option A: Use query script
python3 query_database.py

# Option B: Start REST API
python3 api_server.py
# Then open: http://localhost:5000/api/summary
```

---

## 📊 Key Results (Current Fleet)

| Metric | Value |
|--------|-------|
| **Total CAE Value** | **€56,381** |
| Total Vehicles | 5 |
| Eligible (TRA050) | 3 (60%) |
| Annual Energy Savings | 62,646 kWh |

**Top Opportunity**: 2860LZG (IVECO Truck) → **€36,057 CAE value**

---

## 🔗 Quick Links

**MongoDB Database**: `cae_spain`  
**API Endpoint**: `http://localhost:5000/api`  
**Documentation**: See README.md, PROJECT_SUMMARY.md, API_GUIDE.md

---

## 📞 Quick Commands

```bash
# Check database connection
python3 -c "from pymongo import MongoClient; print(MongoClient('REDACTED_DB_URL', tlsAllowInvalidCertificates=True).admin.command('ping'))"

# Get fleet summary via API
curl http://localhost:5000/api/summary | python3 -m json.tool

# Get top 3 opportunities
curl "http://localhost:5000/api/tra050/top-opportunities?limit=3"

# Check specific vehicle
curl http://localhost:5000/api/vehicles/2860LZG
```

---

## ✅ System Status

**Database**: ✅ Operational  
**Collections**: ✅ 3 created with indexes  
**Sample Data**: ✅ 5 vehicles imported  
**REST API**: ✅ 9 endpoints available  
**Documentation**: ✅ Complete  

**Ready for production use!** 🎉
