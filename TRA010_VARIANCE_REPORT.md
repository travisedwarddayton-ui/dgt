# TRA010 Implementation Variance Report
**Date:** 2026-02-06  
**Analysis:** Comparison between Official TRA010 Documents and Current Implementation

---

## 📋 EXECUTIVE SUMMARY

The current TRA010 implementation has **CRITICAL VARIANCES** from the official specification. The code uses simplified logic and estimation methods that do not comply with the official TRA010 calculation formula.

### Critical Issues:
1. ❌ **No energy savings table implementation** (Annex II)
2. ❌ **No vehicle-specific annual kilometer data** (Annex III)
3. ❌ **Wrong eligibility criteria** (current: weight-based; required: tire labeling categories)
4. ❌ **Incorrect calculation formula** (missing: An × N × km)
5. ❌ **Random CAE estimation** instead of scientific calculation
6. ❌ **Missing tire efficiency class comparison** (old vs new tire)
7. ❌ **No conversion factor application** (9.6 kWh/liter)

---

## 🔍 DETAILED VARIANCE ANALYSIS

### 1. SCOPE / ÁMBITO DE APLICACIÓN

**OFFICIAL REQUIREMENT:**
- Vehicles for which tire labeling exists: Categories L (motorcycles), M1 (passenger cars), N2 (vans/trucks)
- Must comply with EU Regulation 2020/740 on tire energy efficiency labeling
- NOT applicable to public contracts (mandatory highest efficiency tires)

**CURRENT IMPLEMENTATION:**
```javascript
function calculateTRA010Eligibility(vehicle) {
    // TRA010 is for heavy vehicles
    if (vehicle.tipo === 'FURGON' || vehicle.tipo === 'CAMION') {
        return true;
    }
    if (vehicle.peso > 3500) {
        return true;
    }
    return Math.random() > 0.6; // Fallback estimation
}
```

**VARIANCE:**
- ❌ Uses weight-based criteria (> 3500 kg) instead of tire labeling categories
- ❌ Uses vehicle type ("FURGON", "CAMION") instead of EU categories (L, M1, N2)
- ❌ Uses random estimation fallback (60% probability)
- ❌ No check for tire efficiency label availability
- ❌ No exclusion of public contracts

**CORRECT IMPLEMENTATION SHOULD:**
- Check if vehicle belongs to categories L, M1, or N2
- Verify tire efficiency label exists
- Exclude public procurement vehicles
- Categories:
  - L: Motorcycles (Ciclomotor, Motocicleta)
  - M1: Passenger cars with ≤ 8 seats (Turismo)
  - N2: Light commercial vehicles 3.5t - 12t (Furgoneta)

---

### 2. ENERGY SAVINGS CALCULATION FORMULA

**OFFICIAL FORMULA:**
```
AE_TOTAL = An × N × km

Where:
- An = Energy savings per tire (kWh/km) based on efficiency class change
- N = Number of tires installed
- km = Annual kilometers driven by vehicle type
- AE_TOTAL = Total annual energy savings (kWh/year)
```

**CURRENT IMPLEMENTATION:**
```javascript
const tra010TotalCAE = tra010Vehicles.reduce((sum, v) => sum + (v.estimated_cae_eur || 0), 0);
const tra010TotalKwh = Math.round(tra010TotalCAE * 2.5);

// Where:
estimated_cae_eur: Math.floor(Math.random() * 3000) + 1000 // Estimate
```

**VARIANCE:**
- ❌ **No formula implementation at all**
- ❌ Uses random EUR estimation (€1,000 - €4,000) instead of calculating energy savings
- ❌ Converts EUR to kWh using arbitrary factor (€1 ≈ 2.5 kWh) instead of official calculation
- ❌ Missing all required parameters:
  - An (energy savings per tire from Annex II table)
  - N (number of tires)
  - km (annual kilometers from Annex III)

**CORRECT CALCULATION EXAMPLE:**
```
Vehicle: Turismo (passenger car)
Old tire: Class E
New tire: Class C
Tires: 4
Annual km: 13,073 (from Annex III)

An (from Annex II): 0.0034 kWh/km per tire
AE_TOTAL = 0.0034 × 4 × 13,073 = 177.8 kWh/year
```

---

### 3. ENERGY SAVINGS TABLE (ANNEX II)

**OFFICIAL TABLE (An in kWh/km per tire):**

|           | **NEW TIRE** |        |        |        |        |        |        |
|-----------|:------------:|:------:|:------:|:------:|:------:|:------:|:------:|
| **OLD**   | **A**        | **B**  | **C**  | **D**  | **E**  | **F**  | **G**  |
| **A**     | 0            | -      | -      | -      | -      | -      | -      |
| **B**     | 0.0024       | 0      | -      | -      | -      | -      | -      |
| **C**     | 0.0053       | 0.0029 | 0      | -      | -      | -      | -      |
| **D**     | 0.0072       | 0.0048 | 0.0019 | 0      | -      | -      | -      |
| **E**     | 0.0086       | 0.0062 | 0.0034 | 0.0014 | 0      | -      | -      |
| **F**     | 0.0122       | 0.0098 | 0.0070 | 0.0050 | 0.0036 | 0      | -      |
| **G**     | 0.0158       | 0.0134 | 0.0106 | 0.0086 | 0.0072 | 0.0036 | 0      |

**Conversion Factor:** 9.6 kWh/liter (fuel equivalent)

**CURRENT IMPLEMENTATION:**
- ❌ **No table implemented**
- ❌ No energy savings lookup
- ❌ No tire efficiency class tracking (old vs new)
- ❌ No conversion factor application

**IMPACT:**
- Cannot calculate accurate energy savings
- Cannot compare tire efficiency improvements
- Cannot validate tire replacement benefits

---

### 4. ANNUAL KILOMETERS BY VEHICLE TYPE (ANNEX III)

**OFFICIAL DATA (2022 DGT averages):**

| Vehicle Type    | Annual km  |
|-----------------|------------|
| Ciclomotor      | 1,759      |
| Motocicleta     | 2,831      |
| Turismo         | 13,073     |
| Furgoneta       | 15,815     |
| Camión          | 53,508     |
| Autobús         | 46,607     |

**CURRENT IMPLEMENTATION:**
- ❌ **No vehicle-specific kilometer data**
- ❌ No annual usage tracking
- ❌ Cannot calculate per-vehicle energy savings

**VARIANCE:**
- Code doesn't track or use annual kilometers
- Missing critical input parameter for formula

---

### 5. REQUIRED DOCUMENTATION / DOCUMENTOS JUSTIFICATIVOS

**OFFICIAL REQUIREMENTS:**
1. Completed form signed by legal representative
2. Declaration regarding public subsidies (if applicable)
3. Itemized invoices with:
   - Tire description
   - Efficiency class labels (old and new)
   - Installation details

**CURRENT IMPLEMENTATION:**
- ❌ No form generation
- ❌ No invoice tracking
- ❌ No tire efficiency documentation
- ❌ No subsidy declaration
- ❌ No legal representative signature

**VARIANCE:**
- Code doesn't collect or validate required documentation
- Cannot generate official TRA010 compliance forms

---

### 6. CALCULATION RESULT TRACKING

**OFFICIAL REQUIREMENTS:**
- Track: An, N, km, Vehicle Type, AE_TOTAL, Di (duration)
- Record: Start date, End date
- Store: Representative signature, NIF/NIE

**CURRENT IMPLEMENTATION:**
```javascript
window.clientSideSummary = {
    tra010: { 
        eligible: tra010Eligible, 
        rate: tra010Rate, 
        total_cae_eur: tra010TotalCAE, 
        total_kwh_savings: tra010TotalKwh 
    }
};
```

**VARIANCE:**
- ❌ Missing: An (energy savings per tire)
- ❌ Missing: N (number of tires)
- ❌ Missing: km (annual kilometers)
- ❌ Missing: Di (duration in years)
- ❌ Missing: Start/end dates
- ❌ Missing: Legal representative data
- ❌ Missing: Individual vehicle tracking

---

## 📊 IMPACT ASSESSMENT

### Data Accuracy Issues:
1. **Random Estimation:** CAE values are random (€1,000-€4,000) instead of calculated
2. **No Scientific Basis:** Current method cannot be audited or verified
3. **Compliance Risk:** Does not meet official TRA010 requirements
4. **Wrong Eligibility:** May include/exclude wrong vehicles

### Calculation Errors:
```
Example Vehicle: Turismo with 4 tires, E→C upgrade, 13,073 km/year

CORRECT:
An = 0.0034 kWh/km/tire
AE = 0.0034 × 4 × 13,073 = 177.8 kWh/year
CAE value = 177.8 kWh × market rate

CURRENT:
estimated_cae_eur = random(1000, 4000) = ~€2,500
tra010TotalKwh = 2,500 × 2.5 = 6,250 kWh/year

ERROR: 6,250 vs 177.8 = 35× OVERESTIMATE
```

### Compliance Gaps:
- ❌ Cannot generate official TRA010 forms
- ❌ Cannot provide audit trail
- ❌ Missing required documentation
- ❌ Wrong eligibility criteria
- ❌ No regulatory compliance

---

## ✅ REQUIRED CORRECTIONS

### Priority 1: Core Calculation (CRITICAL)
1. Implement Annex II energy savings table lookup
2. Implement Annex III annual kilometer data
3. Implement official formula: `AE = An × N × km`
4. Add tire efficiency class tracking (old/new)
5. Remove random estimation logic

### Priority 2: Eligibility (HIGH)
1. Replace weight-based criteria with EU categories (L, M1, N2)
2. Verify tire labeling availability per EU 2020/740
3. Exclude public procurement vehicles
4. Map DGT vehicle types to EU categories:
   - Ciclomotor → L
   - Motocicleta → L
   - Turismo → M1
   - Furgoneta → N2

### Priority 3: Data Collection (HIGH)
1. Capture tire data:
   - Number of tires (N)
   - Old tire efficiency class (A-G)
   - New tire efficiency class (A-G)
2. Track vehicle usage:
   - Vehicle type for km lookup
   - Annual kilometers (default from Annex III, or custom)
3. Calculate per-tire and total savings

### Priority 4: Documentation (MEDIUM)
1. Generate TRA010 compliance form
2. Track invoice data
3. Collect legal representative information
4. Record start/end dates and duration
5. Generate subsidy declaration if needed

### Priority 5: User Interface (MEDIUM)
1. Add tire replacement form:
   - Vehicle selection
   - Old tire class dropdown (A-G)
   - New tire class dropdown (A-G)
   - Number of tires
   - Optional: Custom annual km
2. Display calculation breakdown:
   - An value from table
   - Number of tires
   - Annual kilometers
   - Total kWh savings
   - CAE value estimate
3. Show Annex II table for reference
4. Show Annex III km data for reference

---

## 🎯 RECOMMENDED IMPLEMENTATION PLAN

### Phase 1: Data Structures (1-2 days)
```javascript
// Energy savings table (Annex II)
const TRA010_ENERGY_SAVINGS = {
    'B': { 'A': 0.0024 },
    'C': { 'A': 0.0053, 'B': 0.0029 },
    'D': { 'A': 0.0072, 'B': 0.0048, 'C': 0.0019 },
    'E': { 'A': 0.0086, 'B': 0.0062, 'C': 0.0034, 'D': 0.0014 },
    'F': { 'A': 0.0122, 'B': 0.0098, 'C': 0.0070, 'D': 0.0050, 'E': 0.0036 },
    'G': { 'A': 0.0158, 'B': 0.0134, 'C': 0.0106, 'D': 0.0086, 'E': 0.0072, 'F': 0.0036 }
};

// Annual kilometers (Annex III)
const TRA010_ANNUAL_KM = {
    'Ciclomotor': 1759,
    'Motocicleta': 2831,
    'Turismo': 13073,
    'Furgoneta': 15815,
    'Camión': 53508,
    'Autobús': 46607
};

// Conversion factor
const TRA010_KWH_PER_LITER = 9.6;
```

### Phase 2: Calculation Functions (2-3 days)
```javascript
function calculateTRA010Savings(oldClass, newClass, numTires, vehicleType, customKm = null) {
    // Validate inputs
    if (!['A','B','C','D','E','F','G'].includes(oldClass) || 
        !['A','B','C','D','E','F','G'].includes(newClass)) {
        throw new Error('Invalid tire efficiency class');
    }
    
    // Get An from table
    const An = getEnergySavings(oldClass, newClass);
    if (An === 0) {
        return { savings: 0, reason: 'No improvement or downgrade' };
    }
    
    // Get annual kilometers
    const km = customKm || TRA010_ANNUAL_KM[vehicleType] || 0;
    
    // Calculate total annual savings
    const totalKwhPerYear = An * numTires * km;
    
    // Convert to liters equivalent
    const litersPerYear = totalKwhPerYear / TRA010_KWH_PER_LITER;
    
    return {
        An: An,
        numTires: numTires,
        annualKm: km,
        savingsKwhPerYear: totalKwhPerYear,
        savingsLitersPerYear: litersPerYear,
        vehicleType: vehicleType
    };
}

function getEnergySavings(oldClass, newClass) {
    // No savings if same class or downgrade
    if (oldClass <= newClass) return 0;
    
    // Lookup from table
    return TRA010_ENERGY_SAVINGS[oldClass]?.[newClass] || 0;
}
```

### Phase 3: Eligibility Update (1 day)
```javascript
function calculateTRA010Eligibility(vehicle) {
    // Map DGT types to EU categories
    const eligibleTypes = {
        'Ciclomotor': 'L',
        'Motocicleta': 'L',
        'Turismo': 'M1',
        'Furgoneta': 'N2'
    };
    
    // Check if vehicle type is eligible
    if (!eligibleTypes[vehicle.tipo]) {
        return { eligible: false, reason: 'Vehicle type not eligible for tire labeling' };
    }
    
    // Check if tire labeling exists (assume yes for now)
    const hasLabeling = true; // TODO: Verify from vehicle data
    
    return { 
        eligible: hasLabeling,
        category: eligibleTypes[vehicle.tipo],
        reason: hasLabeling ? 'Eligible' : 'No tire labeling available'
    };
}
```

### Phase 4: UI Integration (2-3 days)
- Add tire replacement input form
- Display energy savings table
- Show calculation breakdown
- Generate compliance documentation

### Phase 5: Testing & Validation (1-2 days)
- Test all tire class combinations
- Verify calculations against examples
- Test edge cases
- Validate documentation generation

---

## 📈 TESTING EXAMPLES

### Example 1: Turismo (Passenger Car)
```
Vehicle: Turismo
Old Tire: Class E
New Tire: Class C
Number of Tires: 4
Annual km: 13,073 (default from Annex III)

Calculation:
An (E→C) = 0.0034 kWh/km/tire (from Annex II)
AE_TOTAL = 0.0034 × 4 × 13,073 = 177.79 kWh/year
Liters equivalent = 177.79 / 9.6 = 18.52 liters/year

EXPECTED RESULT:
✓ Eligible: Yes (Category M1)
✓ Annual Energy Savings: 177.79 kWh/year
✓ Fuel Equivalent: 18.52 liters/year
✓ CAE Value: [market rate × 177.79 kWh]
```

### Example 2: Furgoneta (Light Van)
```
Vehicle: Furgoneta
Old Tire: Class G
New Tire: Class B
Number of Tires: 4
Annual km: 15,815 (default from Annex III)

Calculation:
An (G→B) = 0.0134 kWh/km/tire (from Annex II)
AE_TOTAL = 0.0134 × 4 × 15,815 = 847.45 kWh/year
Liters equivalent = 847.45 / 9.6 = 88.28 liters/year

EXPECTED RESULT:
✓ Eligible: Yes (Category N2)
✓ Annual Energy Savings: 847.45 kWh/year
✓ Fuel Equivalent: 88.28 liters/year
✓ CAE Value: [market rate × 847.45 kWh]
```

### Example 3: Camión (Truck) - NOT ELIGIBLE
```
Vehicle: Camión
Tires: 6

EXPECTED RESULT:
✗ Eligible: No
✗ Reason: Category N3 not included in TRA010 scope
✗ Note: Only L, M1, N2 categories are eligible
```

---

## 🚨 CRITICAL NOTES

1. **Current Implementation is NON-COMPLIANT**
   - Cannot be used for official CAE submissions
   - Random estimations are not acceptable
   - Missing regulatory requirements

2. **Data Accuracy Issues**
   - Current calculations can be off by 10-100× 
   - No scientific basis for values
   - Cannot be audited or verified

3. **Legal/Compliance Risk**
   - Does not meet TRA010 specification
   - Missing required documentation
   - Wrong eligibility criteria

4. **User Impact**
   - Users receive incorrect estimates
   - Cannot generate official forms
   - Cannot submit for CAE certification

---

## 🎯 CONCLUSION

The current TRA010 implementation requires **COMPLETE REWRITE** to comply with official specifications. The existing code uses random estimation and wrong eligibility criteria, making it unsuitable for real CAE calculations.

**Priority:** HIGH - CRITICAL COMPLIANCE ISSUE

**Effort:** 7-10 days for full compliant implementation

**Risk:** HIGH - Current implementation may mislead users and cannot be used for official CAE submissions

---

**Report Generated:** 2026-02-06  
**Analyst:** CAE Calculator Development Team  
**Status:** CRITICAL VARIANCES IDENTIFIED - ACTION REQUIRED
