# ⚡ ayudaselectricas.AI

**Your Intelligent Assistant for Spanish Electric Vehicle Subsidies**

![Version](https://img.shields.io/badge/version-2.0-blue)
![Status](https://img.shields.io/badge/status-production-green)
![License](https://img.shields.io/badge/license-proprietary-red)

---

## 🌟 Overview

**ayudaselectricas.AI** is an AI-powered platform that analyzes vehicle eligibility for Spanish CAE (Certificados de Ahorro Energético) subsidy programs. It provides instant analysis of ITV documents and generates comprehensive eligibility reports.

### Key Features

- ⚡ **AI-Powered Analysis** - Intelligent document processing and eligibility detection
- 📤 **Easy Upload** - Drag & drop PDF processing
- 📊 **Instant Results** - Real-time TRA measure analysis (TRA050, TRA010, TRA020)
- 💬 **WhatsApp Integration** - One-click report sharing
- 📈 **Analytics Dashboard** - Comprehensive fleet insights
- 🗺️ **Geographic Visualization** - Interactive map with 28 ITV stations across Spain
- 🔒 **Privacy-First** - Session-based, no login required

---

## 🎯 3-Step Workflow

### Step 1: 📤 Upload Documents
- Drag & drop ITV PDF files
- Multi-file support
- Real-time processing

### Step 2: 📊 Summary & WhatsApp
- View TRA eligibility cards
- See CAE values and kWh savings
- Send comprehensive WhatsApp report

### Step 3: 📈 Analytics Dashboard
- KPI cards (vehicles, eligibility rate, CAE value, kWh savings)
- TRA distribution charts
- Top vehicles analysis
- Geographic map visualization

---

## 🚀 Tech Stack

### Frontend
- **HTML5/CSS3** - Modern responsive design
- **JavaScript** - Vanilla JS for optimal performance
- **Chart.js** - Data visualization
- **Leaflet.js** - Interactive maps
- **Glassmorphism UI** - Modern gradient design

### Backend
- **Python Flask** - REST API server
- **MongoDB Atlas** - Cloud database
- **PyMongo** - Database driver
- **Firebase Admin SDK** - Optional cloud services

### Integration
- **WhatsApp API** - Report delivery
- **PDF Processing** - Document parsing
- **Session Management** - Ephemeral data storage

---

## 📦 Installation

### Prerequisites
```bash
Python 3.8+
MongoDB Atlas account (or local MongoDB)
```

### Setup
```bash
# Clone repository
git clone https://github.com/travisedwarddayton-ui/dgt.git
cd dgt

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export MONGO_URI="your_mongodb_connection_string"

# Run server
python3 api_server.py
```

### Access
```
Local: http://localhost:5000
```

---

## 🎨 Brand Identity

### Color Palette
- **Primary Gradient**: #10b981 (Green) → #3b82f6 (Blue) → #8b5cf6 (Purple)
- **TRA050**: #10b981 (Electrification)
- **TRA010**: #3b82f6 (Tires)
- **TRA020**: #f59e0b (Telematics)

### Typography
- **Font**: Inter, -apple-system, BlinkMacSystemFont
- **Weight**: 900 (Ultra Bold for headings)
- **Letter Spacing**: -2px (Tight, modern)

---

## 📊 API Endpoints

### Upload & Processing
```
POST /api/upload-pdf?session_id=SESSION_ID
```

### Data Retrieval
```
GET /api/vehicles?session_id=SESSION_ID
GET /api/combined-summary (Header: X-Session-ID)
GET /api/analytics?session_id=SESSION_ID
```

### TRA Measures
```
GET /api/tra050/eligible?session_id=SESSION_ID
GET /api/tra010/eligible?session_id=SESSION_ID
GET /api/tra020/eligible?session_id=SESSION_ID
```

### Health Check
```
GET /api/health
```

---

## 🗂️ Project Structure

```
cae_calculator/
├── api_server.py              # Main Flask API server
├── auth.py                    # Authentication module (commented out)
├── static/
│   ├── index.html            # Main 3-step workflow
│   ├── analytics_v2.html     # Analytics dashboard
│   ├── analytics_v2_loader_dgt_fixed.js  # Charts & maps
│   ├── mobile.html           # Mobile optimized version
│   └── upload.html           # Legacy upload page
├── docs/
│   ├── AYUDASELECTRICAS_AI_BRAND.md     # Brand guide
│   ├── API_STRUCTURE_FIX.md              # API documentation
│   ├── UPLOAD_FIX.md                     # Technical fixes
│   └── SESSION_BASED_SYSTEM.md           # Architecture
└── requirements.txt          # Python dependencies
```

---

## 🧪 Testing

### Manual Testing
1. Open http://localhost:5000
2. Upload a sample ITV PDF
3. Verify TRA eligibility cards display
4. Test WhatsApp report generation
5. Navigate to analytics dashboard

### API Testing
```bash
# Health check
curl http://localhost:5000/api/health

# Upload test (replace with actual file)
curl -X POST -F "file=@test.pdf" \
  "http://localhost:5000/api/upload-pdf?session_id=test_123"

# Get summary
curl -H "X-Session-ID: test_123" \
  http://localhost:5000/api/combined-summary
```

---

## 📱 WhatsApp Integration

**Target Number**: +34695651093

**Report Format**:
```
⚡ *Informe CAE - ayudaselectricas.AI*

📊 *Resumen de Elegibilidad TRA*
• Total Vehículos: [N]

🔋 *TRA050 - Electrificación*
• Elegibles: [N] ([X]%)
• Valor CAE: €[AMOUNT]
• Ahorro: [N] kWh/año

[... TRA010 and TRA020 sections ...]

📊 ID Sesión: [SESSION_ID]
⚡ ayudaselectricas.AI - Powered by AI
🔗 https://ayudaselectricas.ai
```

---

## 🔐 Security & Privacy

### Session-Based Architecture
- **No user accounts** - Anonymous sessions
- **Ephemeral data** - Session lifetime only
- **No PII storage** - Privacy-first design
- **MongoDB isolation** - Data filtered by session_id

### Authentication (Optional)
Authentication code is commented out for development. To enable:
1. Uncomment authentication sections in `api_server.py`
2. Set up MongoDB `users` and `sessions` collections
3. Configure authentication middleware

---

## 🌍 Geographic Coverage

**ITV Stations**: 28 locations across Spain
- **Galicia**: 5 stations
- **Madrid**: 3 stations
- **Cataluña**: 5 stations
- **Valencia**: 4 stations
- **Andalucía**: 5 stations
- **País Vasco**: 3 stations
- **Other regions**: 3 stations

---

## 📈 Analytics Features

### KPI Cards
- Total Vehicles
- Eligibility Rate
- Total CAE Value (€)
- Total kWh Savings

### Visualizations
- TRA Distribution Donut Chart
- Eligibility Gauge
- Top 10 Vehicles by CAE
- Vehicle Categories Bar Chart
- Geographic ITV Station Map

---

## 🚧 Known Issues & Fixes

### Recent Fixes
- ✅ Upload endpoint corrected (`/api/upload-pdf`)
- ✅ API response structure aligned
- ✅ WhatsApp report generation fixed
- ✅ Null safety added throughout
- ✅ Eligibility rate calculation implemented

See `docs/` folder for detailed fix documentation.

---

## 🛠️ Development

### Running in Development Mode
```bash
export FLASK_ENV=development
python3 api_server.py
```

### Code Style
- **Python**: PEP 8 compliant
- **JavaScript**: ES6+ features
- **HTML/CSS**: BEM methodology

### Git Workflow
```bash
# Feature development
git checkout -b feature/your-feature
git commit -m "Add: your feature description"
git push origin feature/your-feature

# Bug fixes
git checkout -b fix/bug-description
git commit -m "Fix: bug description"
git push origin fix/bug-description
```

---

## 📞 Contact & Support

**WhatsApp**: +34695651093  
**Web**: https://ayudaselectricas.ai  
**Repository**: https://github.com/travisedwarddayton-ui/dgt

---

## 📄 License

Proprietary - All rights reserved

---

## 🙏 Acknowledgments

- **DGT** - Dirección General de Tráfico (data source)
- **Chart.js** - Data visualization library
- **Leaflet.js** - Interactive maps
- **OpenStreetMap** - Map tiles

---

## 📝 Changelog

### Version 2.0 (February 2025)
- ⚡ Complete rebrand to ayudaselectricas.AI
- 🎨 Modern gradient UI design
- 📱 WhatsApp integration
- 🗺️ OpenStreetMap geographic visualization
- 🔒 Session-based privacy architecture
- 📊 Enhanced analytics dashboard

### Version 1.0 (Initial Release)
- 📤 PDF upload functionality
- 📊 TRA measure analysis
- 📈 Basic analytics dashboard

---

**Built with ❤️ for the Spanish electric vehicle ecosystem**

**Last Updated**: February 5, 2026  
**Status**: ✅ Production Ready
