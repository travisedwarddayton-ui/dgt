# 📋 CAE Calculator - Quick Reference Card

## 🔗 Essential Links

| Resource | URL |
|----------|-----|
| **Upload Page** | https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/upload.html |
| **Dashboard** | https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/ |
| **API Health** | https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/api/health |

## 🚀 Quick Start (30 seconds)

1. Open upload page (link above)
2. Drag PDFs into upload area
3. Click "Procesar Archivos"
4. Watch real-time results
5. Expand sections for details
6. Export or view in dashboard

## 📊 What You'll See Per PDF

### Vehicle Section 🚗
- Matrícula, Marca, Modelo, Tipo
- Categoría badge (M1, N1, N2, etc.)
- Combustible badge (diesel, gasolina, etc.)
- Registration date & VIN

### ITV Section 📈
- Average annual mileage
- Last ITV date & mileage
- **Expandable**: Full inspection history table

### Eligibility Section 💰

**If Eligible** ✅
- Green header
- CAE value in €
- Annual kWh savings
- Energy consumption breakdown
- **Expandable**: Calculation methodology

**If Not Eligible** ❌
- Red header  
- Detailed reasons
- Requirements info box

## 📤 Export Options

| Format | Use For | Click Button |
|--------|---------|--------------|
| **CSV** | Excel, spreadsheets, analysis | 📊 Exportar a CSV |
| **JSON** | API integration, archival | 📄 Exportar a JSON |
| **Dashboard** | Interactive exploration | 📈 Ver en Dashboard |

## 💾 Database Info

```
MongoDB Atlas: mongodb+srv://cae-spain.kg8hill.mongodb.net/
Database:      cae_spain
Collections:   
  • vehicles          (all vehicle data)
  • tra050_analysis   (eligibility results)
  • tra_fichas_catalog (TRA measures)
```

## 📈 Sample Results (5 PDFs)

```
Total Vehicles:    5
Eligible:          3 (60%)
Total CAE:         €56,381
Annual Savings:    62,646 kWh

Top Opportunities:
  2860LZG: €36,057 (IVECO Truck)
  3191MGK: €12,952 (PEUGEOT Van)
  5442MFB: €7,372 (CITROEN Van)
```

## 🎯 Key Features

- ✅ Batch upload (multiple PDFs at once)
- ✅ Drag & drop interface
- ✅ Real-time processing & progress
- ✅ Rich data rendering per PDF
- ✅ Expandable ITV history
- ✅ Expandable calculation details
- ✅ Color-coded badges
- ✅ Auto-save to MongoDB
- ✅ CSV & JSON export
- ✅ Summary statistics

## 📚 Full Documentation

- **[BATCH_UPLOAD_GUIDE.md](BATCH_UPLOAD_GUIDE.md)** - Complete feature guide
- **[DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md)** - Visual demo script
- **[ENHANCEMENT_SUMMARY.txt](ENHANCEMENT_SUMMARY.txt)** - Technical details
- **[API_GUIDE.md](API_GUIDE.md)** - API reference

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload-pdf` | Upload & process PDF |
| GET | `/api/vehicles` | List all vehicles |
| GET | `/api/tra050/eligible` | Eligible vehicles |
| GET | `/api/summary` | Fleet summary |

## 📞 Troubleshooting

**PDFs not uploading?**
- Check file format (must be PDF)
- Verify file size (under 10MB)
- Ensure valid DGT vehicle report

**No data showing?**
- Check MongoDB connection
- Verify API health endpoint
- Hard refresh browser (Ctrl+Shift+R)

**Export not working?**
- Ensure PDFs processed successfully
- Check browser download settings
- Try different export format

## ✅ System Status Check

```bash
# Check API health
curl https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/api/health

# Should return:
{
  "status": "healthy",
  "database": "cae_spain",
  "timestamp": "..."
}
```

---

**Version**: 2.0 Enhanced
**Last Updated**: February 4, 2026
**Status**: ✅ Operational
