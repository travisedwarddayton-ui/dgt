# 🎬 CAE Calculator - Enhanced Batch Upload Demo Walkthrough

## 🌐 Quick Access

**Start Here:** https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/upload.html

---

## 📋 Demo Script

### **Scene 1: Upload Interface** (0:00 - 0:30)

**What you'll see:**
```
┌──────────────────────────────────────────────────────┐
│  📤 Subir PDFs de DGT                                │
│  Sube múltiples informes de vehículos DGT para      │
│  analizar su elegibilidad TRA050                     │
│  [← Volver al Dashboard]                             │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│  Seleccionar Archivos PDF                            │
│                                                       │
│         📄                                            │
│  Arrastra archivos PDF aquí o haz clic para          │
│  seleccionar                                          │
│  Puedes subir múltiples archivos a la vez            │
│                                                       │
└──────────────────────────────────────────────────────┘
```

**Actions:**
1. Click the upload area OR drag PDFs into it
2. Multiple PDFs can be selected at once
3. See file list appear with sizes

---

### **Scene 2: File Selection** (0:30 - 1:00)

**What you'll see:**
```
Selected Files:

┌────────────────────────────────────────┐
│ 📄 2860LZG.pdf          361 KB         │
│                      [Eliminar]        │
├────────────────────────────────────────┤
│ 📄 3191MGK.pdf          403 KB         │
│                      [Eliminar]        │
├────────────────────────────────────────┤
│ 📄 5442MFB.pdf          407 KB         │
│                      [Eliminar]        │
└────────────────────────────────────────┘

[     Procesar Archivos     ]
```

**Actions:**
1. Review selected files
2. Remove any unwanted files (optional)
3. Click "Procesar Archivos" when ready

---

### **Scene 3: Processing** (1:00 - 1:30)

**What you'll see:**
```
Procesamiento

[████████████████░░░░] 60%

┌────────────────────────────────────────┐
│ 📄 2860LZG.pdf                         │
│ ⏳ Procesando...                       │
└────────────────────────────────────────┘

┌────────────────────────────────────────┐
│ 📄 3191MGK.pdf                         │
│ ⏳ Procesando...                       │
└────────────────────────────────────────┘
```

**Real-time updates:**
- Progress bar advances
- Each file shows processing status
- Spinner animation while working

---

### **Scene 4: Results - Eligible Vehicle** (1:30 - 2:30)

**What you'll see:**
```
┌────────────────────────────────────────────────────────┐
│ 📄 2860LZG.pdf              ✅ Procesado               │
├────────────────────────────────────────────────────────┤
│                                                         │
│  🚗 Datos del Vehículo                                 │
│  ┌──────────────────────────────────────────┐          │
│  │ Matrícula:      2860LZG                  │          │
│  │ Marca/Modelo:   IVECO 70C18 CAMION...    │          │
│  │ Tipo:           CAMION FRIGORIFICO       │          │
│  │ Categoría:      [N2]                     │          │
│  │ Combustible:    [diesel]                 │          │
│  │ F. Matriculación: 18/07/2022             │          │
│  │ Bastidor:       ZCFC672C10D707282        │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  📊 Datos ITV                                          │
│  ┌──────────────────────────────────────────┐          │
│  │ Km anuales promedio: 26,709 km/año       │          │
│  │ Última ITV:         16/07/2025           │          │
│  │ Km última ITV:      71,677 km            │          │
│  │ [▼ Ver historial completo ITV (4 inspecciones)] │  │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  ✅ ELEGIBLE TRA050                                    │
│  ┌──────────────────────────────────────────┐          │
│  │         €36,057                          │          │
│  │    Valor CAE estimado                    │          │
│  │                                           │          │
│  │  ⚡ Ahorro energético anual: 40,064 kWh  │          │
│  │  🔥 Consumo actual: 58,760 kWh/año       │          │
│  │  ⚡ Consumo futuro: 18,696 kWh/año       │          │
│  │                                           │          │
│  │ [▼ Ver detalles del cálculo]             │          │
│  └──────────────────────────────────────────┘          │
└────────────────────────────────────────────────────────┘
```

**Interactive Features:**
- Click "▼ Ver historial completo ITV" to expand full inspection history
- Click "▼ Ver detalles del cálculo" to see methodology

---

### **Scene 5: Expanded ITV History** (2:30 - 3:00)

**What you'll see when expanded:**
```
[▲ Ver historial completo ITV (4 inspecciones)]

┌─────────────────────────────────────────────┐
│ Fecha       Kilometraje    Resultado        │
├─────────────────────────────────────────────┤
│ 17/07/2023  18,258 km     [FAVORABLE]       │
│ 18/07/2024  40,784 km     [FAVORABLE]       │
│ 16/07/2025  71,677 km     [FAVORABLE CON]   │
└─────────────────────────────────────────────┘
```

---

### **Scene 6: Expanded Calculation Details** (3:00 - 3:30)

**What you'll see when expanded:**
```
[▲ Ver detalles del cálculo]

📐 Metodología de Cálculo

• Kilometraje anual: 26,709 km
• Vida útil del vehículo: 10 años
• Tarifa energética: €0.09/kWh
• Conversión combustible → energía según tipo de vehículo
• Eficiencia vehículo eléctrico según categoría (N2)

💡 El cálculo considera el ahorro energético total durante 
la vida útil del vehículo, basado en el kilometraje promedio 
anual extraído de los datos ITV.
```

---

### **Scene 7: Results - Non-Eligible Vehicle** (3:30 - 4:00)

**What you'll see:**
```
┌────────────────────────────────────────────────────────┐
│ 📄 0155MXR.pdf              ⚠️ No Elegible             │
├────────────────────────────────────────────────────────┤
│                                                         │
│  🚗 Datos del Vehículo                                 │
│  ┌──────────────────────────────────────────┐          │
│  │ Matrícula:      0155MXR                  │          │
│  │ Marca/Modelo:   PEUGEOT 208 5P GT...     │          │
│  │ Tipo:           TURISMO                  │          │
│  │ Categoría:      [M1]                     │          │
│  │ Combustible:    [híbrido]                │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  ❌ NO ELEGIBLE TRA050                                 │
│  ┌──────────────────────────────────────────┐          │
│  │ ⚠️ Tipo de combustible no elegible       │          │
│  │    (híbrido/eléctrico)                   │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  ℹ️ Requisitos TRA050:                                 │
│  • Categoría: M1, N1, N2 o N3                          │
│  • Combustible: Diesel o Gasolina                      │
│  • Kilometraje anual mínimo: 10,000 km                 │
└────────────────────────────────────────────────────────┘
```

---

### **Scene 8: Summary Statistics** (4:00 - 4:30)

**What you'll see after all files process:**
```
┌──────────────┬──────────────┬──────────────┐
│ Total        │ Elegibles    │ Valor Total  │
│ Procesados   │ TRA050       │ CAE          │
├──────────────┼──────────────┼──────────────┤
│      5       │      3       │   €56,381    │
└──────────────┴──────────────┴──────────────┘
```

---

### **Scene 9: Export Options** (4:30 - 5:00)

**What you'll see:**
```
[  📊 Exportar a CSV  ] [  📄 Exportar a JSON  ] [  📈 Ver en Dashboard  ]
```

**Actions:**

**CSV Export:**
- Click "📊 Exportar a CSV"
- Downloads: `cae_analysis_2026-02-04.csv`
- Open in Excel/Google Sheets

**CSV Format Preview:**
```
Matrícula,Marca,Modelo,Tipo,Categoría,Combustible,Km Anuales,Elegible TRA050,Valor CAE (€),Ahorro kWh/año
2860LZG,IVECO,70C18,CAMION FRIGORIFICO,N2,diesel,26709,Sí,36057,40064
3191MGK,PEUGEOT,BOXER,FURGON,N1,diesel,23986,Sí,12952,14392
...
```

**JSON Export:**
- Click "📄 Exportar a JSON"
- Downloads: `cae_analysis_2026-02-04.json`
- Use for API integration

**JSON Format Preview:**
```json
{
  "export_date": "2026-02-04T19:00:00.000Z",
  "total_vehicles": 5,
  "eligible_count": 3,
  "total_cae_value": 56381.13,
  "vehicles": [
    {
      "matricula": "2860LZG",
      "marca": "IVECO",
      "eligible": true,
      "estimated_cae_value_eur": 36057.15,
      ...
    }
  ]
}
```

**Dashboard View:**
- Click "📈 Ver en Dashboard"
- Opens main dashboard with all vehicles
- Real-time filtering and sorting

---

## 🎯 Key Features Demonstrated

### ✅ **Batch Upload**
- Upload 1-100 PDFs at once
- Drag & drop interface
- File size display
- Remove files before processing

### ✅ **Real-time Processing**
- Progress bar for batch
- Per-file status updates
- Immediate results display
- Non-blocking error handling

### ✅ **Rich Data Rendering**
- Vehicle information with badges
- Complete ITV history (expandable)
- TRA050 eligibility analysis
- Energy consumption breakdown
- Calculation methodology (expandable)

### ✅ **Smart Visuals**
- Color-coded badges (category, fuel, status)
- Expandable sections (▼/▲ toggles)
- Green for eligible / Red for not eligible
- Processing animations

### ✅ **Export Capabilities**
- CSV for spreadsheets
- JSON for APIs
- Dashboard integration
- Automatic file naming

### ✅ **Database Storage**
- All data saved to MongoDB
- vehicles collection
- tra050_analysis collection
- Persistent across sessions

---

## 🚀 Try It Yourself

1. **Go to Upload Page:**
   https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/upload.html

2. **Upload Sample PDFs:**
   - Located in `/home/user/uploaded_files/`
   - 2860LZG.pdf, 3191MGK.pdf, 5442MFB.pdf, 1022LKX.pdf, 0155MXR.pdf

3. **Explore Features:**
   - Expand ITV history
   - Expand calculation details
   - Export to CSV
   - Export to JSON
   - View in Dashboard

4. **Upload New PDFs:**
   - Add your own DGT vehicle PDFs
   - Watch real-time processing
   - See data automatically stored

---

## 📊 Expected Results

**With 5 Sample PDFs:**

**Eligible Vehicles (3):**
1. **2860LZG** (IVECO Truck) - €36,057 CAE
2. **3191MGK** (PEUGEOT Van) - €12,952 CAE
3. **5442MFB** (CITROEN Van) - €7,372 CAE

**Not Eligible (2):**
1. **1022LKX** (MERCEDES Bus) - Category M2 not supported
2. **0155MXR** (PEUGEOT Hybrid) - Fuel type not eligible

**Total CAE Opportunity:** €56,381
**Total Annual Savings:** 62,646 kWh

---

## 🎬 End Demo

**System Status:** ✅ Operational
**Documentation:** Complete
**Next Steps:** Upload your fleet PDFs for analysis

---

**Questions?** Check the comprehensive guides:
- [BATCH_UPLOAD_GUIDE.md](BATCH_UPLOAD_GUIDE.md) - Feature documentation
- [ENHANCEMENT_SUMMARY.txt](ENHANCEMENT_SUMMARY.txt) - Technical details
- [API_GUIDE.md](API_GUIDE.md) - API reference
