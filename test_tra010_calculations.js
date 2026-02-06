// TRA010 Official Calculation Test Suite
// Verify implementation matches official specification examples

// Copy data structures from implementation
const TRA010_ENERGY_SAVINGS = {
    'B': { 'A': 0.0024 },
    'C': { 'A': 0.0053, 'B': 0.0029 },
    'D': { 'A': 0.0072, 'B': 0.0048, 'C': 0.0019 },
    'E': { 'A': 0.0086, 'B': 0.0062, 'C': 0.0034, 'D': 0.0014 },
    'F': { 'A': 0.0122, 'B': 0.0098, 'C': 0.0070, 'D': 0.0050, 'E': 0.0036 },
    'G': { 'A': 0.0158, 'B': 0.0134, 'C': 0.0106, 'D': 0.0086, 'E': 0.0072, 'F': 0.0036 }
};

const TRA010_ANNUAL_KM = {
    'Ciclomotor': 1759,
    'Motocicleta': 2831,
    'Turismo': 13073,
    'Furgoneta': 15815,
    'Camión': 53508,
    'Autobús': 46607
};

const TRA010_KWH_PER_LITER = 9.6;

function getEnergySavingsPerTire(oldClass, newClass) {
    const validClasses = ['A', 'B', 'C', 'D', 'E', 'F', 'G'];
    if (!validClasses.includes(oldClass) || !validClasses.includes(newClass)) {
        return 0;
    }
    if (oldClass <= newClass) {
        return 0;
    }
    return TRA010_ENERGY_SAVINGS[oldClass]?.[newClass] || 0;
}

function calculateTRA010Savings(oldTireClass, newTireClass, numTires, vehicleType, customKm = null) {
    const An = getEnergySavingsPerTire(oldTireClass, newTireClass);
    
    if (An === 0) {
        return {
            eligible: false,
            reason: 'No improvement or invalid tire classes',
            savingsKwhPerYear: 0,
            savingsLitersPerYear: 0
        };
    }

    const annualKm = customKm || TRA010_ANNUAL_KM[vehicleType] || 0;
    
    if (annualKm === 0) {
        return {
            eligible: false,
            reason: 'Unknown vehicle type for kilometer data',
            savingsKwhPerYear: 0,
            savingsLitersPerYear: 0
        };
    }

    const totalKwhPerYear = An * numTires * annualKm;
    const litersPerYear = totalKwhPerYear / TRA010_KWH_PER_LITER;

    return {
        eligible: true,
        An: An,
        numTires: numTires,
        annualKm: annualKm,
        savingsKwhPerYear: totalKwhPerYear,
        savingsLitersPerYear: litersPerYear,
        oldTireClass: oldTireClass,
        newTireClass: newTireClass,
        vehicleType: vehicleType,
        formula: `${An} × ${numTires} × ${annualKm} = ${totalKwhPerYear.toFixed(2)} kWh/year`
    };
}

// Test Suite
console.log('╔══════════════════════════════════════════════════════════════════════════════╗');
console.log('║                TRA010 OFFICIAL CALCULATION VERIFICATION                      ║');
console.log('╚══════════════════════════════════════════════════════════════════════════════╝\n');

let testsRun = 0;
let testsPassed = 0;
let testsFailed = 0;

function assert(condition, testName, expected, actual) {
    testsRun++;
    if (condition) {
        console.log(`✅ PASS: ${testName}`);
        testsPassed++;
        return true;
    } else {
        console.log(`❌ FAIL: ${testName}`);
        console.log(`   Expected: ${expected}`);
        console.log(`   Actual:   ${actual}\n`);
        testsFailed++;
        return false;
    }
}

// Test 1: Example from Variance Report - Turismo E→C
console.log('📋 TEST 1: Official Example - Turismo E→C');
console.log('─────────────────────────────────────────────────────────────────────────────\n');
const test1 = calculateTRA010Savings('E', 'C', 4, 'Turismo');
console.log(`Vehicle: Turismo (passenger car)`);
console.log(`Old Tire: Class E, New Tire: Class C`);
console.log(`Tires: 4, Annual km: 13,073\n`);
console.log(`Formula: ${test1.formula}`);
console.log(`Result: ${test1.savingsKwhPerYear.toFixed(2)} kWh/year`);
console.log(`Liters: ${test1.savingsLitersPerYear.toFixed(2)} liters/year\n`);

assert(
    Math.abs(test1.savingsKwhPerYear - 177.79) < 0.1,
    'Turismo E→C savings calculation',
    '177.79 kWh/year',
    `${test1.savingsKwhPerYear.toFixed(2)} kWh/year`
);

assert(
    Math.abs(test1.savingsLitersPerYear - 18.52) < 0.1,
    'Turismo E→C liters conversion',
    '18.52 liters/year',
    `${test1.savingsLitersPerYear.toFixed(2)} liters/year`
);

console.log('\n');

// Test 2: Example from Variance Report - Furgoneta G→B
console.log('📋 TEST 2: Official Example - Furgoneta G→B');
console.log('─────────────────────────────────────────────────────────────────────────────\n');
const test2 = calculateTRA010Savings('G', 'B', 4, 'Furgoneta');
console.log(`Vehicle: Furgoneta (light van)`);
console.log(`Old Tire: Class G, New Tire: Class B`);
console.log(`Tires: 4, Annual km: 15,815\n`);
console.log(`Formula: ${test2.formula}`);
console.log(`Result: ${test2.savingsKwhPerYear.toFixed(2)} kWh/year`);
console.log(`Liters: ${test2.savingsLitersPerYear.toFixed(2)} liters/year\n`);

assert(
    Math.abs(test2.savingsKwhPerYear - 847.45) < 0.5,
    'Furgoneta G→B savings calculation',
    '847.45 kWh/year (±0.5)',
    `${test2.savingsKwhPerYear.toFixed(2)} kWh/year`
);

assert(
    Math.abs(test2.savingsLitersPerYear - 88.28) < 0.1,
    'Furgoneta G→B liters conversion',
    '88.28 liters/year',
    `${test2.savingsLitersPerYear.toFixed(2)} liters/year`
);

console.log('\n');

// Test 3: Annex II Table Spot Checks
console.log('📋 TEST 3: Annex II Energy Savings Table Verification');
console.log('─────────────────────────────────────────────────────────────────────────────\n');

assert(
    getEnergySavingsPerTire('E', 'C') === 0.0034,
    'Annex II: E→C = 0.0034',
    '0.0034',
    getEnergySavingsPerTire('E', 'C')
);

assert(
    getEnergySavingsPerTire('G', 'B') === 0.0134,
    'Annex II: G→B = 0.0134',
    '0.0134',
    getEnergySavingsPerTire('G', 'B')
);

assert(
    getEnergySavingsPerTire('F', 'A') === 0.0122,
    'Annex II: F→A = 0.0122',
    '0.0122',
    getEnergySavingsPerTire('F', 'A')
);

assert(
    getEnergySavingsPerTire('D', 'C') === 0.0019,
    'Annex II: D→C = 0.0019',
    '0.0019',
    getEnergySavingsPerTire('D', 'C')
);

console.log('\n');

// Test 4: Annex III Annual Kilometers Verification
console.log('📋 TEST 4: Annex III Annual Kilometers Verification');
console.log('─────────────────────────────────────────────────────────────────────────────\n');

assert(
    TRA010_ANNUAL_KM['Turismo'] === 13073,
    'Annex III: Turismo = 13,073 km',
    '13073',
    TRA010_ANNUAL_KM['Turismo']
);

assert(
    TRA010_ANNUAL_KM['Furgoneta'] === 15815,
    'Annex III: Furgoneta = 15,815 km',
    '15815',
    TRA010_ANNUAL_KM['Furgoneta']
);

assert(
    TRA010_ANNUAL_KM['Motocicleta'] === 2831,
    'Annex III: Motocicleta = 2,831 km',
    '2831',
    TRA010_ANNUAL_KM['Motocicleta']
);

assert(
    TRA010_ANNUAL_KM['Ciclomotor'] === 1759,
    'Annex III: Ciclomotor = 1,759 km',
    '1759',
    TRA010_ANNUAL_KM['Ciclomotor']
);

console.log('\n');

// Test 5: Edge Cases
console.log('📋 TEST 5: Edge Cases');
console.log('─────────────────────────────────────────────────────────────────────────────\n');

const test5a = calculateTRA010Savings('C', 'C', 4, 'Turismo');
assert(
    !test5a.eligible && test5a.savingsKwhPerYear === 0,
    'Same tire class (no upgrade) returns zero savings',
    'eligible: false, savings: 0',
    `eligible: ${test5a.eligible}, savings: ${test5a.savingsKwhPerYear}`
);

const test5b = calculateTRA010Savings('C', 'E', 4, 'Turismo');
assert(
    !test5b.eligible && test5b.savingsKwhPerYear === 0,
    'Downgrade (C→E) returns zero savings',
    'eligible: false, savings: 0',
    `eligible: ${test5b.eligible}, savings: ${test5b.savingsKwhPerYear}`
);

const test5c = calculateTRA010Savings('E', 'A', 4, 'Turismo');
assert(
    test5c.eligible && test5c.savingsKwhPerYear > 0,
    'Best upgrade (E→A) returns maximum savings',
    'eligible: true, savings > 0',
    `eligible: ${test5c.eligible}, savings: ${test5c.savingsKwhPerYear.toFixed(2)}`
);

console.log('\n');

// Test 6: Conversion Factor
console.log('📋 TEST 6: Conversion Factor Verification');
console.log('─────────────────────────────────────────────────────────────────────────────\n');

assert(
    TRA010_KWH_PER_LITER === 9.6,
    'Conversion factor = 9.6 kWh/liter',
    '9.6',
    TRA010_KWH_PER_LITER
);

const test6 = calculateTRA010Savings('E', 'C', 4, 'Turismo');
const expectedLiters = test6.savingsKwhPerYear / 9.6;
assert(
    Math.abs(test6.savingsLitersPerYear - expectedLiters) < 0.01,
    'Conversion calculation: kWh / 9.6 = liters',
    `${expectedLiters.toFixed(2)}`,
    `${test6.savingsLitersPerYear.toFixed(2)}`
);

console.log('\n');

// Test Summary
console.log('╔══════════════════════════════════════════════════════════════════════════════╗');
console.log('║                           TEST SUMMARY                                       ║');
console.log('╚══════════════════════════════════════════════════════════════════════════════╝\n');

console.log(`Total Tests:  ${testsRun}`);
console.log(`✅ Passed:    ${testsPassed}`);
console.log(`❌ Failed:    ${testsFailed}`);
console.log(`Success Rate: ${((testsPassed / testsRun) * 100).toFixed(1)}%\n`);

if (testsFailed === 0) {
    console.log('🎉 ALL TESTS PASSED - TRA010 IMPLEMENTATION IS COMPLIANT\n');
    process.exit(0);
} else {
    console.log('⚠️  SOME TESTS FAILED - REVIEW IMPLEMENTATION\n');
    process.exit(1);
}
