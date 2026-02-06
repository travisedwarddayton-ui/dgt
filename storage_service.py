"""
Cloud Storage Service for CAE Calculator
Handles file uploads to Google Cloud Storage with organized folder structure
"""

from google.cloud import storage
import os
from datetime import datetime, timedelta
import base64
import mimetypes

class CloudStorageService:
    """
    Manages file uploads to Google Cloud Storage
    
    Folder Structure:
    gs://spain-dgt/
    └── {matricula}/              # Vehicle registration (Filiación)
        └── {session_id}/          # User session
            ├── dgt/               # DGT documents (PDFs)
            │   └── {timestamp}_{filename}.pdf
            └── evidence/          # Supporting documentation
                └── {timestamp}_{filename}.{ext}
    
    Example:
    gs://spain-dgt/1234ABC/user_abc123/dgt/20260206_vehicle_doc.pdf
    gs://spain-dgt/1234ABC/user_abc123/evidence/20260206_photo1.jpg
    """
    
    def __init__(self, credentials_path='/opt/flutter/studio-service-account.json'):
        """Initialize Cloud Storage client"""
        self.credentials_path = credentials_path
        
        # Set credentials environment variable
        if os.path.exists(credentials_path):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
        else:
            print(f"⚠️  Warning: Credentials file not found at {credentials_path}")
        
        try:
            self.client = storage.Client()
            self.bucket_name = 'spain-dgt'
            self.bucket = self.client.bucket(self.bucket_name)
            print(f"✅ Cloud Storage initialized: gs://{self.bucket_name}")
        except Exception as e:
            print(f"❌ Failed to initialize Cloud Storage: {e}")
            self.client = None
            self.bucket = None
    
    def _sanitize_matricula(self, matricula):
        """
        Sanitize matricula for use as folder name
        Remove spaces, special characters, convert to uppercase
        """
        if not matricula:
            return 'UNKNOWN'
        
        # Remove spaces and special characters
        sanitized = ''.join(c for c in matricula if c.isalnum())
        return sanitized.upper()
    
    def _get_file_extension(self, filename, content_type=None):
        """Get file extension from filename or content type"""
        # Try to get extension from filename
        if '.' in filename:
            return filename.rsplit('.', 1)[1].lower()
        
        # Fallback to content type
        if content_type:
            ext = mimetypes.guess_extension(content_type)
            if ext:
                return ext.lstrip('.')
        
        return 'bin'  # Default binary extension
    
    def upload_dgt_pdf(self, matricula, session_id, file_data, filename):
        """
        Upload DGT PDF document
        
        Args:
            matricula: Vehicle registration number (Filiación)
            session_id: User session ID
            file_data: File bytes or base64 string
            filename: Original filename
        
        Returns:
            dict: {
                'success': bool,
                'storage_path': str,
                'public_url': str,
                'signed_url': str
            }
        """
        try:
            # Decode base64 if needed
            if isinstance(file_data, str):
                file_data = base64.b64decode(file_data)
            
            # Sanitize matricula
            clean_matricula = self._sanitize_matricula(matricula)
            
            # Generate timestamp
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            
            # Build storage path
            storage_path = f"{clean_matricula}/{session_id}/dgt/{timestamp}_{filename}"
            
            # Upload to Cloud Storage
            blob = self.bucket.blob(storage_path)
            blob.upload_from_string(file_data, content_type='application/pdf')
            
            # Generate signed URL (valid for 7 days)
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(days=7),
                method="GET"
            )
            
            return {
                'success': True,
                'storage_path': storage_path,
                'public_url': blob.public_url,
                'signed_url': signed_url,
                'bucket': self.bucket_name
            }
            
        except Exception as e:
            print(f"❌ Failed to upload DGT PDF: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def upload_evidence(self, matricula, session_id, file_data, filename, content_type='image/jpeg'):
        """
        Upload supporting evidence (photos, documents)
        
        Args:
            matricula: Vehicle registration number (Filiación)
            session_id: User session ID
            file_data: File bytes or base64 string
            filename: Original filename
            content_type: MIME type of the file
        
        Returns:
            dict: {
                'success': bool,
                'storage_path': str,
                'public_url': str,
                'signed_url': str
            }
        """
        try:
            # Decode base64 if needed
            if isinstance(file_data, str):
                file_data = base64.b64decode(file_data)
            
            # Sanitize matricula
            clean_matricula = self._sanitize_matricula(matricula)
            
            # Generate timestamp
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            
            # Get file extension
            ext = self._get_file_extension(filename, content_type)
            
            # Build storage path
            storage_path = f"{clean_matricula}/{session_id}/evidence/{timestamp}_{filename}"
            
            # Upload to Cloud Storage
            blob = self.bucket.blob(storage_path)
            blob.upload_from_string(file_data, content_type=content_type)
            
            # Generate signed URL (valid for 7 days)
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(days=7),
                method="GET"
            )
            
            return {
                'success': True,
                'storage_path': storage_path,
                'public_url': blob.public_url,
                'signed_url': signed_url,
                'bucket': self.bucket_name
            }
            
        except Exception as e:
            print(f"❌ Failed to upload evidence: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_files(self, matricula, session_id=None, folder_type=None):
        """
        List files for a matricula
        
        Args:
            matricula: Vehicle registration number
            session_id: Optional session ID filter
            folder_type: Optional folder filter ('dgt' or 'evidence')
        
        Returns:
            list: List of file metadata dicts
        """
        try:
            clean_matricula = self._sanitize_matricula(matricula)
            
            # Build prefix
            if session_id and folder_type:
                prefix = f"{clean_matricula}/{session_id}/{folder_type}/"
            elif session_id:
                prefix = f"{clean_matricula}/{session_id}/"
            else:
                prefix = f"{clean_matricula}/"
            
            # List blobs
            blobs = self.bucket.list_blobs(prefix=prefix)
            
            files = []
            for blob in blobs:
                files.append({
                    'name': blob.name,
                    'size': blob.size,
                    'content_type': blob.content_type,
                    'created': blob.time_created.isoformat() if blob.time_created else None,
                    'updated': blob.updated.isoformat() if blob.updated else None,
                    'public_url': blob.public_url
                })
            
            return files
            
        except Exception as e:
            print(f"❌ Failed to list files: {e}")
            return []
    
    def delete_file(self, storage_path):
        """
        Delete a file from Cloud Storage
        
        Args:
            storage_path: Full path to file in bucket
        
        Returns:
            bool: Success status
        """
        try:
            blob = self.bucket.blob(storage_path)
            blob.delete()
            return True
        except Exception as e:
            print(f"❌ Failed to delete file: {e}")
            return False
    
    def get_signed_url(self, storage_path, expiration_hours=24):
        """
        Generate a signed URL for private file access
        
        Args:
            storage_path: Full path to file in bucket
            expiration_hours: URL validity in hours
        
        Returns:
            str: Signed URL or None
        """
        try:
            blob = self.bucket.blob(storage_path)
            url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(hours=expiration_hours),
                method="GET"
            )
            return url
        except Exception as e:
            print(f"❌ Failed to generate signed URL: {e}")
            return None


# Example usage and testing
if __name__ == "__main__":
    print("🧪 Testing Cloud Storage Service...")
    print()
    
    # Initialize service
    service = CloudStorageService()
    
    # Test upload DGT PDF
    print("📄 Test 1: Upload DGT PDF")
    test_pdf = b"This is a test PDF content"
    result = service.upload_dgt_pdf(
        matricula="1234 ABC",
        session_id="test_session_123",
        file_data=test_pdf,
        filename="vehicle_registration.pdf"
    )
    print(f"   Result: {result}")
    print()
    
    # Test upload evidence
    print("📸 Test 2: Upload Evidence Photo")
    test_image = b"This is a test image content"
    result = service.upload_evidence(
        matricula="1234 ABC",
        session_id="test_session_123",
        file_data=test_image,
        filename="photo_evidence.jpg",
        content_type="image/jpeg"
    )
    print(f"   Result: {result}")
    print()
    
    # Test list files
    print("📋 Test 3: List Files")
    files = service.list_files(matricula="1234 ABC")
    print(f"   Found {len(files)} file(s)")
    for f in files:
        print(f"   - {f['name']} ({f['size']} bytes)")
    print()
    
    print("✅ Cloud Storage Service tests complete!")
