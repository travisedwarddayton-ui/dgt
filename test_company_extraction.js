// Test Company Name Extraction Patterns

function extractCompanyName(text) {
    const lines = text.split('\n');
    
    console.log("=".repeat(80));
    console.log("Testing Company Name Extraction");
    console.log("=".repeat(80));
    console.log(`Total lines to scan: ${lines.length}`);
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        
        // Pattern 1: "Filiación: COMPANY NAME"
        if (line.includes('Filiación:') || line.includes('Filiacion:')) {
            console.log(`\n✅ PATTERN 1 MATCH (line ${i}): "${line}"`);
            const companyName = line.split(/Filiación:|Filiacion:/)[1]?.trim();
            if (companyName && companyName.length > 3) {
                const cleaned = companyName.split('Cotitulares')[0].trim();
                console.log(`   📤 Extracted: "${cleaned}"`);
                return cleaned;
            }
        }
        
        // Pattern 2: Line after "DATOS DEL TITULAR"
        if (line.includes('DATOS DEL TITULAR')) {
            console.log(`\n✅ PATTERN 2 MATCH (line ${i}): "${line}"`);
            if (i + 1 < lines.length) {
                const nextLine = lines[i + 1].trim();
                console.log(`   Next line: "${nextLine}"`);
                if (nextLine && nextLine.length > 3 && !nextLine.includes('Cotitulares')) {
                    console.log(`   📤 Extracted: "${nextLine}"`);
                    return nextLine;
                }
            }
        }
        
        // Pattern 3: "Nombre:" or "Razón Social:"
        if (line.includes('Nombre:') || line.includes('Razón Social:') || line.includes('Razon Social:')) {
            console.log(`\n✅ PATTERN 3 MATCH (line ${i}): "${line}"`);
            const companyName = line.split(/Nombre:|Razón Social:|Razon Social:/)[1]?.trim();
            if (companyName && companyName.length > 3) {
                console.log(`   📤 Extracted: "${companyName}"`);
                return companyName;
            }
        }
    }
    
    console.warn('\n⚠️ NO PATTERN MATCHED - Could not extract company name from PDF');
    console.log('   Using default: AyudasElectricas');
    return 'AyudasElectricas';
}

// Test with sample PDF text patterns
const testCases = [
    {
        name: "Pattern 1: Filiación with colon",
        text: "DATOS DEL TITULAR\nFiliación: PETIT FORESTIER ESPAÑA SL\nCotitulares: ---"
    },
    {
        name: "Pattern 2: DATOS DEL TITULAR on separate line",
        text: "DATOS DEL TITULAR\nPETIT FORESTIER ESPAÑA SL\nCotitulares: ---"
    },
    {
        name: "Pattern 3: Nombre field",
        text: "Titular\nNombre: PETIT FORESTIER ESPAÑA SL\nDomicilio: Madrid"
    }
];

console.log("\n" + "=".repeat(80));
console.log("RUNNING TEST CASES");
console.log("=".repeat(80));

testCases.forEach((testCase, index) => {
    console.log(`\n\n${"=".repeat(80)}`);
    console.log(`TEST ${index + 1}: ${testCase.name}`);
    console.log("=".repeat(80));
    const result = extractCompanyName(testCase.text);
    console.log(`\n✅ RESULT: "${result}"`);
    console.log(`   Expected: "PETIT FORESTIER ESPAÑA SL"`);
    console.log(`   Match: ${result === "PETIT FORESTIER ESPAÑA SL" ? "✅ YES" : "❌ NO"}`);
});
