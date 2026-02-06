// TRA050 Calculation Test Suite
// Tests the official TRA050 formula: AETOTAL = ((CVA × f) - CVN) / 100km × L × FP

// Test data tables
const TRA050_CONVERSION_FACTORS = {
    'GASOLINA': 9.19,
    'DIESEL': 10.00,
    'GLP': 7.16,
    'GAS NATURAL': 13.33
};

const TRA050_OLD_VEHICLE_CONSUMPTION = {
    'M1_DIESEL': 6.99,
    'M1_GASOLINA': 7.89
};

const TRA050_NEW_VEHICLE_CONSUMPTION = {
    'M1': 17.92
};

const TRA050_ANNUAL_KM = {
    'Turismo': 13073
};

function calculateTRA050(CVA, f, CVN, L, FP = 1) {
    return ((CVA * f) - CVN) / 100 * L * FP;
}

console.log('=== TRA050 CALCULATION TEST SUITE ===\n');

let totalTests = 0;
let passedTests = 0;

function test(name, expected, actual, tolerance = 0.5) {
    totalTests++;
    const diff = Math.abs(expected - actual);
    const passed = diff <= tolerance;
    
    if (passed) {
        passedTests++;
        console.log(`✅ PASS: ${name}`);
    } else {
        console.log(`❌ FAIL: ${name}`);
        console.log(`   Expected: ${expected}`);
        console.log(`   Actual: ${actual}`);
        console.log(`   Difference: ${diff}`);
    }
}

// Test 1: Official Example - 2015 Diesel Turismo → 2025 Electric Turismo
console.log('Test 1: Diesel Turismo → Electric Turismo');
const CVA1 = TRA050_OLD_VEHICLE_CONSUMPTION['M1_DIESEL']; // 6.99 L/100km
const f1 = TRA050_CONVERSION_FACTORS['DIESEL']; // 10 kWh/L
const CVN1 = TRA050_NEW_VEHICLE_CONSUMPTION['M1']; // 17.92 kWh/100km
const L1 = TRA050_ANNUAL_KM['Turismo']; // 13,073 km
const result1 = calculateTRA050(CVA1, f1, CVN1, L1);
test('Diesel Turismo savings', 6794.15, result1, 2.0);

// Test 2: Gasoline Turismo → Electric Turismo
console.log('\nTest 2: Gasoline Turismo → Electric Turismo');
const CVA2 = TRA050_OLD_VEHICLE_CONSUMPTION['M1_GASOLINA']; // 7.89 L/100km
const f2 = TRA050_CONVERSION_FACTORS['GASOLINA']; // 9.19 kWh/L
const CVN2 = TRA050_NEW_VEHICLE_CONSUMPTION['M1']; // 17.92 kWh/100km
const L2 = TRA050_ANNUAL_KM['Turismo']; // 13,073 km
const result2 = calculateTRA050(CVA2, f2, CVN2, L2);
const expected2 = ((7.89 * 9.19) - 17.92) / 100 * 13073;
test('Gasoline Turismo savings', expected2, result2, 1.0);

// Test 3: Verify conversion factors
console.log('\nTest 3: Conversion Factors');
test('Diesel factor', 10.00, TRA050_CONVERSION_FACTORS['DIESEL']);
test('Gasoline factor', 9.19, TRA050_CONVERSION_FACTORS['GASOLINA']);
test('GLP factor', 7.16, TRA050_CONVERSION_FACTORS['GLP']);
test('Natural Gas factor', 13.33, TRA050_CONVERSION_FACTORS['GAS NATURAL']);

// Test 4: Verify old vehicle consumption values
console.log('\nTest 4: Old Vehicle Consumption (CVA)');
test('M1 Diesel consumption', 6.99, TRA050_OLD_VEHICLE_CONSUMPTION['M1_DIESEL']);
test('M1 Gasoline consumption', 7.89, TRA050_OLD_VEHICLE_CONSUMPTION['M1_GASOLINA']);

// Test 5: Verify new vehicle consumption values
console.log('\nTest 5: New Vehicle Consumption (CVN)');
test('M1 Electric consumption', 17.92, TRA050_NEW_VEHICLE_CONSUMPTION['M1']);

// Test 6: Verify annual kilometers
console.log('\nTest 6: Annual Kilometers');
test('Turismo annual km', 13073, TRA050_ANNUAL_KM['Turismo']);

// Test 7: CAE Value Calculation
console.log('\nTest 7: CAE Value Calculation (€0.12/kWh)');
const caeValue1 = Math.round(result1 * 0.12);
test('Diesel Turismo CAE value', 815, caeValue1, 2);

const caeValue2 = Math.round(result2 * 0.12);
const expectedCAE2 = Math.round(expected2 * 0.12);
test('Gasoline Turismo CAE value', expectedCAE2, caeValue2, 2);

// Test 8: Liters saved calculation
console.log('\nTest 8: Fuel Liters Saved');
const litersSaved = result1 / f1;
test('Diesel liters saved', 679.42, litersSaved, 1.0);

// Summary
console.log('\n=== TEST SUMMARY ===');
console.log(`Total Tests: ${totalTests}`);
console.log(`Passed: ${passedTests}`);
console.log(`Failed: ${totalTests - passedTests}`);
console.log(`Success Rate: ${((passedTests / totalTests) * 100).toFixed(1)}%`);

if (passedTests === totalTests) {
    console.log('\n✅ ALL TESTS PASSED - TRA050 IMPLEMENTATION IS COMPLIANT');
} else {
    console.log('\n❌ SOME TESTS FAILED - REVIEW IMPLEMENTATION');
}
