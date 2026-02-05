#!/usr/bin/env python3
"""
CAE Calculator - MongoDB Setup and DGT Vehicle Data Import
Extracts vehicle data from DGT PDFs and creates MongoDB collections
Focus on TRA050: Sustitución de vehículo de combustión por vehículo eléctrico
"""

import re
import PyPDF2
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime
from typing import Dict, List, Optional
import ssl

# MongoDB Connection
MONGO_URI = "REDACTED_DB_URL"
DB_NAME = "cae_spain"

def connect_mongodb():
    """Connect to MongoDB Atlas"""
    try:
        client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=5000,
            tlsAllowInvalidCertificates=True
        )
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        return client
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return None

def extract_vehicle_data_from_pdf(pdf_path: str) -> Optional[Dict]:
    """
    Extract structured vehicle data from DGT PDF report
    Returns dict with vehicle information relevant for CAE TRA050 calculations
    """
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        
        # Extract key fields using regex patterns
        vehicle_data = {
            'source_file': pdf_path.split('/')[-1],
            'extraction_date': datetime.now(),
        }
        
        # Matrícula (License Plate) - Multiple patterns
        matricula_match = re.search(r'(?:MATRÍCULA|Matrícula:?)(\d+[A-Z]+)', text, re.IGNORECASE)
        if matricula_match:
            vehicle_data['matricula'] = matricula_match.group(1)
        else:
            # Try alternative pattern
            matricula_match = re.search(r'([0-9]{4}[A-Z]{3})', text)
            if matricula_match:
                vehicle_data['matricula'] = matricula_match.group(1)
        
        # Marca (Brand) - More flexible pattern
        marca_match = re.search(r'Marca:\s*([A-Z][A-Z\s]+?)(?:F\.|Modelo:|$)', text, re.MULTILINE)
        if marca_match:
            vehicle_data['marca'] = marca_match.group(1).strip()
        
        # Modelo (Model) - More flexible
        modelo_match = re.search(r'Modelo:\s*([^\n]+?)(?:Renting|Bastidor|F\. de)', text, re.DOTALL)
        if modelo_match:
            vehicle_data['modelo'] = modelo_match.group(1).strip()
        
        # Fecha de matriculación (Registration Date)
        fecha_mat_match = re.search(r'F\.\s*de\s*matriculación:\s*(\d{2}/\d{2}/\d{4})', text)
        if fecha_mat_match:
            fecha_str = fecha_mat_match.group(1)
            vehicle_data['fecha_matriculacion'] = datetime.strptime(fecha_str, '%d/%m/%Y')
        
        # Bastidor/VIN
        bastidor_match = re.search(r'Bastidor:\s*([A-Z0-9]+)', text)
        if bastidor_match:
            vehicle_data['bastidor'] = bastidor_match.group(1)
        
        # Tipo de vehículo (Vehicle Type) - Better pattern
        tipo_match = re.search(r'Servicio:\s*([A-Z][A-Z\s\-]+?)(?:\n|Etiqueta|$)', text, re.MULTILINE)
        if tipo_match:
            vehicle_data['tipo_vehiculo'] = tipo_match.group(1).strip()
        
        # Renting status
        renting_match = re.search(r'Renting:\s*(Si|No)', text)
        if renting_match:
            vehicle_data['es_renting'] = renting_match.group(1) == 'Si'
        
        # Extract ITV history and kilometraje (mileage) - Improved pattern
        itv_records = []
        # Pattern matches: Date Date Station FAVORABLE Kilometers
        # Example: "17/07/2023 18/07/2024 29011 FAVORABLE 18.258 --- ---"
        itv_pattern = r'(\d{2}/\d{2}/\d{4})\s+\d{2}/\d{2}/\d{4}\s+\d+\s+FAVORABLE\s+(?:CON\s+)?([\d\.]+)'
        
        for match in re.finditer(itv_pattern, text, re.MULTILINE):
            fecha_itv_str = match.group(1)
            km_str = match.group(2)
            
            if km_str and km_str != '---':
                # Remove dots used as thousands separator in Spanish format
                km_str = km_str.replace('.', '')
                try:
                    km_value = int(km_str)
                    # Sanity check: kilometers should be reasonable (100 to 1,000,000)
                    if 100 <= km_value <= 1000000:
                        itv_record = {
                            'fecha': datetime.strptime(fecha_itv_str, '%d/%m/%Y'),
                            'kilometros': km_value
                        }
                        itv_records.append(itv_record)
                except (ValueError, TypeError):
                    continue
        
        if itv_records:
            # Sort by date
            itv_records.sort(key=lambda x: x['fecha'])
            vehicle_data['historial_itv'] = itv_records
            vehicle_data['ultimo_kilometraje'] = itv_records[-1]['kilometros']
            vehicle_data['fecha_ultima_itv'] = itv_records[-1]['fecha']
            
            # Calculate annual km if we have multiple ITV records
            if len(itv_records) >= 2:
                first = itv_records[0]
                last = itv_records[-1]
                days_diff = (last['fecha'] - first['fecha']).days
                km_diff = last['kilometros'] - first['kilometros']
                if days_diff > 0:
                    vehicle_data['km_anuales_promedio'] = int((km_diff / days_diff) * 365)
        
        # Infer fuel type from vehicle type and model
        vehicle_data['tipo_combustible'] = infer_fuel_type(
            vehicle_data.get('tipo_vehiculo', ''),
            vehicle_data.get('modelo', '')
        )
        
        # Determine vehicle category (M1, N1, N2, N3) based on vehicle type
        vehicle_data['categoria_vehiculo'] = determine_vehicle_category(
            vehicle_data.get('tipo_vehiculo', '')
        )
        
        return vehicle_data
        
    except Exception as e:
        print(f"❌ Error extracting data from {pdf_path}: {e}")
        return None

def infer_fuel_type(tipo_vehiculo: str, modelo: str) -> str:
    """
    Infer fuel type from vehicle type and model description
    Returns: 'diesel', 'gasolina', 'electrico', 'hibrido', or 'desconocido'
    """
    text = f"{tipo_vehiculo} {modelo}".upper()
    
    if 'ELECTRICO' in text or 'ELECTRIC' in text or 'EV' in text:
        return 'electrico'
    elif 'HIBRIDO' in text or 'HYBRID' in text or 'PHEV' in text:
        return 'hibrido'
    elif 'BLUEHDI' in text or 'HDI' in text or 'TDI' in text or 'DIESEL' in text or 'CAMION' in text or 'FRIGORIFICO' in text:
        return 'diesel'
    elif 'GASOLINA' in text or 'TSI' in text or 'TFSI' in text:
        return 'gasolina'
    else:
        # Default assumption for commercial vehicles (trucks, vans)
        if any(word in text for word in ['CAMION', 'FURGON', 'AUTOBUS']):
            return 'diesel'
        return 'desconocido'

def determine_vehicle_category(tipo_vehiculo: str) -> str:
    """
    Determine vehicle category according to EU classification
    M1: Passenger cars (≤8 seats + driver)
    N1: Light commercial vehicles (≤3.5t)
    N2: Medium trucks (3.5t - 12t)
    N3: Heavy trucks (>12t)
    """
    tipo = tipo_vehiculo.upper()
    
    if 'AUTOBUS' in tipo or 'MINIBUS' in tipo:
        return 'M2'  # Passenger vehicles > 8 seats
    elif 'FURGON' in tipo or 'VAN' in tipo:
        return 'N1'  # Light commercial vehicle
    elif 'CAMION' in tipo:
        # Without weight data, assume medium/heavy truck
        return 'N2'  # Can be upgraded to N3 with actual weight data
    else:
        return 'M1'  # Default to passenger car

def calculate_tra050_eligibility(vehicle: Dict) -> Dict:
    """
    Calculate TRA050 eligibility and potential savings
    TRA050: Sustitución de vehículo de combustión por vehículo eléctrico puro
    
    Requirements:
    - Vehicle category: M1, N1, N2, or N3
    - Combustion vehicle (diesel/gasolina)
    - Possessed > 1 year
    - Has km data for baseline calculation
    
    Returns dict with eligibility status and estimated kWh savings
    """
    eligibility = {
        'ficha': 'TRA050',
        'eligible': False,
        'reasons': [],
        'estimated_kwh_savings': 0,
        'estimated_cae_value_eur': 0,
        'baseline_consumption_kwh': 0,
        'replacement_consumption_kwh': 0,
    }
    
    # Check vehicle category
    # TRA050 official: Categories M (turismos y autobuses), N (furgonetas y camiones), L (motos)
    # M includes M1, M2, M3 per official ficha
    category = vehicle.get('categoria_vehiculo', '')
    if category not in ['M1', 'M2', 'M3', 'N1', 'N2', 'N3', 'L1', 'L2', 'L3', 'L4', 'L5']:
        eligibility['reasons'].append(f"Categoría no elegible: {category} (TRA050 solo M/N/L)")
        return eligibility
    
    # Check fuel type (must be combustion)
    fuel_type = vehicle.get('tipo_combustible', '')
    if fuel_type not in ['diesel', 'gasolina']:
        eligibility['reasons'].append(f"Tipo combustible no elegible: {fuel_type}")
        return eligibility
    
    # Check possession time (>1 year)
    fecha_mat = vehicle.get('fecha_matriculacion')
    if fecha_mat:
        years_possessed = (datetime.now() - fecha_mat).days / 365.25
        if years_possessed < 1:
            eligibility['reasons'].append(f"Vehículo demasiado nuevo: {years_possessed:.1f} años")
            return eligibility
    else:
        eligibility['reasons'].append("Fecha matriculación desconocida")
        return eligibility
    
    # Check km data availability
    km_anuales = vehicle.get('km_anuales_promedio')
    ultimo_km = vehicle.get('ultimo_kilometraje')
    
    if not km_anuales and not ultimo_km:
        eligibility['reasons'].append("Sin datos de kilometraje")
        return eligibility
    
    # If no annual average, estimate from total km and vehicle age
    if not km_anuales and ultimo_km:
        km_anuales = int(ultimo_km / years_possessed)
        vehicle['km_anuales_promedio'] = km_anuales
    
    # Vehicle is eligible!
    eligibility['eligible'] = True
    eligibility['reasons'].append("✅ Cumple todos los requisitos TRA050")
    
    # Calculate energy savings (simplified baseline)
    # Baseline consumption depends on vehicle type and fuel
    baseline_consumption = calculate_baseline_consumption(
        category, fuel_type, km_anuales
    )
    
    # EV consumption estimate (kWh/100km)
    ev_consumption = estimate_ev_consumption(category, km_anuales)
    
    # Annual energy savings
    baseline_kwh = (baseline_consumption * km_anuales) / 100  # kWh/year
    ev_kwh = (ev_consumption * km_anuales) / 100  # kWh/year
    
    savings_kwh = baseline_kwh - ev_kwh
    
    eligibility['baseline_consumption_kwh'] = round(baseline_kwh, 2)
    eligibility['replacement_consumption_kwh'] = round(ev_kwh, 2)
    eligibility['estimated_kwh_savings'] = round(savings_kwh, 2)
    
    # Estimate CAE value based on realistic market rates
    # Market rate 2026: €115-140/MWh (secondary market)
    # 1 CAE = 1 kWh saved; 1 MWh = 1000 kWh
    # Using conservative €125/MWh = €0.125/kWh for 10-year lifetime
    # Formula: Annual kWh savings × 10 years × (€125/1000)
    lifetime_savings_kwh = savings_kwh * 10
    cae_rate_per_kwh = 125.0 / 1000.0  # €125/MWh = €0.125 per kWh
    cae_value_eur = lifetime_savings_kwh * cae_rate_per_kwh
    
    # Also calculate range for transparency
    cae_value_min = lifetime_savings_kwh * (115.0 / 1000.0)  # €115/MWh
    cae_value_max = lifetime_savings_kwh * (140.0 / 1000.0)  # €140/MWh
    
    eligibility['cae_value_min_eur'] = round(cae_value_min, 2)
    eligibility['cae_value_max_eur'] = round(cae_value_max, 2)
    
    eligibility['estimated_cae_value_eur'] = round(cae_value_eur, 2)
    
    return eligibility

def calculate_baseline_consumption(category: str, fuel_type: str, km_anuales: int) -> float:
    """
    Calculate baseline energy consumption (kWh/100km equivalent)
    Based on MITECO TRA050 Anexo II default values
    
    Diesel: ~10 kWh/liter (factor 'f')
    Gasolina: ~9.19 kWh/liter
    
    CVA (Consumo Vehículo Anterior) from Anexo II:
    - M1 diesel: 5.63 l/100km (default)
    - M1 gasolina: 6.50 l/100km
    - N1 diesel: 7.50-11.5 l/100km (depends on subtype, using mid 9.0)
    - N2/N3: Higher values for trucks
    """
    # Typical consumption in liters/100km by category (Anexo II aligned)
    consumption_l_100km = {
        'M1': {'diesel': 5.63, 'gasolina': 6.50},
        'M2': {'diesel': 18.0, 'gasolina': 20.0},  # Bus/minibus estimate
        'M3': {'diesel': 28.0, 'gasolina': 30.0},  # Large bus estimate
        'N1': {'diesel': 9.0, 'gasolina': 10.0},   # Van (mid-range)
        'N2': {'diesel': 22.0, 'gasolina': 25.0},  # Medium truck
        'N3': {'diesel': 32.0, 'gasolina': 35.0},  # Heavy truck
        'L1': {'diesel': 2.5, 'gasolina': 2.8},    # Moped
        'L2': {'diesel': 2.5, 'gasolina': 2.8},
        'L3': {'diesel': 3.5, 'gasolina': 4.0},    # Motorcycle
        'L4': {'diesel': 3.5, 'gasolina': 4.0},
        'L5': {'diesel': 3.5, 'gasolina': 4.0},
    }
    
    energy_content = {
        'diesel': 10.0,    # kWh/liter (MITECO factor 'f')
        'gasolina': 9.19,  # kWh/liter (MITECO factor 'f')
    }
    
    liters_100km = consumption_l_100km.get(category, {}).get(fuel_type, 8.0)
    kwh_per_liter = energy_content.get(fuel_type, 9.5)
    
    return liters_100km * kwh_per_liter  # kWh/100km

def estimate_ev_consumption(category: str, km_anuales: int) -> float:
    """
    Estimate electric vehicle consumption (kWh/100km)
    CVN (Consumo Vehículo Nuevo) based on IDAE database typical values
    """
    ev_consumption = {
        'M1': 18.0,    # kWh/100km (typical EV car)
        'M2': 85.0,    # kWh/100km (electric minibus)
        'M3': 140.0,   # kWh/100km (electric large bus)
        'N1': 25.0,    # kWh/100km (electric van)
        'N2': 70.0,    # kWh/100km (electric medium truck)
        'N3': 120.0,   # kWh/100km (electric heavy truck)
        'L1': 3.5,     # kWh/100km (electric moped)
        'L2': 3.5,
        'L3': 5.5,     # kWh/100km (electric motorcycle)
        'L4': 5.5,
        'L5': 5.5,
    }
    
    return ev_consumption.get(category, 20.0)

def calculate_tra010_eligibility(vehicle: Dict) -> Dict:
    """
    Calculate TRA010 eligibility: Replacement of tires with more energy-efficient ones
    
    TRA010 Formula (from MITECO Anexo II):
    AE = (Ahorro_por_neumático × L_km × Nº_neumáticos) / 100
    
    Where:
    - Ahorro_por_neumático: Energy savings per tire (kWh/100km) from Anexo II
    - L_km: Annual kilometers driven
    - Nº_neumáticos: Number of tires (depends on vehicle category)
    
    Eligible categories: N1, N2, N3, M2, M3 (commercial vehicles and buses)
    Savings range: 5-15% fuel reduction from efficient tires
    
    Returns dict with eligibility status and estimated kWh savings
    """
    eligibility = {
        'ficha': 'TRA010',
        'eligible': False,
        'reasons': [],
        'estimated_kwh_savings': 0,
        'estimated_cae_value_eur': 0,
        'baseline_tire_consumption_kwh': 0,
        'efficient_tire_consumption_kwh': 0,
        'num_tires': 0,
        'savings_per_tire_kwh_per_100km': 0,
    }
    
    # Check vehicle category - TRA010 focuses on commercial vehicles
    # Heavy-duty vehicles benefit most from efficient tires
    category = vehicle.get('categoria_vehiculo', '')
    if category not in ['N1', 'N2', 'N3', 'M2', 'M3']:
        eligibility['reasons'].append(f"Categoría no elegible: {category} (TRA010 solo N1/N2/N3/M2/M3)")
        return eligibility
    
    # Check fuel type (combustion vehicles only - tires don't help EVs as much)
    fuel_type = vehicle.get('tipo_combustible', '')
    if fuel_type not in ['diesel', 'gasolina']:
        eligibility['reasons'].append(f"Tipo combustible no elegible: {fuel_type}")
        return eligibility
    
    # Check km data availability - need significant usage to justify tire change
    km_anuales = vehicle.get('km_anuales_promedio')
    ultimo_km = vehicle.get('ultimo_kilometraje')
    
    if not km_anuales and not ultimo_km:
        eligibility['reasons'].append("Sin datos de kilometraje")
        return eligibility
    
    # Estimate annual km if needed
    if not km_anuales and ultimo_km:
        fecha_mat = vehicle.get('fecha_matriculacion')
        if fecha_mat:
            years_possessed = (datetime.now() - fecha_mat).days / 365.25
            if years_possessed > 0:
                km_anuales = int(ultimo_km / years_possessed)
                vehicle['km_anuales_promedio'] = km_anuales
    
    if not km_anuales or km_anuales < 5000:
        eligibility['reasons'].append(f"Kilometraje insuficiente: {km_anuales} km/año (mínimo 5,000)")
        return eligibility
    
    # Vehicle is eligible!
    eligibility['eligible'] = True
    eligibility['reasons'].append("✅ Cumple todos los requisitos TRA010")
    
    # Calculate tire savings based on MITECO Anexo II
    # Savings per tire: ~3-8% fuel reduction depending on vehicle type
    # This translates to kWh savings based on baseline consumption
    
    # Number of tires by category
    num_tires_map = {
        'N1': 4,   # Light commercial van
        'N2': 6,   # Medium truck
        'N3': 10,  # Heavy truck (18-wheeler)
        'M2': 6,   # Small bus
        'M3': 8,   # Large bus
    }
    num_tires = num_tires_map.get(category, 4)
    eligibility['num_tires'] = num_tires
    
    # Get baseline consumption for this vehicle
    baseline_consumption_kwh_per_100km = calculate_baseline_consumption(
        category, fuel_type, km_anuales
    )
    
    # Efficient tire savings: 5-10% reduction in rolling resistance
    # Conservative estimate: 6% average savings
    tire_efficiency_improvement = 0.06  # 6% reduction
    
    # Savings per tire per 100km (kWh)
    # Total savings distributed across all tires
    savings_per_tire_per_100km = (baseline_consumption_kwh_per_100km * tire_efficiency_improvement) / num_tires
    eligibility['savings_per_tire_kwh_per_100km'] = round(savings_per_tire_per_100km, 3)
    
    # Annual savings (kWh/year)
    # Formula: (Savings per tire × Number of tires × Annual km) / 100
    annual_savings_kwh = (savings_per_tire_per_100km * num_tires * km_anuales) / 100
    
    # Baseline and efficient tire consumption
    baseline_annual_kwh = (baseline_consumption_kwh_per_100km * km_anuales) / 100
    efficient_tire_annual_kwh = baseline_annual_kwh - annual_savings_kwh
    
    eligibility['baseline_tire_consumption_kwh'] = round(baseline_annual_kwh, 2)
    eligibility['efficient_tire_consumption_kwh'] = round(efficient_tire_annual_kwh, 2)
    eligibility['estimated_kwh_savings'] = round(annual_savings_kwh, 2)
    
    # Calculate CAE value (using same €125/MWh rate as TRA050)
    # Tire lifetime: 3-5 years, using conservative 3 years
    tire_lifetime_years = 3
    lifetime_savings_kwh = annual_savings_kwh * tire_lifetime_years
    cae_rate_per_kwh = 125.0 / 1000.0  # €125/MWh
    cae_value_eur = lifetime_savings_kwh * cae_rate_per_kwh
    
    # Calculate range for transparency
    cae_value_min = lifetime_savings_kwh * (115.0 / 1000.0)  # €115/MWh
    cae_value_max = lifetime_savings_kwh * (140.0 / 1000.0)  # €140/MWh
    
    eligibility['cae_value_min_eur'] = round(cae_value_min, 2)
    eligibility['cae_value_max_eur'] = round(cae_value_max, 2)
    eligibility['estimated_cae_value_eur'] = round(cae_value_eur, 2)
    eligibility['tire_lifetime_years'] = tire_lifetime_years
    
    return eligibility

def calculate_tra020_eligibility(vehicle: Dict, reduction_percent: float = 10.0) -> Dict:
    """
    Calculate TRA020 eligibility: Telematics and GPS fleet management system
    
    TRA020 Formula (from MITECO official ficha):
    AETOTAL = Σ [(CEFi - CEFf) × Lkm / 100]
    
    Where:
    - CEFi: Energy consumption BEFORE telematics system (kWh/100km)
    - CEFf: Energy consumption AFTER telematics system (kWh/100km)
    - Lkm: Annual kilometers driven (km/year)
    - n: Number of vehicles in fleet
    
    Key Characteristics:
    - Eligible categories: M1, M2, M3, N1, N2, N3, T (all transport categories)
    - Typical savings: 10-20% fuel reduction via driver behavior optimization
    - System requirements: GPS + OBD/CanBus connection with real-time alerts
    - Duration: Multi-year (continuous improvement)
    
    Args:
        vehicle: Vehicle data dict with DGT baseline data
        reduction_percent: Expected fuel reduction (default 10%, range 5-20%)
    
    Returns dict with eligibility status and estimated kWh savings
    """
    eligibility = {
        'ficha': 'TRA020',
        'eligible': False,
        'reasons': [],
        'estimated_kwh_savings': 0,
        'estimated_cae_value_eur': 0,
        'cef_initial_kwh_per_100km': 0,  # CEFi - baseline consumption
        'cef_final_kwh_per_100km': 0,    # CEFf - post-telematics consumption
        'reduction_percent': reduction_percent,
        'baseline_annual_kwh': 0,
        'optimized_annual_kwh': 0,
    }
    
    # Check vehicle category - TRA020 applies to ALL transport categories
    # M1, M2, M3, N1, N2, N3, T (tractors for semi-trailers)
    category = vehicle.get('categoria_vehiculo', '')
    eligible_categories = ['M1', 'M2', 'M3', 'N1', 'N2', 'N3', 'T']
    
    if category not in eligible_categories:
        eligibility['reasons'].append(f"Categoría no elegible: {category} (TRA020 aplica a M1/M2/M3/N1/N2/N3/T)")
        return eligibility
    
    # Check fuel type - telematics works for all combustion engines
    fuel_type = vehicle.get('tipo_combustible', '')
    if fuel_type not in ['diesel', 'gasolina']:
        eligibility['reasons'].append(f"Tipo combustible no elegible: {fuel_type} (solo combustión)")
        return eligibility
    
    # Check km data availability - CRITICAL for TRA020
    # Telematics requires baseline km data to measure improvement
    km_anuales = vehicle.get('km_anuales_promedio')
    ultimo_km = vehicle.get('ultimo_kilometraje')
    
    if not km_anuales and not ultimo_km:
        eligibility['reasons'].append("Sin datos de kilometraje (requerido para TRA020)")
        return eligibility
    
    # Estimate annual km if needed
    if not km_anuales and ultimo_km:
        fecha_mat = vehicle.get('fecha_matriculacion')
        if fecha_mat:
            years_possessed = (datetime.now() - fecha_mat).days / 365.25
            if years_possessed > 0:
                km_anuales = int(ultimo_km / years_possessed)
                vehicle['km_anuales_promedio'] = km_anuales
    
    if not km_anuales or km_anuales < 10000:
        eligibility['reasons'].append(f"Kilometraje insuficiente: {km_anuales} km/año (mínimo 10,000 para telemática)")
        return eligibility
    
    # Validate reduction percentage (user input or default)
    if reduction_percent < 5 or reduction_percent > 20:
        reduction_percent = 10.0  # Default to conservative 10%
    
    # Vehicle is eligible!
    eligibility['eligible'] = True
    eligibility['reasons'].append("✅ Cumple todos los requisitos TRA020")
    eligibility['reasons'].append(f"📊 Asumiendo {reduction_percent}% reducción post-instalación")
    
    # Calculate baseline consumption (CEFi - Initial Energy Consumption)
    # Use DGT data + Anexo II technical specs as baseline
    cef_initial = calculate_baseline_consumption(category, fuel_type, km_anuales)
    eligibility['cef_initial_kwh_per_100km'] = round(cef_initial, 2)
    
    # Calculate post-telematics consumption (CEFf - Final Energy Consumption)
    # Apply reduction percentage based on driver behavior optimization
    reduction_factor = reduction_percent / 100.0
    cef_final = cef_initial * (1 - reduction_factor)
    eligibility['cef_final_kwh_per_100km'] = round(cef_final, 2)
    
    # Calculate annual savings
    # Formula: (CEFi - CEFf) × Lkm / 100
    annual_savings_kwh = ((cef_initial - cef_final) * km_anuales) / 100
    
    # Store baseline and optimized consumption
    baseline_annual_kwh = (cef_initial * km_anuales) / 100
    optimized_annual_kwh = (cef_final * km_anuales) / 100
    
    eligibility['baseline_annual_kwh'] = round(baseline_annual_kwh, 2)
    eligibility['optimized_annual_kwh'] = round(optimized_annual_kwh, 2)
    eligibility['estimated_kwh_savings'] = round(annual_savings_kwh, 2)
    
    # Calculate CAE value
    # Telematics systems typically last 5-7 years (ongoing service)
    # Using conservative 5-year horizon
    system_lifetime_years = 5
    lifetime_savings_kwh = annual_savings_kwh * system_lifetime_years
    cae_rate_per_kwh = 125.0 / 1000.0  # €125/MWh
    cae_value_eur = lifetime_savings_kwh * cae_rate_per_kwh
    
    # Calculate range for transparency
    cae_value_min = lifetime_savings_kwh * (115.0 / 1000.0)  # €115/MWh
    cae_value_max = lifetime_savings_kwh * (140.0 / 1000.0)  # €140/MWh
    
    eligibility['cae_value_min_eur'] = round(cae_value_min, 2)
    eligibility['cae_value_max_eur'] = round(cae_value_max, 2)
    eligibility['estimated_cae_value_eur'] = round(cae_value_eur, 2)
    eligibility['system_lifetime_years'] = system_lifetime_years
    
    return eligibility

def create_collections(db):
    """Create MongoDB collections with proper indexes"""
    
    # Collection 1: vehicles - Raw vehicle data from DGT
    if 'vehicles' not in db.list_collection_names():
        db.create_collection('vehicles')
        print("✅ Created collection: vehicles")
    
    vehicles_col = db['vehicles']
    vehicles_col.create_index([('matricula', ASCENDING)], unique=True)
    vehicles_col.create_index([('fecha_matriculacion', DESCENDING)])
    vehicles_col.create_index([('tipo_combustible', ASCENDING)])
    vehicles_col.create_index([('categoria_vehiculo', ASCENDING)])
    print("✅ Created indexes on vehicles collection")
    
    # Collection 2: tra050_analysis - TRA050 eligibility and calculations
    if 'tra050_analysis' not in db.list_collection_names():
        db.create_collection('tra050_analysis')
        print("✅ Created collection: tra050_analysis")
    
    tra050_col = db['tra050_analysis']
    tra050_col.create_index([('matricula', ASCENDING)], unique=True)
    tra050_col.create_index([('eligible', ASCENDING)])
    tra050_col.create_index([('estimated_cae_value_eur', DESCENDING)])
    tra050_col.create_index([('analysis_date', DESCENDING)])
    tra050_col.create_index([('session_id', ASCENDING)])
    print("✅ Created indexes on tra050_analysis collection")
    
    # Collection 3: tra010_analysis - TRA010 tire replacement eligibility
    if 'tra010_analysis' not in db.list_collection_names():
        db.create_collection('tra010_analysis')
        print("✅ Created collection: tra010_analysis")
    
    tra010_col = db['tra010_analysis']
    tra010_col.create_index([('matricula', ASCENDING)], unique=True)
    tra010_col.create_index([('eligible', ASCENDING)])
    tra010_col.create_index([('estimated_cae_value_eur', DESCENDING)])
    tra010_col.create_index([('analysis_date', DESCENDING)])
    tra010_col.create_index([('session_id', ASCENDING)])
    print("✅ Created indexes on tra010_analysis collection")
    
    # Collection 4: tra020_analysis - TRA020 telematics system eligibility
    if 'tra020_analysis' not in db.list_collection_names():
        db.create_collection('tra020_analysis')
        print("✅ Created collection: tra020_analysis")
    
    tra020_col = db['tra020_analysis']
    tra020_col.create_index([('matricula', ASCENDING)], unique=True)
    tra020_col.create_index([('eligible', ASCENDING)])
    tra020_col.create_index([('estimated_cae_value_eur', DESCENDING)])
    tra020_col.create_index([('analysis_date', DESCENDING)])
    tra020_col.create_index([('session_id', ASCENDING)])
    print("✅ Created indexes on tra020_analysis collection")
    
    # Collection 5: tra_fichas_catalog - Catalog of TRA measures
    if 'tra_fichas_catalog' not in db.list_collection_names():
        db.create_collection('tra_fichas_catalog')
        print("✅ Created collection: tra_fichas_catalog")
    
    fichas_col = db['tra_fichas_catalog']
    fichas_col.create_index([('ficha_code', ASCENDING)], unique=True)
    print("✅ Created indexes on tra_fichas_catalog collection")
    
    # Insert TRA050 ficha definition
    tra050_def = {
        'ficha_code': 'TRA050',
        'title': 'Sustitución de vehículo de combustión por vehículo eléctrico puro',
        'description': 'Replacement of combustion vehicle with pure electric vehicle',
        'sector': 'Transport',
        'eligible_categories': ['M1', 'N1', 'N2', 'N3'],
        'eligible_fuel_types': ['diesel', 'gasolina'],
        'min_possession_years': 1,
        'typical_cae_value_per_kwh': 0.09,
        'lifetime_years': 10,
        'priority_rank': 1,  # Highest priority TRA ficha
        'active': True,
        'last_updated': datetime.now()
    }
    
    fichas_col.replace_one(
        {'ficha_code': 'TRA050'},
        tra050_def,
        upsert=True
    )
    print("✅ Inserted TRA050 ficha definition")
    
    # Insert TRA010 ficha definition
    tra010_def = {
        'ficha_code': 'TRA010',
        'title': 'Sustitución de neumáticos por de mayor eficiencia energética',
        'description': 'Replacement of tires with more energy-efficient ones',
        'sector': 'Transport',
        'eligible_categories': ['N1', 'N2', 'N3', 'M2', 'M3'],
        'eligible_fuel_types': ['diesel', 'gasolina'],
        'min_km_annual': 5000,
        'typical_fuel_savings_percent': 6,  # 6% average fuel reduction
        'tire_lifetime_years': 3,
        'priority_rank': 2,  # Second priority (stacks with TRA050)
        'active': True,
        'last_updated': datetime.now()
    }
    
    fichas_col.replace_one(
        {'ficha_code': 'TRA010'},
        tra010_def,
        upsert=True
    )
    print("✅ Inserted TRA010 ficha definition")
    
    # Insert TRA020 ficha definition
    tra020_def = {
        'ficha_code': 'TRA020',
        'title': 'Sistema de telemetría y geoposicionamiento en flota de transporte',
        'description': 'Telematics and GPS fleet management system for fuel optimization',
        'sector': 'Transport',
        'eligible_categories': ['M1', 'M2', 'M3', 'N1', 'N2', 'N3', 'T'],
        'eligible_fuel_types': ['diesel', 'gasolina'],
        'min_km_annual': 10000,
        'typical_fuel_savings_percent': 12,  # 10-20% range, 12% average
        'system_lifetime_years': 5,
        'priority_rank': 3,  # Third priority (stacks with TRA050 + TRA010)
        'active': True,
        'last_updated': datetime.now()
    }
    
    fichas_col.replace_one(
        {'ficha_code': 'TRA020'},
        tra020_def,
        upsert=True
    )
    print("✅ Inserted TRA020 ficha definition")

def import_vehicle_data(db, pdf_files: List[str]):
    """Import vehicle data from DGT PDFs into MongoDB"""
    vehicles_col = db['vehicles']
    tra050_col = db['tra050_analysis']
    tra010_col = db['tra010_analysis']
    tra020_col = db['tra020_analysis']
    
    imported_count = 0
    tra050_analyzed_count = 0
    tra010_analyzed_count = 0
    tra020_analyzed_count = 0
    skipped_count = 0
    
    for pdf_file in pdf_files:
        print(f"\n📄 Processing: {pdf_file}")
        
        # Extract vehicle data
        vehicle_data = extract_vehicle_data_from_pdf(pdf_file)
        
        if not vehicle_data:
            print(f"   ⚠️  Could not extract data from {pdf_file}")
            skipped_count += 1
            continue
        
        matricula = vehicle_data.get('matricula')
        if not matricula:
            print(f"   ⚠️  No matricula found in {pdf_file}, skipping")
            skipped_count += 1
            continue
            
        print(f"   🚗 Vehicle: {matricula}")
        print(f"      Marca: {vehicle_data.get('marca', 'N/A')}")
        print(f"      Modelo: {vehicle_data.get('modelo', 'N/A')}")
        print(f"      Tipo: {vehicle_data.get('tipo_vehiculo', 'N/A')}")
        print(f"      Combustible: {vehicle_data.get('tipo_combustible', 'N/A')}")
        print(f"      Categoría: {vehicle_data.get('categoria_vehiculo', 'N/A')}")
        print(f"      Km anuales: {vehicle_data.get('km_anuales_promedio', 'N/A')}")
        
        # Insert/update vehicle in database
        vehicles_col.replace_one(
            {'matricula': matricula},
            vehicle_data,
            upsert=True
        )
        imported_count += 1
        
        # Calculate TRA050 eligibility
        eligibility = calculate_tra050_eligibility(vehicle_data)
        
        print(f"\n   📊 TRA050 Analysis:")
        print(f"      Eligible: {eligibility['eligible']}")
        for reason in eligibility['reasons']:
            print(f"      {reason}")
        
        if eligibility['eligible']:
            print(f"      💰 Estimated CAE Value: €{eligibility['estimated_cae_value_eur']:,.2f}")
            print(f"      ⚡ Annual Savings: {eligibility['estimated_kwh_savings']:,.0f} kWh")
        
        # Store analysis result
        analysis_record = {
            'matricula': matricula,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **eligibility
        }
        
        tra050_col.replace_one(
            {'matricula': matricula},
            analysis_record,
            upsert=True
        )
        tra050_analyzed_count += 1
        
        # Calculate TRA010 eligibility
        tra010_eligibility = calculate_tra010_eligibility(vehicle_data)
        
        print(f"\n   🛞 TRA010 Analysis (Tire Replacement):")
        print(f"      Eligible: {tra010_eligibility['eligible']}")
        for reason in tra010_eligibility['reasons']:
            print(f"      {reason}")
        
        if tra010_eligibility['eligible']:
            print(f"      💰 Estimated CAE Value: €{tra010_eligibility['estimated_cae_value_eur']:,.2f}")
            print(f"      ⚡ Annual Savings: {tra010_eligibility['estimated_kwh_savings']:,.0f} kWh")
            print(f"      🔧 Number of Tires: {tra010_eligibility['num_tires']}")
        
        # Store TRA010 analysis result
        tra010_analysis_record = {
            'matricula': matricula,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **tra010_eligibility
        }
        
        tra010_col.replace_one(
            {'matricula': matricula},
            tra010_analysis_record,
            upsert=True
        )
        tra010_analyzed_count += 1
        
        # Calculate TRA020 eligibility (with default 10% reduction assumption)
        tra020_eligibility = calculate_tra020_eligibility(vehicle_data, reduction_percent=10.0)
        
        print(f"\n   📡 TRA020 Analysis (Telematics System):")
        print(f"      Eligible: {tra020_eligibility['eligible']}")
        for reason in tra020_eligibility['reasons']:
            print(f"      {reason}")
        
        if tra020_eligibility['eligible']:
            print(f"      💰 Estimated CAE Value: €{tra020_eligibility['estimated_cae_value_eur']:,.2f}")
            print(f"      ⚡ Annual Savings: {tra020_eligibility['estimated_kwh_savings']:,.0f} kWh")
            print(f"      📊 Baseline: {tra020_eligibility['cef_initial_kwh_per_100km']:.2f} kWh/100km")
            print(f"      📉 Optimized: {tra020_eligibility['cef_final_kwh_per_100km']:.2f} kWh/100km")
        
        # Store TRA020 analysis result
        tra020_analysis_record = {
            'matricula': matricula,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **tra020_eligibility
        }
        
        tra020_col.replace_one(
            {'matricula': matricula},
            tra020_analysis_record,
            upsert=True
        )
        tra020_analyzed_count += 1
    
    print(f"\n✅ Import complete:")
    print(f"   {imported_count} vehicles imported")
    print(f"   {tra050_analyzed_count} TRA050 analyses completed")
    print(f"   {tra010_analyzed_count} TRA010 analyses completed")
    print(f"   {tra020_analyzed_count} TRA020 analyses completed")
    print(f"   {skipped_count} files skipped")

def generate_summary_report(db):
    """Generate summary report of fleet analysis"""
    vehicles_col = db['vehicles']
    tra050_col = db['tra050_analysis']
    
    total_vehicles = vehicles_col.count_documents({})
    eligible_vehicles = tra050_col.count_documents({'eligible': True})
    
    print("\n" + "="*70)
    print("📊 FLEET ANALYSIS SUMMARY - TRA050")
    print("="*70)
    
    print(f"\n📋 Fleet Overview:")
    print(f"   Total vehicles: {total_vehicles}")
    print(f"   TRA050 eligible: {eligible_vehicles}")
    print(f"   Eligibility rate: {eligible_vehicles/total_vehicles*100:.1f}%" if total_vehicles > 0 else "   N/A")
    
    # Get eligible vehicles sorted by CAE value
    eligible = list(tra050_col.find({'eligible': True}).sort('estimated_cae_value_eur', DESCENDING))
    
    if eligible:
        total_cae_value = sum(v['estimated_cae_value_eur'] for v in eligible)
        total_kwh_savings = sum(v['estimated_kwh_savings'] for v in eligible)
        
        print(f"\n💰 Potential CAE Value:")
        print(f"   Total estimated value: €{total_cae_value:,.2f}")
        print(f"   Total kWh savings/year: {total_kwh_savings:,.0f} kWh")
        
        print(f"\n🏆 Top Opportunities (by CAE value):")
        for idx, vehicle in enumerate(eligible[:5], 1):
            print(f"   {idx}. {vehicle['matricula']}")
            print(f"      CAE Value: €{vehicle['estimated_cae_value_eur']:,.2f}")
            print(f"      Annual Savings: {vehicle['estimated_kwh_savings']:,.0f} kWh")
            print(f"      Vehicle: {vehicle['vehicle_ref'].get('marca', 'N/A')} {vehicle['vehicle_ref'].get('modelo', 'N/A')}")
    
    print("\n" + "="*70)

def main():
    """Main execution"""
    print("🚀 CAE Calculator - MongoDB Setup & DGT Import")
    print("="*70)
    
    # Connect to MongoDB
    client = connect_mongodb()
    if not client:
        return
    
    db = client[DB_NAME]
    print(f"✅ Using database: {DB_NAME}")
    
    # Create collections and indexes
    print("\n📦 Creating collections and indexes...")
    create_collections(db)
    
    # Import vehicle data from PDFs
    pdf_directory = "/home/user/uploaded_files"
    pdf_files = [
        f"{pdf_directory}/2860LZG.pdf",
        f"{pdf_directory}/3191MGK.pdf",
        f"{pdf_directory}/5442MFB.pdf",
        f"{pdf_directory}/1022LKX.pdf",
        f"{pdf_directory}/0155MXR.pdf",
    ]
    
    print("\n📥 Importing vehicle data from DGT PDFs...")
    import_vehicle_data(db, pdf_files)
    
    # Generate summary report
    generate_summary_report(db)
    
    print("\n✅ Setup complete! MongoDB is ready for CAE calculations.")
    print(f"\n🔗 Database: {DB_NAME}")
    print("   Collections:")
    print("   - vehicles: Raw DGT vehicle data")
    print("   - tra050_analysis: TRA050 eligibility and calculations")
    print("   - tra_fichas_catalog: TRA measures catalog")

if __name__ == "__main__":
    main()
