# CAE Calculator REST API - Usage Guide

## 🌐 Base URL

```
http://localhost:5000/api
```

## 📋 Available Endpoints

### 1. Health Check

**GET** `/health`

Check if the API server is running.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2026-02-04T18:51:34.813712",
  "database": "cae_spain"
}
```

---

### 2. Fleet Summary

**GET** `/summary`

Get comprehensive fleet statistics including CAE potential, vehicle breakdowns, and eligibility rates.

**Response**:
```json
{
  "success": true,
  "summary": {
    "total_vehicles": 5,
    "tra050_eligible": 3,
    "tra050_not_eligible": 2,
    "eligibility_rate": 0.6,
    "total_cae_value_eur": 56381.13,
    "total_kwh_savings": 62646,
    "avg_cae_value_eur": 18793.71,
    "max_cae_value_eur": 36057.15,
    "min_cae_value_eur": 7371.54
  },
  "breakdowns": {
    "vehicle_types": [
      {"_id": "FURGONETA", "count": 2},
      {"_id": "CAMION FRIGORIFICO", "count": 1},
      {"_id": "AUTOBUS", "count": 1},
      {"_id": "TURISMO", "count": 1}
    ],
    "fuel_types": [
      {"_id": "diesel", "count": 4},
      {"_id": "hibrido", "count": 1}
    ],
    "categories": [
      {"_id": "N1", "count": 2},
      {"_id": "N2", "count": 1},
      {"_id": "M2", "count": 1},
      {"_id": "M1", "count": 1}
    ]
  }
}
```

**Use Cases**:
- Dashboard overview
- Executive reporting
- Fleet composition analysis

---

### 3. All Vehicles

**GET** `/vehicles`

Get list of all vehicles in the database.

**Response**:
```json
{
  "success": true,
  "count": 5,
  "vehicles": [
    {
      "matricula": "2860LZG",
      "marca": "IVECO",
      "modelo": "70C18",
      "tipo_vehiculo": "CAMION FRIGORIFICO",
      "categoria_vehiculo": "N2",
      "tipo_combustible": "diesel",
      "km_anuales_promedio": 26709,
      "fecha_matriculacion": "2022-07-18",
      "...": "..."
    }
  ]
}
```

---

### 4. Specific Vehicle

**GET** `/vehicles/<matricula>`

Get detailed information for a specific vehicle including TRA050 analysis.

**Example**: `/vehicles/2860LZG`

**Response**:
```json
{
  "success": true,
  "vehicle": {
    "matricula": "2860LZG",
    "marca": "IVECO",
    "modelo": "70C18",
    "bastidor": "ZCFC672C10D707282",
    "tipo_vehiculo": "CAMION FRIGORIFICO",
    "categoria_vehiculo": "N2",
    "tipo_combustible": "diesel",
    "km_anuales_promedio": 26709,
    "ultimo_kilometraje": 71677,
    "fecha_matriculacion": "2022-07-18",
    "fecha_ultima_itv": "2025-07-16",
    "es_renting": true,
    "historial_itv": [
      {"fecha": "2023-07-17", "kilometros": 18258},
      {"fecha": "2024-07-18", "kilometros": 40784},
      {"fecha": "2025-07-16", "kilometros": 71677}
    ]
  },
  "tra050_analysis": {
    "ficha": "TRA050",
    "eligible": true,
    "reasons": ["✅ Cumple todos los requisitos TRA050"],
    "estimated_cae_value_eur": 36057.15,
    "estimated_kwh_savings": 40064,
    "baseline_consumption_kwh": 58760,
    "replacement_consumption_kwh": 18696
  }
}
```

**Use Cases**:
- Vehicle detail pages
- Individual vehicle reports
- Customer proposals

---

### 5. Eligible Vehicles

**GET** `/tra050/eligible`

Get all vehicles eligible for TRA050, sorted by CAE value.

**Query Parameters**:
- `sort` (optional): Sort field - `cae_value` (default), `kwh_savings`, `matricula`
- `order` (optional): Sort order - `desc` (default), `asc`

**Examples**:
```
/tra050/eligible                          # Default: by CAE value descending
/tra050/eligible?sort=kwh_savings&order=desc
/tra050/eligible?sort=matricula&order=asc
```

**Response**:
```json
{
  "success": true,
  "count": 3,
  "total_cae_value_eur": 56381.13,
  "total_kwh_savings": 62646,
  "vehicles": [
    {
      "matricula": "2860LZG",
      "eligible": true,
      "estimated_cae_value_eur": 36057.15,
      "estimated_kwh_savings": 40064,
      "vehicle_ref": {
        "marca": "IVECO",
        "modelo": "70C18",
        "tipo_vehiculo": "CAMION FRIGORIFICO",
        "km_anuales_promedio": 26709
      }
    },
    {
      "matricula": "3191MGK",
      "estimated_cae_value_eur": 12952.44,
      "...": "..."
    }
  ]
}
```

**Use Cases**:
- Opportunity ranking
- Investment prioritization
- Sales pipeline management

---

### 6. Not Eligible Vehicles

**GET** `/tra050/not-eligible`

Get vehicles that don't qualify for TRA050 with reasons.

**Response**:
```json
{
  "success": true,
  "count": 2,
  "vehicles": [
    {
      "matricula": "1022LKX",
      "eligible": false,
      "reasons": ["Categoría no elegible: M2"],
      "vehicle_ref": {
        "marca": "MERCEDES",
        "modelo": "SPRINTER",
        "tipo_vehiculo": "AUTOBUS"
      }
    },
    {
      "matricula": "0155MXR",
      "eligible": false,
      "reasons": ["Tipo combustible no elegible: hibrido"],
      "vehicle_ref": {
        "marca": "PEUGEOT",
        "modelo": "208 5P GT HYBRID 136 E"
      }
    }
  ]
}
```

**Use Cases**:
- Explain why vehicles don't qualify
- Suggest alternative measures (future TRA fichas)
- Customer education

---

### 7. Top Opportunities

**GET** `/tra050/top-opportunities`

Get the highest-value CAE opportunities.

**Query Parameters**:
- `limit` (optional): Number of results (default: 5)

**Example**: `/tra050/top-opportunities?limit=3`

**Response**:
```json
{
  "success": true,
  "count": 3,
  "opportunities": [
    {
      "matricula": "2860LZG",
      "estimated_cae_value_eur": 36057.15,
      "estimated_kwh_savings": 40064,
      "vehicle_ref": {
        "marca": "IVECO",
        "modelo": "70C18",
        "km_anuales_promedio": 26709
      }
    },
    {
      "matricula": "3191MGK",
      "estimated_cae_value_eur": 12952.44,
      "...": "..."
    },
    {
      "matricula": "5442MFB",
      "estimated_cae_value_eur": 7371.54,
      "...": "..."
    }
  ]
}
```

**Use Cases**:
- Homepage highlights
- Quick wins identification
- Executive dashboards

---

### 8. TRA Fichas Catalog

**GET** `/tra_fichas`

Get all active TRA measure definitions.

**Response**:
```json
{
  "success": true,
  "count": 1,
  "fichas": [
    {
      "ficha_code": "TRA050",
      "title": "Sustitución de vehículo de combustión por vehículo eléctrico puro",
      "description": "Replacement of combustion vehicle with pure electric vehicle",
      "sector": "Transport",
      "eligible_categories": ["M1", "N1", "N2", "N3"],
      "eligible_fuel_types": ["diesel", "gasolina"],
      "min_possession_years": 1,
      "typical_cae_value_per_kwh": 0.09,
      "lifetime_years": 10,
      "priority_rank": 1,
      "active": true
    }
  ]
}
```

---

### 9. Specific TRA Ficha

**GET** `/tra_fichas/<ficha_code>`

Get details for a specific TRA measure.

**Example**: `/tra_fichas/TRA050`

**Response**:
```json
{
  "success": true,
  "ficha": {
    "ficha_code": "TRA050",
    "title": "Sustitución de vehículo de combustión por vehículo eléctrico puro",
    "eligible_categories": ["M1", "N1", "N2", "N3"],
    "eligible_fuel_types": ["diesel", "gasolina"],
    "min_possession_years": 1,
    "typical_cae_value_per_kwh": 0.09
  }
}
```

---

## 🔧 Integration Examples

### Python (requests)

```python
import requests

BASE_URL = "http://localhost:5000/api"

# Get summary
response = requests.get(f"{BASE_URL}/summary")
data = response.json()
print(f"Total CAE Value: €{data['summary']['total_cae_value_eur']:,.2f}")

# Get top opportunities
response = requests.get(f"{BASE_URL}/tra050/top-opportunities?limit=5")
opportunities = response.json()['opportunities']
for opp in opportunities:
    print(f"{opp['matricula']}: €{opp['estimated_cae_value_eur']:,.2f}")

# Check specific vehicle
matricula = "2860LZG"
response = requests.get(f"{BASE_URL}/vehicles/{matricula}")
vehicle_data = response.json()
print(f"Eligible: {vehicle_data['tra050_analysis']['eligible']}")
```

### JavaScript (fetch)

```javascript
const BASE_URL = "http://localhost:5000/api";

// Get summary
fetch(`${BASE_URL}/summary`)
  .then(response => response.json())
  .then(data => {
    console.log(`Total CAE Value: €${data.summary.total_cae_value_eur.toLocaleString()}`);
  });

// Get eligible vehicles
fetch(`${BASE_URL}/tra050/eligible`)
  .then(response => response.json())
  .then(data => {
    data.vehicles.forEach(vehicle => {
      console.log(`${vehicle.matricula}: €${vehicle.estimated_cae_value_eur.toLocaleString()}`);
    });
  });
```

### Flutter (http package)

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

const String baseUrl = "http://localhost:5000/api";

// Get summary
Future<Map<String, dynamic>> getSummary() async {
  final response = await http.get(Uri.parse('$baseUrl/summary'));
  if (response.statusCode == 200) {
    return json.decode(response.body);
  } else {
    throw Exception('Failed to load summary');
  }
}

// Get eligible vehicles
Future<List<dynamic>> getEligibleVehicles() async {
  final response = await http.get(Uri.parse('$baseUrl/tra050/eligible'));
  if (response.statusCode == 200) {
    final data = json.decode(response.body);
    return data['vehicles'];
  } else {
    throw Exception('Failed to load vehicles');
  }
}

// Usage
void main() async {
  final summary = await getSummary();
  print('Total CAE: €${summary['summary']['total_cae_value_eur']}');
  
  final vehicles = await getEligibleVehicles();
  for (var vehicle in vehicles) {
    print('${vehicle['matricula']}: €${vehicle['estimated_cae_value_eur']}');
  }
}
```

### cURL Examples

```bash
# Health check
curl http://localhost:5000/api/health

# Get summary (pretty-printed)
curl -s http://localhost:5000/api/summary | jq '.summary'

# Get top 3 opportunities
curl -s "http://localhost:5000/api/tra050/top-opportunities?limit=3" | jq '.opportunities[] | {matricula, cae_value: .estimated_cae_value_eur}'

# Get specific vehicle
curl -s http://localhost:5000/api/vehicles/2860LZG | jq '{matricula: .vehicle.matricula, eligible: .tra050_analysis.eligible, cae_value: .tra050_analysis.estimated_cae_value_eur}'

# Get eligible vehicles sorted by kWh savings
curl -s "http://localhost:5000/api/tra050/eligible?sort=kwh_savings&order=desc" | jq '.vehicles[] | {matricula, kwh: .estimated_kwh_savings}'
```

---

## 🔒 Error Handling

All endpoints return consistent error responses:

**404 Not Found**:
```json
{
  "success": false,
  "error": "Vehicle 9999XXX not found"
}
```

**500 Internal Server Error**:
```json
{
  "success": false,
  "error": "Database connection failed"
}
```

**Always check the `success` field** before processing data.

---

## 🚀 Performance Tips

1. **Use specific endpoints**: Instead of fetching all vehicles and filtering, use `/tra050/eligible`
2. **Limit results**: Use `?limit=N` for top opportunities
3. **Cache summary data**: The summary endpoint is computationally expensive
4. **Batch queries**: The API supports concurrent requests

---

## 📞 Support

- **API Documentation**: This file
- **Database Schema**: See README.md
- **Server Logs**: `/home/user/cae_calculator/api_server.log`
- **Test Script**: `/home/user/cae_calculator/query_database.py`

---

**API Version**: 1.0  
**Last Updated**: February 2026  
**Base URL**: `http://localhost:5000/api`
