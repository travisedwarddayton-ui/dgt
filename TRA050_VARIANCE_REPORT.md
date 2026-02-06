# TRA050 VARIANCE ANALYSIS REPORT
**Date**: 2026-02-06  
**Status**: CRITICAL NON-COMPLIANCE DETECTED

---

## EXECUTIVE SUMMARY

**Current TRA050 Implementation**: ❌ **NOT IMPLEMENTED**  
**Compliance Status**: ❌ **NON-COMPLIANT**  
**Can Generate Official Forms**: ❌ **NO**  
**Can Submit for CAE**: ❌ **NO**

**Critical Issues Found**: 7 major variances

---

## OFFICIAL TRA050 REQUIREMENTS (From Documentation)

### **1. Scope (ÁMBITO DE APLICACIÓN)**

**Official Requirement**:
- Substitution of **combustion vehicle** → **pure electric vehicle**
- Old vehicle owned for **> 1 year**
- New vehicle must be:
  - **Nuevo** (new) OR
  - First registered **before 25 Jan 2023** (not CAE-generating)
- **Categories**: M (cars, buses), N (vans, trucks), L (motorcycles)
- Acquisition: direct purchase, leasing, or renting

**Current Implementation**:
```javascript
function calculateTRA050Eligibility(vehicle) {
    // TRA050 is for light vehicles (turismos, etc.)
    if (vehicle.tipo === 'TURISMO' || vehicle.tipo === 'AUTOMOVIL') {
        return true;
    }
    if (vehicle.peso > 0 && vehicle.peso <= 3500) {
        return true;
    }
    return Math.random() > 0.5; // Fallback estimation
}
```

**❌ VARIANCE 1: Missing Old→New Vehicle Transition Logic**
- Current: Only checks if vehicle exists
- Required: Must track **OLD combustion vehicle** + **NEW electric vehicle**
- Missing: Ownership duration check (> 1 year)
- Missing: Vehicle type verification (combustion → electric)

---

### **2. Calculation Formula (CÁLCULO DEL AHORRO)**

**Official Formula**:
```
AETOTAL = ((CVA × f) - CVN) / 100km × L × FP

Where:
- CVA = Consumption of old vehicle (L/100km)
- f = Conversion factor:
  * Diesel: 10 kWh/L
  * Gasoline: 9.19 kWh/L
  * LPG: 7.16 kWh/L
  * Natural Gas: 13.33 kWh/kg
- CVN = Consumption of new vehicle (kWh/100km)
- L = Annual kilometers
- FP = Weighting factor (1)
```

**Current Implementation**:
```javascript
// NO FORMULA IMPLEMENTED
// Just uses random CAE estimation:
estimated_cae_eur: Math.floor(Math.random() * 1500) + 500
```

**❌ VARIANCE 2: No Scientific Calculation**
- Current: Random CAE values (€500-€2000)
- Required: Official formula with real consumption data
- Missing: CVA (old vehicle consumption)
- Missing: CVN (new vehicle consumption)
- Missing: Conversion factors (f)
- Missing: Annual kilometers (L)

---

### **3. Old Vehicle Consumption Data (CVA) - Annex II**

**Official Method**:
1. **Primary**: Look up in IDAE database (https://coches.idae.es/historico-emisiones-consumos)
2. **Fallback**: Use reference table values

**Reference Table (L/100km)**:
| Vehicle Type | Fuel Type | Consumption |
|--------------|-----------|-------------|
| M1 Turismo | Gasoline | 7.89 |
| M1 Turismo | Diesel | 6.99 |
| M1 Turismo | LPG | 6.45 |
| M1 Turismo | Natural Gas | 4.88 |
| M1 Turismo | Hybrid Gasoline | 5.135 |
| M1 Turismo | Hybrid Diesel | 5.18 |
| N1 Small Van | Gasoline | 7.05 |
| N1 Small Van | Diesel | 5.63 |
| N1 Small Van | Natural Gas | 8.28 |
| N1 Large Van | Gasoline | 6.22 |
| N1 Large Van | Diesel | 7.4 |
| N1 Truck <3.5t | Diesel | 11.5 |
| N2 | Diesel | 19 |
| N3 | Diesel | 35 |
| M2 | Diesel | 15.5 |
| M3 | Diesel | 21 |
| M3 | Natural Gas | 36.6 |
| L | Gasoline | 2.9 |

**Current Implementation**:
```javascript
// NOT IMPLEMENTED
// No consumption data table
// No IDAE lookup
```

**❌ VARIANCE 3: Missing Old Vehicle Consumption Table**
- Current: No CVA data
- Required: 17 vehicle type/fuel combinations
- Missing: IDAE API integration
- Missing: Fallback reference table

---

### **4. New Vehicle Consumption Data (CVN) - Annex II**

**Official Method**:
1. **Primary**: Look up in IDAE database (https://coches.idae.es/base-datos/marca-y-modelo)
2. **Fallback**: Use reference table values

**Reference Table (kWh/100km)**:
| Vehicle Type | Consumption |
|--------------|-------------|
| M1 | 17.92 |
| M3 | 86.70 |
| N1 | 20.84 |
| N2 | 47.71 |
| N3 | 118.53 |
| L3e | 4.84 |
| L5e | 9.34 |
| L6e | 19.45 |
| L7e | 18.54 |

**Current Implementation**:
```javascript
// NOT IMPLEMENTED
// No electric vehicle consumption data
```

**❌ VARIANCE 4: Missing New Vehicle Consumption Table**
- Current: No CVN data
- Required: 9 electric vehicle categories
- Missing: IDAE API integration
- Missing: Fallback reference table

---

### **5. Conversion Factors**

**Official Values**:
```
Diesel:       10.00 kWh/L
Gasoline:      9.19 kWh/L
LPP:           7.16 kWh/L
Natural Gas:  13.33 kWh/kg
```

**Current Implementation**:
```javascript
// NOT IMPLEMENTED
// No conversion factors defined
```

**❌ VARIANCE 5: Missing Fuel Conversion Factors**
- Current: No conversion factors
- Required: 4 fuel type factors
- Impact: Cannot calculate kWh savings from combustion vehicles

---

### **6. Annual Kilometers (L)**

**Official Method**:
- Use Annex III data (similar to TRA010)
- Average annual kilometers by vehicle type

**Current Implementation**:
```javascript
// NOT IMPLEMENTED
// No annual kilometer data for TRA050
```

**❌ VARIANCE 6: Missing Annual Kilometer Data**
- Current: No km data
- Required: Average km/year by vehicle category
- Note: Could reuse TRA010 Annex III data

---

### **7. Eligibility Criteria**

**Official Requirements**:
1. Old vehicle owned **> 1 year**
2. Old vehicle is **combustion engine**
3. New vehicle is **pure electric**
4. Valid categories: **M, N, L**
5. Proof of ownership disposal:
   - Scrapping certificate OR
   - Ownership transfer registration (DGT)

**Current Implementation**:
```javascript
function calculateTRA050Eligibility(vehicle) {
    if (vehicle.tipo === 'TURISMO' || vehicle.tipo === 'AUTOMOVIL') {
        return true;
    }
    if (vehicle.peso > 0 && vehicle.peso <= 3500) {
        return true;
    }
    return Math.random() > 0.5; // Fallback estimation
}
```

**❌ VARIANCE 7: Incorrect Eligibility Logic**
- Current: Only checks vehicle type/weight
- Missing: Old→New vehicle pairing
- Missing: Ownership duration check (> 1 year)
- Missing: Fuel type verification (combustion → electric)
- Missing: Disposal proof requirement
- Uses: Random 50% fallback ❌

---

## SUMMARY OF VARIANCES

| # | Variance | Impact | Compliance |
|---|----------|--------|------------|
| 1 | No old→new vehicle transition logic | CRITICAL | ❌ |
| 2 | No scientific calculation formula | CRITICAL | ❌ |
| 3 | Missing old vehicle consumption table (17 entries) | CRITICAL | ❌ |
| 4 | Missing new vehicle consumption table (9 entries) | CRITICAL | ❌ |
| 5 | Missing fuel conversion factors (4 factors) | CRITICAL | ❌ |
| 6 | Missing annual kilometer data | CRITICAL | ❌ |
| 7 | Incorrect eligibility criteria | CRITICAL | ❌ |

---

## CURRENT vs REQUIRED COMPARISON

### **Current State**:
```javascript
// TRA050: Simple boolean check
calculateTRA050Eligibility(vehicle) {
    return (tipo === 'TURISMO' || peso <= 3500) || random()
}

// CAE Value: Random estimation
estimated_cae_eur = random(500, 2000)
```

### **Required Implementation**:
```javascript
// TRA050: Complex old→new vehicle pairing
calculateTRA050Savings(oldVehicle, newVehicle) {
    // 1. Validate ownership > 1 year
    // 2. Verify old = combustion, new = electric
    // 3. Get CVA from IDAE or reference table
    // 4. Get CVN from IDAE or reference table
    // 5. Apply conversion factor (f)
    // 6. Get annual kilometers (L)
    // 7. Calculate: AETOTAL = ((CVA × f) - CVN) / 100 × L × 1
    // 8. Return scientific kWh/year savings
}
```

---

## EXAMPLE CALCULATION (REQUIRED)

### **Scenario**: Replace 2015 diesel Turismo with 2025 electric Turismo

**Data**:
- Old vehicle: 2015 SEAT Leon 1.6 TDI (diesel)
- CVA (old consumption): 6.99 L/100km (from Annex II table)
- f (diesel factor): 10 kWh/L
- New vehicle: 2025 Tesla Model 3 (electric)
- CVN (new consumption): 17.92 kWh/100km (from Annex II table)
- L (annual km): 13,073 km (M1 average)
- FP: 1

**Calculation**:
```
AETOTAL = ((CVA × f) - CVN) / 100km × L × FP
        = ((6.99 × 10) - 17.92) / 100 × 13,073 × 1
        = (69.9 - 17.92) / 100 × 13,073
        = 51.98 / 100 × 13,073
        = 0.5198 × 13,073
        = 6,794.15 kWh/year
```

**CAE Value**: 6,794 kWh × €0.12/kWh = **€815**

**Current Implementation Result**: Random between €500-€2,000 ❌

---

## RISK ASSESSMENT

### **Production Deployment Risk**: 🔴 **CRITICAL**

**Issues**:
1. ❌ Cannot generate official TRA050 forms
2. ❌ CAE values are random (inaccurate by 2-10×)
3. ❌ No proof of old vehicle disposal tracking
4. ❌ No ownership duration verification
5. ❌ Cannot distinguish combustion vs electric vehicles
6. ❌ Eligibility logic doesn't match official requirements
7. ❌ No audit trail for CAE submissions

**Regulatory Compliance**: ❌ **NON-COMPLIANT**

---

## RECOMMENDED ACTIONS

### **Priority 1: Core Formula Implementation**
1. Implement official AETOTAL formula
2. Add fuel conversion factors table (4 entries)
3. Add old vehicle consumption table (17 entries)
4. Add new vehicle consumption table (9 entries)
5. Add annual kilometer data (reuse TRA010 Annex III)

### **Priority 2: Vehicle Pairing Logic**
1. Track old→new vehicle relationships
2. Verify combustion → electric transition
3. Check ownership duration (> 1 year)
4. Validate disposal proof

### **Priority 3: IDAE Integration**
1. API integration for CVA lookup
2. API integration for CVN lookup
3. Fallback to reference tables when API fails

### **Priority 4: Form Generation**
1. Generate official TRA050 CAE forms
2. Track required documentation
3. Implement audit trail

---

## ESTIMATED EFFORT

**Time Required**: 5-8 days  
**Complexity**: High (requires vehicle pairing logic)  
**Priority**: Critical (TRA050 is completely non-functional)

---

**Report Generated**: 2026-02-06  
**Status**: CRITICAL - IMMEDIATE ACTION REQUIRED
