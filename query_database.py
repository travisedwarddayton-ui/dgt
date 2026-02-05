#!/usr/bin/env python3
"""
CAE Calculator - Database Query Examples
Demonstrates how to query and retrieve CAE analysis data
"""

from pymongo import MongoClient
from datetime import datetime
import json

MONGO_URI = "REDACTED_DB_URL"
DB_NAME = "cae_spain"

def connect():
    """Connect to MongoDB"""
    client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
    return client[DB_NAME]

def query_all_vehicles(db):
    """Get all vehicles"""
    print("\n📋 ALL VEHICLES")
    print("=" * 80)
    
    vehicles = db['vehicles'].find()
    for v in vehicles:
        print(f"\n🚗 {v['matricula']}")
        print(f"   Marca/Modelo: {v.get('marca')} {v.get('modelo')}")
        print(f"   Tipo: {v.get('tipo_vehiculo')}")
        print(f"   Categoría: {v.get('categoria_vehiculo')}")
        print(f"   Combustible: {v.get('tipo_combustible')}")
        print(f"   Km anuales: {v.get('km_anuales_promedio', 'N/A')}")
        print(f"   Fecha matriculación: {v.get('fecha_matriculacion', 'N/A')}")

def query_eligible_vehicles(db):
    """Get TRA050 eligible vehicles"""
    print("\n✅ TRA050 ELIGIBLE VEHICLES")
    print("=" * 80)
    
    eligible = db['tra050_analysis'].find({'eligible': True}).sort('estimated_cae_value_eur', -1)
    
    total_value = 0
    total_kwh = 0
    
    for analysis in eligible:
        vehicle = analysis['vehicle_ref']
        total_value += analysis['estimated_cae_value_eur']
        total_kwh += analysis['estimated_kwh_savings']
        
        print(f"\n🚗 {analysis['matricula']}")
        print(f"   Vehicle: {vehicle.get('marca')} {vehicle.get('modelo')}")
        print(f"   Type: {vehicle.get('tipo_vehiculo')} ({vehicle.get('categoria_vehiculo')})")
        print(f"   Fuel: {vehicle.get('tipo_combustible')}")
        print(f"   Annual km: {vehicle.get('km_anuales_promedio', 'N/A')}")
        print(f"   💰 CAE Value: €{analysis['estimated_cae_value_eur']:,.2f}")
        print(f"   ⚡ Annual Savings: {analysis['estimated_kwh_savings']:,.0f} kWh")
        print(f"   Baseline: {analysis['baseline_consumption_kwh']:,.0f} kWh/year")
        print(f"   EV consumption: {analysis['replacement_consumption_kwh']:,.0f} kWh/year")
    
    print(f"\n" + "=" * 80)
    print(f"💰 TOTAL POTENTIAL CAE VALUE: €{total_value:,.2f}")
    print(f"⚡ TOTAL ANNUAL SAVINGS: {total_kwh:,.0f} kWh")
    print("=" * 80)

def query_not_eligible(db):
    """Get vehicles not eligible for TRA050"""
    print("\n❌ NOT ELIGIBLE FOR TRA050")
    print("=" * 80)
    
    not_eligible = db['tra050_analysis'].find({'eligible': False})
    
    for analysis in not_eligible:
        vehicle = analysis['vehicle_ref']
        print(f"\n🚗 {analysis['matricula']}")
        print(f"   Vehicle: {vehicle.get('marca')} {vehicle.get('modelo')}")
        print(f"   Reasons:")
        for reason in analysis['reasons']:
            print(f"      - {reason}")

def query_by_matricula(db, matricula: str):
    """Get detailed info for specific vehicle"""
    print(f"\n🔍 DETAILED INFO: {matricula}")
    print("=" * 80)
    
    vehicle = db['vehicles'].find_one({'matricula': matricula})
    if not vehicle:
        print(f"❌ Vehicle {matricula} not found")
        return
    
    # Pretty print vehicle data
    print("\n📄 Vehicle Data:")
    for key, value in vehicle.items():
        if key not in ['_id', 'historial_itv']:
            print(f"   {key}: {value}")
    
    # ITV history
    if 'historial_itv' in vehicle:
        print("\n📅 ITV History:")
        for itv in vehicle['historial_itv']:
            print(f"   {itv['fecha'].strftime('%d/%m/%Y')}: {itv['kilometros']:,} km")
    
    # TRA050 analysis
    analysis = db['tra050_analysis'].find_one({'matricula': matricula})
    if analysis:
        print("\n📊 TRA050 Analysis:")
        print(f"   Eligible: {'✅ Yes' if analysis['eligible'] else '❌ No'}")
        print(f"   Reasons: {', '.join(analysis['reasons'])}")
        if analysis['eligible']:
            print(f"   💰 CAE Value: €{analysis['estimated_cae_value_eur']:,.2f}")
            print(f"   ⚡ Annual Savings: {analysis['estimated_kwh_savings']:,.0f} kWh")

def get_summary_stats(db):
    """Get summary statistics"""
    print("\n📊 SUMMARY STATISTICS")
    print("=" * 80)
    
    total_vehicles = db['vehicles'].count_documents({})
    eligible_count = db['tra050_analysis'].count_documents({'eligible': True})
    not_eligible_count = db['tra050_analysis'].count_documents({'eligible': False})
    
    # Aggregate CAE value
    pipeline = [
        {'$match': {'eligible': True}},
        {'$group': {
            '_id': None,
            'total_cae_value': {'$sum': '$estimated_cae_value_eur'},
            'total_kwh_savings': {'$sum': '$estimated_kwh_savings'},
            'avg_cae_value': {'$avg': '$estimated_cae_value_eur'},
        }}
    ]
    
    agg_result = list(db['tra050_analysis'].aggregate(pipeline))
    
    print(f"\n📋 Fleet Overview:")
    print(f"   Total vehicles: {total_vehicles}")
    print(f"   TRA050 eligible: {eligible_count} ({eligible_count/total_vehicles*100:.1f}%)")
    print(f"   Not eligible: {not_eligible_count} ({not_eligible_count/total_vehicles*100:.1f}%)")
    
    if agg_result:
        stats = agg_result[0]
        print(f"\n💰 CAE Potential:")
        print(f"   Total value: €{stats['total_cae_value']:,.2f}")
        print(f"   Average per vehicle: €{stats['avg_cae_value']:,.2f}")
        print(f"   Total annual kWh savings: {stats['total_kwh_savings']:,.0f}")
    
    # Vehicle type breakdown
    print(f"\n🚗 Vehicle Types:")
    types = db['vehicles'].aggregate([
        {'$group': {
            '_id': '$tipo_vehiculo',
            'count': {'$sum': 1}
        }}
    ])
    for t in types:
        print(f"   {t['_id']}: {t['count']}")
    
    # Fuel type breakdown
    print(f"\n⛽ Fuel Types:")
    fuels = db['vehicles'].aggregate([
        {'$group': {
            '_id': '$tipo_combustible',
            'count': {'$sum': 1}
        }}
    ])
    for f in fuels:
        print(f"   {f['_id']}: {f['count']}")

def main():
    """Main execution"""
    print("🚀 CAE Calculator - Database Query Tool")
    print("=" * 80)
    
    db = connect()
    
    # Run various queries
    get_summary_stats(db)
    query_all_vehicles(db)
    query_eligible_vehicles(db)
    query_not_eligible(db)
    
    # Example: Query specific vehicle
    query_by_matricula(db, "2860LZG")

if __name__ == "__main__":
    main()
