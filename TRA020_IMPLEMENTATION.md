# TRA020 Implementation - Telematics & GPS Fleet Management System

## Status: ✅ BACKEND COMPLETE | 🔄 FRONTEND IN PROGRESS

### Implementation Date: 2026-02-04
### Version: 3.0 - Multi-TRA Calculator (TRA050 + TRA010 + TRA020)

---

## 📋 Official MITECO TRA020 Specification

**Source:** [MITECO TRA020 Official Ficha](https://www.miteco.gob.es/content/dam/miteco/es/energia/files-1/Eficiencia/CAE/cat%C3%A1logo-vigente/TRA020.pdf)

### Ficha TRA020: Sistema de telemetría y geoposicionamiento en flota de transporte

**Code:** TRA020  
**Version:** V1.2  
**Sector:** Transport

---

## 🎯 TRA020 Overview

### What is TRA020?

TRA020 incentivizes the installation and use of **telematics and GPS fleet management systems** that optimize driver behavior and reduce fuel consumption through real-time monitoring and alerts.

### Key Benefits:
- **10-20% fuel savings** via driver behavior optimization
- **Real-time alerts** for eco-driving (acceleration, braking, idling, speed)
- **Continuous improvement** throughout system lifetime (5-7 years)
- **Fleet-wide optimization** across multiple vehicles
- **Stackable with TRA050 + TRA010** for maximum CAE value

---

## 🔧 Eligible Vehicles & Requirements

### Eligible Categories (ALL Transport):
- **M1**: Passenger cars (≤ 9 seats)
- **M2**: Small buses (> 9 seats, ≤ 5t)
- **M3**: Large buses (> 9 seats, > 5t)
- **N1**: Light commercial vehicles (≤ 3.5t)
- **N2**: Medium trucks (3.5-12t)
- **N3**: Heavy trucks (> 12t)
- **T**: Tractors for semi-trailers

### Technical Requirements (from MITECO Anexo II):

1. **GPS device with OBD/CanBus connection**
   - Direct connection to vehicle ECU (Engine Control Unit)
   - Data must be unalterable (read-only from ECU)
   - Cannot modify or alter collected data

2. **Real-time driver interaction**
   - Visual and/or acoustic alerts
   - Alerts for: harsh acceleration, hard braking, excessive idling, speeding
   - Immediate feedback to modify driving behavior

3. **Fleet manager dashboard**
   - Real-time monitoring of all vehicles
   - Historical data analysis
   - Driver performance metrics
   - Fuel consumption trends

4. **Data collection parameters:**
   - Fuel consumption (L/100km or kWh/100km)
   - Annual kilometers driven
   - Driving events (acceleration, braking, idling)
   - Speed profiles
   - Route efficiency

---

## 📐 Official TRA020 Formula

### MITECO Formula (from official ficha):

```
n
AETOTAL = Σ [(CEFi - CEFf)j × Lkmj / 100]
j=1

Where:
- CEFi j  = Energy consumption BEFORE telematics (kWh/100km)
- CEFf j  = Energy consumption AFTER telematics (kWh/100km)
- Lkm j   = Annual kilometers for vehicle "j" (km/year)
- n       = Number of vehicles in fleet
- AETOTAL = Total annual energy savings (kWh/year)
```

### Key Variables:

**CEFi (Initial Consumption):**
- Baseline consumption from DGT data
- Pre-telematic system consumption
- Calculated using Anexo II fuel consumption standards
- Based on vehicle category and fuel type

**CEFf (Final Consumption):**
- Post-telematics optimized consumption
- User-specified reduction assumption (default 10%)
- Range: 5-20% reduction (conservative to optimistic)
- Based on driver behavior improvement

**Lkm (Annual Kilometers):**
- From DGT ITV reports (difference between inspections)
- For new vehicles: company maintenance records
- Minimum recommended: 10,000 km/year for meaningful savings

---

## 🧮 TRA020 Calculation Implementation

### Python Implementation:

```python
def calculate_tra020_eligibility(vehicle: Dict, reduction_percent: float = 10.0) -> Dict:
    """
    Calculate TRA020 eligibility based on MITECO official formula
    
    Args:
        vehicle: Vehicle data with DGT baseline
        reduction_percent: Expected fuel reduction (default 10%, range 5-20%)
    
    Returns:
        Eligibility dict with CAE value and savings
    """
    
    # 1. Validate vehicle category (M1/M2/M3/N1/N2/N3/T)
    # 2. Validate fuel type (diesel/gasolina)
    # 3. Validate annual km data (minimum 10,000 km)
    
    # 4. Calculate baseline consumption (CEFi)
    cef_initial = calculate_baseline_consumption(
        category, fuel_type, km_anuales
    )
    
    # 5. Apply reduction percentage to get optimized consumption (CEFf)
    reduction_factor = reduction_percent / 100.0
    cef_final = cef_initial * (1 - reduction_factor)
    
    # 6. Calculate annual savings
    annual_savings_kwh = ((cef_initial - cef_final) * km_anuales) / 100
    
    # 7. Calculate CAE value (5-year system lifetime)
    lifetime_savings_kwh = annual_savings_kwh * 5
    cae_value_eur = lifetime_savings_kwh * 0.125  # €125/MWh
    
    return {
        'eligible': True,
        'estimated_kwh_savings': annual_savings_kwh,
        'estimated_cae_value_eur': cae_value_eur,
        'cef_initial_kwh_per_100km': cef_initial,
        'cef_final_kwh_per_100km': cef_final,
        'reduction_percent': reduction_percent,
        'system_lifetime_years': 5
    }
```

### Savings Calculation Example:

**Vehicle:** N2 truck (medium commercial)  
**Baseline (CEFi):** 45 kWh/100km (diesel, ~4.5 L/100km)  
**Annual km:** 50,000 km/year  
**Reduction:** 12% (optimistic driver improvement)

**Calculation:**
```
CEFf = 45 * (1 - 0.12) = 39.6 kWh/100km
Annual Savings = (45 - 39.6) × 50,000 / 100 = 2,700 kWh/year
Lifetime Savings (5 years) = 2,700 × 5 = 13,500 kWh
CAE Value = 13,500 × 0.125 = €1,687.50
```

---

## 💡 TRA020 Key Characteristics

### Priority Ranking: **#3** (after TRA010, alongside TRA050)

**Why Priority #3:**
- Medium-high value per vehicle
- Requires initial investment in telematic hardware
- Ongoing subscription costs
- Benefits depend on driver behavior change
- Best for high-km fleets (>50,000 km/year)

### Savings Range: 10-20%

**Conservative (10%):** Most fleets achieve this with basic telematics  
**Average (12-15%):** Fleets with active driver training programs  
**Optimistic (15-20%):** Best-in-class fleets with comprehensive management

### System Lifetime: 5-7 years

**Typical duration:** 5 years (conservative for CAE calculation)  
**Hardware lifetime:** 5-7 years (GPS + OBD devices)  
**Ongoing service:** Monthly subscription for data platform

---

## 🔗 Stackability with Other TRAs

### TRA020 + TRA050 + TRA010 = Maximum CAE Value!

**Example Fleet: 5 commercial vehicles**

| Vehicle | TRA050 (Electrification) | TRA010 (Tires) | TRA020 (Telematics) | **Total CAE** |
|---------|-------------------------|----------------|---------------------|---------------|
| N2 Truck 1 | €50,079 | €3,250 | €1,687 | **€55,016** |
| N2 Truck 2 | €29,655 | €3,250 | €1,687 | **€34,592** |
| M2 Bus | €23,579 | €2,850 | €1,542 | **€27,971** |
| N1 Van 1 | - (not eligible) | €1,890 | €950 | **€2,840** |
| N1 Van 2 | - (not eligible) | €1,890 | €950 | **€2,840** |

**Fleet Totals:**
- TRA050: €103,313
- TRA010: €13,130
- TRA020: €6,816
- **COMBINED: €123,259** ✅ All stackable!

---

## 🏗️ Implementation Status

### ✅ Backend Implementation (COMPLETE)

**MongoDB Schema:**
- ✅ `tra020_analysis` collection created
- ✅ Indexes: matricula (unique), eligible, CAE value, session_id
- ✅ TRA020 ficha definition in catalog

**Calculation Logic:**
- ✅ `calculate_tra020_eligibility()` function
- ✅ Official MITECO formula implementation
- ✅ User-adjustable reduction percentage (default 10%)
- ✅ 5-year lifetime horizon
- ✅ CAE valuation at €125/MWh

**API Endpoints:**
- ✅ `/api/tra020/eligible` - Get eligible vehicles
- ✅ `/api/tra020/not-eligible` - Get not-eligible vehicles
- ✅ `/api/tra020/top-opportunities` - Top TRA020 opportunities
- ✅ `/api/combined-summary` - **Updated to include TRA020**

**Data Import:**
- ✅ Integrated into PDF processing workflow
- ✅ Automatic TRA020 calculation for all vehicles
- ✅ Session-based data isolation

### 🔄 Frontend Implementation (IN PROGRESS)

**To Be Implemented:**
- ⏳ TRA020 tab in navigation
- ⏳ TRA020 stats cards
- ⏳ Reduction % slider (user input for simulation)
- ⏳ Baseline vs optimized comparison charts
- ⏳ TRA020 vehicle list with simulation controls
- ⏳ Combined tab updated with TRA020 data
- ⏳ WhatsApp message includes TRA020 stats

---

## 🎯 Frontend Design Specifications

### Tab Navigation (Updated):
```
┌───────────────────────────────────────────────────────────────┐
│ 📊 Resumen | 🔋 TRA050 | 🚗 TRA010 | 📡 TRA020 - Telemática │
└───────────────────────────────────────────────────────────────┘
```

### TRA020 Tab Layout:

**Stats Grid:**
- Total Vehículos
- TRA020 Elegibles
- Valor Total CAE
- Ahorro Anual (kWh)

**Interactive Simulation Panel:**
```
┌─────────────────────────────────────────┐
│  🎛️ SIMULADOR DE AHORRO                 │
│                                          │
│  Reducción de consumo estimada:         │
│  [━━━━━━━●━━━] 10%                     │
│   5%        12%        20%               │
│                                          │
│  📊 Baseline: 45.0 kWh/100km            │
│  📉 Optimizado: 40.5 kWh/100km          │
│  ⚡ Ahorro anual: 2,250 kWh              │
│  💰 Valor CAE (5 años): €1,406          │
└─────────────────────────────────────────┘
```

**Disclaimer Box:**
```
📡 TRA020 - Sistema de Telemetría y GPS
Sistema telemático con alertas en tiempo real para optimización de conducción
Categorías elegibles: M1, M2, M3, N1, N2, N3, T (todas las categorías)
Ahorro típico: 10-20% reducción de combustible
Vida útil sistema: 5 años | Valor CAE: €125/MWh (rango €115-140/MWh)
```

**Vehicle Cards:**
- Show baseline consumption (CEFi)
- Show optimized consumption (CEFf)
- Interactive slider per vehicle (optional)
- Show annual savings and CAE value
- Include "Simular" button for different scenarios

### Color Scheme:
```css
.tra-badge.tra020 {
    background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%); /* Cyan */
    color: white;
}
```

---

## 📊 API Response Examples

### Combined Summary (with TRA020):

```json
{
  "success": true,
  "summary": {
    "total_vehicles": 5,
    "tra050": {
      "eligible": 3,
      "total_cae_eur": 103313.00,
      "total_kwh_savings": 826504.00
    },
    "tra010": {
      "eligible": 5,
      "total_cae_eur": 13130.00,
      "total_kwh_savings": 105040.00
    },
    "tra020": {
      "eligible": 5,
      "total_cae_eur": 6816.00,
      "total_kwh_savings": 54528.00
    },
    "combined": {
      "total_cae_eur": 123259.00,
      "total_kwh_savings": 986072.00,
      "stackable": true
    }
  }
}
```

### TRA020 Vehicle Detail:

```json
{
  "matricula": "2860LZG",
  "ficha": "TRA020",
  "eligible": true,
  "reasons": [
    "✅ Cumple todos los requisitos TRA020",
    "📊 Asumiendo 10% reducción post-instalación"
  ],
  "cef_initial_kwh_per_100km": 45.0,
  "cef_final_kwh_per_100km": 40.5,
  "reduction_percent": 10.0,
  "baseline_annual_kwh": 22500.0,
  "optimized_annual_kwh": 20250.0,
  "estimated_kwh_savings": 2250.0,
  "estimated_cae_value_eur": 1406.25,
  "system_lifetime_years": 5,
  "cae_value_min_eur": 1293.75,
  "cae_value_max_eur": 1575.00
}
```

---

## 🚀 Next Steps

### Immediate Frontend Tasks:
1. Add TRA020 tab to navigation
2. Create TRA020 stats cards
3. Implement reduction % slider (simulation control)
4. Display baseline vs optimized consumption
5. Update combined tab with TRA020 data
6. Add TRA020 to WhatsApp message
7. Create TRA020 vehicle cards with simulation controls

### Future Enhancements:
- Fleet-wide simulation (apply same % to all vehicles)
- Historical tracking of actual savings vs. predicted
- ROI calculator (hardware cost vs. CAE value)
- Driver scoreboard integration
- Export TRA020 report for telematics vendors

---

## 📚 Documentation Files

- **TRA020_IMPLEMENTATION.md** - This file
- **TRA010_IMPLEMENTATION_COMPLETE.md** - TRA010 details
- **TRA010_MULTI_TRA_SUMMARY.md** - Multi-TRA overview
- **ENHANCED_UI_FEATURES.md** - UI/UX documentation

---

## 📝 MITECO References

**Official TRA020 Ficha:**  
https://www.miteco.gob.es/content/dam/miteco/es/energia/files-1/Eficiencia/CAE/cat%C3%A1logo-vigente/TRA020.pdf

**Anexo II Technical Requirements:**  
https://www.miteco.gob.es/content/dam/miteco/es/energia/files-1/Eficiencia/CAE/cat%C3%A1logo-vigente/fichas-autocompletables/transporte/Ficha%20TRA020_Anexo%20II.pdf

**CAE System Documentation:**  
https://www.miteco.gob.es/es/energia/eficiencia/cae.html

---

## 🎉 Summary

**TRA020 Backend:** ✅ COMPLETE  
**TRA020 Frontend:** 🔄 READY FOR IMPLEMENTATION

The backend is fully operational with:
- ✅ Official MITECO formula implementation
- ✅ MongoDB schema and API endpoints
- ✅ Combined summary includes TRA020
- ✅ Stackable with TRA050 + TRA010
- ✅ User-adjustable reduction percentage

**System Status:** Backend ready for frontend integration!  
**Dashboard:** https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai

---

**Implementation Date:** 2026-02-04  
**Version:** 3.0 - Multi-TRA Calculator (TRA050 + TRA010 + TRA020)  
**Status:** BACKEND COMPLETE | FRONTEND IN PROGRESS
