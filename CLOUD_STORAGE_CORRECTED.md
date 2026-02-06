# 🗄️ Cloud Storage - CORRECTED Folder Structure

## ✅ **UPDATED Taxonomy (As Requested)**

```
gs://spain-dgt/
└── {FILIACIÓN}/              ← Document type (TRA050, TRA010, TRA020, etc.)
    └── {SESSION_ID}/          ← User session ID
        └── {MATRICULA}/       ← Vehicle registration (1234ABC, 5678DEF, etc.)
            ├── dgt/           ← DGT documents (PDFs)
            │   └── 20260206_143022_{filename}.pdf
            └── evidence/      ← Supporting documentation
                └── 20260206_143045_{filename}.jpg
```

### **Real Examples:**

```
gs://spain-dgt/TRA050/user_abc123/1234ABC/dgt/20260206_143022_vehicle_registration.pdf
gs://spain-dgt/TRA050/user_abc123/1234ABC/evidence/20260206_143045_photo1.jpg
gs://spain-dgt/TRA050/user_abc123/1234ABC/evidence/20260206_143112_photo2.jpg

gs://spain-dgt/TRA010/user_xyz789/5678DEF/dgt/20260206_150030_inspection_doc.pdf
gs://spain-dgt/TRA010/user_xyz789/5678DEF/evidence/20260206_150045_damage_photo.jpg

gs://spain-dgt/TRA020/user_test123/9012GHI/dgt/20260206_160015_registration.pdf
```

---

## 📊 **Folder Hierarchy Explanation**

### **Level 1: Filiación (Document Type)**
- **TRA050**: Vehicle eligible for aid
- **TRA010**: Vehicle registration documents
- **TRA020**: Technical inspection documents
- **GENERAL**: Uncategorized documents

**Purpose**: Organize by document category/program type

---

### **Level 2: Session ID (User)**
- **Example**: `user_abc123`, `dbWQxKqDoSe9GQGMfC5fWrfK3vr1`
- **Firebase UID** or anonymous session ID

**Purpose**: Track which user uploaded the documents

---

### **Level 3: Matrícula (Vehicle Registration)**
- **Example**: `1234ABC`, `5678DEF`, `9012GHI`
- **Sanitized**: Spaces removed, uppercase only

**Purpose**: All files for one specific vehicle in one place

---

### **Level 4: Document Category**
- **dgt/**: Official DGT PDF documents
- **evidence/**: Supporting photos and documents

**Purpose**: Separate original documents from evidence

---

## 🔧 **Updated API Usage**

### **Upload DGT PDF:**
```python
from storage_service import CloudStorageService

storage = CloudStorageService()

result = storage.upload_dgt_pdf(
    filiacion="TRA050",           # Document type
    session_id="user_abc123",     # User session
    matricula="1234ABC",          # Vehicle registration
    file_data=pdf_bytes,          # PDF content
    filename="registration.pdf"   # Original filename
)

# Result storage path:
# gs://spain-dgt/TRA050/user_abc123/1234ABC/dgt/20260206_143022_registration.pdf
```

### **Upload Evidence Photo:**
```python
result = storage.upload_evidence(
    filiacion="TRA050",           # Document type
    session_id="user_abc123",     # User session
    matricula="1234ABC",          # Vehicle registration
    file_data=image_bytes,        # Image content
    filename="damage_photo.jpg",  # Original filename
    content_type="image/jpeg"     # MIME type
)

# Result storage path:
# gs://spain-dgt/TRA050/user_abc123/1234ABC/evidence/20260206_143045_damage_photo.jpg
```

### **List Files:**
```python
# List all files for a specific vehicle
files = storage.list_files(
    filiacion="TRA050",
    session_id="user_abc123",
    matricula="1234ABC"
)

# List only DGT documents
files = storage.list_files(
    filiacion="TRA050",
    session_id="user_abc123",
    matricula="1234ABC",
    folder_type="dgt"
)

# List all files for a filiacion
files = storage.list_files(
    filiacion="TRA050"
)
```

---

## 📋 **Integration with Backend API**

### **Update `/api/save-pdf-data` Endpoint:**

```python
@app.route('/api/save-pdf-data', methods=['POST'])
def save_pdf_data():
    try:
        data = request.get_json()
        user_id = get_user_id()
        
        # Extract data
        matricula = data.get('matricula') or data.get('vehicles', [{}])[0].get('matricula')
        filiacion = data.get('filiacion', 'TRA050')  # Default to TRA050
        pdf_data = data.get('pdf_data')
        filename = data.get('filename', 'document.pdf')
        
        if not matricula:
            return jsonify({'success': False, 'error': 'Matricula not found'})
        
        # Upload to Cloud Storage
        storage_result = storage_service.upload_dgt_pdf(
            filiacion=filiacion,
            session_id=user_id,
            matricula=matricula,
            file_data=pdf_data,
            filename=filename
        )
        
        if storage_result['success']:
            # Store metadata in MongoDB
            db.pdf_documents.insert_one({
                'filiacion': filiacion,
                'session_id': user_id,
                'matricula': matricula,
                'storage_path': storage_result['storage_path'],
                'storage_url': storage_result['signed_url'],
                'bucket': storage_result['bucket'],
                'filename': filename,
                'uploaded_at': datetime.utcnow()
            })
            
            return jsonify({
                'success': True,
                'storage_path': storage_result['storage_path'],
                'url': storage_result['signed_url']
            })
        else:
            return jsonify({'success': False, 'error': storage_result.get('error')})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
```

### **Update `/api/evidence/upload` Endpoint:**

```python
@app.route('/api/evidence/upload', methods=['POST'])
def upload_evidence():
    try:
        data = request.get_json()
        user_id = get_user_id()
        
        # Extract data
        matricula = data.get('matricula')
        filiacion = data.get('filiacion', 'TRA050')
        file_data = data.get('file_data')
        filename = data.get('filename', 'evidence.jpg')
        file_type = data.get('file_type', 'image/jpeg')
        
        if not matricula:
            return jsonify({'success': False, 'error': 'Matricula is required'})
        
        # Upload to Cloud Storage
        storage_result = storage_service.upload_evidence(
            filiacion=filiacion,
            session_id=user_id,
            matricula=matricula,
            file_data=file_data,
            filename=filename,
            content_type=file_type
        )
        
        if storage_result['success']:
            # Store metadata in MongoDB
            db.evidence.insert_one({
                'filiacion': filiacion,
                'session_id': user_id,
                'matricula': matricula,
                'storage_path': storage_result['storage_path'],
                'storage_url': storage_result['signed_url'],
                'bucket': storage_result['bucket'],
                'filename': filename,
                'file_type': file_type,
                'uploaded_at': datetime.utcnow()
            })
            
            return jsonify({
                'success': True,
                'storage_path': storage_result['storage_path'],
                'url': storage_result['signed_url']
            })
        else:
            return jsonify({'success': False, 'error': storage_result.get('error')})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
```

---

## 🧪 **Testing Commands**

### **Test Upload DGT PDF:**
```bash
curl -X POST http://localhost:5000/api/save-pdf-data \
  -H "Content-Type: application/json" \
  -H "X-Session-ID: user_abc123" \
  -d '{
    "filiacion": "TRA050",
    "matricula": "1234ABC",
    "filename": "registration.pdf",
    "pdf_data": "base64_encoded_pdf_here"
  }'
```

**Expected Storage Path:**
```
gs://spain-dgt/TRA050/user_abc123/1234ABC/dgt/20260206_143022_registration.pdf
```

---

### **Test Upload Evidence:**
```bash
curl -X POST http://localhost:5000/api/evidence/upload \
  -H "Content-Type: application/json" \
  -H "X-Session-ID: user_abc123" \
  -d '{
    "filiacion": "TRA050",
    "matricula": "1234ABC",
    "filename": "photo.jpg",
    "file_type": "image/jpeg",
    "file_data": "base64_encoded_image_here"
  }'
```

**Expected Storage Path:**
```
gs://spain-dgt/TRA050/user_abc123/1234ABC/evidence/20260206_143045_photo.jpg
```

---

## 📊 **Benefits of This Structure**

### **1. Document Type Organization (Filiación)**
- ✅ All TRA050 documents in one place
- ✅ Easy to filter by program type
- ✅ Clear categorization for compliance

### **2. User Tracking (Session ID)**
- ✅ Audit trail of who uploaded what
- ✅ Multiple users can work with same vehicle
- ✅ User activity tracking

### **3. Vehicle Identification (Matrícula)**
- ✅ All files for one vehicle grouped together
- ✅ Easy to find all documents for a specific vehicle
- ✅ Clear ownership

### **4. Document Category (dgt/ or evidence/)**
- ✅ Original PDFs separate from photos
- ✅ Clear document types
- ✅ Easy filtering and reporting

---

## ✅ **Summary**

**Corrected Structure:**
```
{Filiación}/{Session}/{Matricula}/dgt/       → Original PDFs
{Filiación}/{Session}/{Matricula}/evidence/  → Supporting docs
```

**Example:**
```
TRA050/user_abc123/1234ABC/dgt/20260206_143022_registration.pdf
TRA050/user_abc123/1234ABC/evidence/20260206_143045_photo.jpg
```

**Updated Files:**
- ✅ `storage_service.py` - Corrected folder structure
- ✅ Function signatures updated with `filiacion` parameter
- ✅ Documentation updated

**Ready for integration!** 🚀

---

*Generated: 2026-02-06 23:16 GMT*  
*Structure: Filiación → Session → Matrícula → Type*  
*Bucket: gs://spain-dgt*
