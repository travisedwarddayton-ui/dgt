#!/usr/bin/env python3
"""
TRA Processing Validation Script
Checks if TRA010 and TRA020 are being evaluated during PDF uploads
"""

from pymongo import MongoClient
import json
from datetime import datetime

MONGO_URI = 'REDACTED_DB_URL'

def validate_tra_processing():
    """Validate that all 3 TRA measures are being processed"""
    
    print("="*60)
    print("TRA PROCESSING VALIDATION")
    print("="*60)
    print()
    
    # Connect to database
    client = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=False)
    db = client['cae_spain']
    
    # Check collection counts
    print("📊 COLLECTION COUNTS")
    print("-" * 60)
    
    vehicles_count = db['vehicles'].count_documents({})
    tra050_count = db['tra050_analysis'].count_documents({})
    tra010_count = db['tra010_analysis'].count_documents({})
    tra020_count = db['tra020_analysis'].count_documents({})
    
    print(f"Vehicles:       {vehicles_count}")
    print(f"TRA050 Records: {tra050_count}")
    print(f"TRA010 Records: {tra010_count}")
    print(f"TRA020 Records: {tra020_count}")
    print()
    
    # Validation checks
    print("✅ VALIDATION CHECKS")
    print("-" * 60)
    
    checks_passed = 0
    total_checks = 4
    
    # Check 1: Vehicles exist
    if vehicles_count > 0:
        print(f"✅ Check 1: Vehicles uploaded ({vehicles_count} records)")
        checks_passed += 1
    else:
        print("❌ Check 1: No vehicles in database - upload a PDF first")
    
    # Check 2: TRA050 evaluated
    if tra050_count > 0:
        print(f"✅ Check 2: TRA050 evaluated ({tra050_count} records)")
        checks_passed += 1
    else:
        print("❌ Check 2: No TRA050 analysis - code not working")
    
    # Check 3: TRA010 evaluated
    if tra010_count > 0:
        print(f"✅ Check 3: TRA010 evaluated ({tra010_count} records)")
        checks_passed += 1
    else:
        print("⚠️  Check 3: No TRA010 analysis - needs new upload after fix")
    
    # Check 4: TRA020 evaluated
    if tra020_count > 0:
        print(f"✅ Check 4: TRA020 evaluated ({tra020_count} records)")
        checks_passed += 1
    else:
        print("⚠️  Check 4: No TRA020 analysis - needs new upload after fix")
    
    print()
    print(f"Score: {checks_passed}/{total_checks} checks passed")
    print()
    
    # Sample data from each collection
    if tra050_count > 0:
        print("📋 TRA050 SAMPLE")
        print("-" * 60)
        sample = db['tra050_analysis'].find_one({}, {
            'matricula': 1, 
            'eligible': 1, 
            'estimated_cae_value_eur': 1,
            'estimated_kwh_savings': 1,
            'reasons': 1,
            'analysis_date': 1
        })
        print(json.dumps(sample, default=str, indent=2))
        print()
    
    if tra010_count > 0:
        print("📋 TRA010 SAMPLE")
        print("-" * 60)
        sample = db['tra010_analysis'].find_one({}, {
            'matricula': 1, 
            'eligible': 1, 
            'estimated_cae_value_eur': 1,
            'estimated_kwh_savings': 1,
            'reasons': 1,
            'analysis_date': 1
        })
        print(json.dumps(sample, default=str, indent=2))
        print()
    
    if tra020_count > 0:
        print("📋 TRA020 SAMPLE")
        print("-" * 60)
        sample = db['tra020_analysis'].find_one({}, {
            'matricula': 1, 
            'eligible': 1, 
            'estimated_cae_value_eur': 1,
            'estimated_kwh_savings': 1,
            'reasons': 1,
            'analysis_date': 1
        })
        print(json.dumps(sample, default=str, indent=2))
        print()
    
    # Check for matching matriculas
    if vehicles_count > 0:
        print("🔍 CONSISTENCY CHECK")
        print("-" * 60)
        
        # Get all vehicle matriculas
        vehicles = list(db['vehicles'].find({}, {'matricula': 1, 'session_id': 1}))
        print(f"Found {len(vehicles)} vehicles")
        
        for vehicle in vehicles[:5]:  # Check first 5
            matricula = vehicle['matricula']
            session_id = vehicle.get('session_id', 'unknown')
            
            has_tra050 = db['tra050_analysis'].count_documents({'matricula': matricula}) > 0
            has_tra010 = db['tra010_analysis'].count_documents({'matricula': matricula}) > 0
            has_tra020 = db['tra020_analysis'].count_documents({'matricula': matricula}) > 0
            
            tra050_icon = "✅" if has_tra050 else "❌"
            tra010_icon = "✅" if has_tra010 else "❌"
            tra020_icon = "✅" if has_tra020 else "❌"
            
            print(f"{matricula:15} | TRA050: {tra050_icon} | TRA010: {tra010_icon} | TRA020: {tra020_icon} | Session: {session_id[:20]}")
        
        print()
    
    # Final verdict
    print("="*60)
    print("🎯 VERDICT")
    print("="*60)
    
    if checks_passed == total_checks:
        print("✅ ALL CHECKS PASSED - All 3 TRA measures are being evaluated!")
    elif tra050_count > 0 and (tra010_count == 0 or tra020_count == 0):
        print("⚠️  PARTIAL - TRA050 works, but TRA010/TRA020 need new upload")
        print("   Action: Upload a NEW PDF file to trigger full evaluation")
    elif vehicles_count == 0:
        print("⚠️  NO DATA - Upload a PDF file first to test")
    else:
        print("❌ ISSUES DETECTED - Check code and server logs")
    
    print()
    print("Run this script again after uploading a NEW PDF to verify the fix.")
    print()

if __name__ == "__main__":
    try:
        validate_tra_processing()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
