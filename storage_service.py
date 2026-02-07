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
    
    NEW Folder Structure:
    gs://spain-dgt/
    └── {company_name}/            # Company name (e.g., "AyudasElectricas")
        └── {matricula}/           # Vehicle registration (e.g., 1234ABC)
            └── {fisur}/           # Document type (TRA010, TRA020, or TRA050)
                └── {timestamp}_{filename}.{ext}
    
    Examples:
    gs://spain-dgt/AyudasElectricas/1234ABC/TRA050/20260207_vehicle_doc.pdf
    gs://spain-dgt/AyudasElectricas/5678DEF/TRA010/20260207_inspection.pdf
    gs://spain-dgt/AyudasElectricas/9999XYZ/TRA020/20260207_certificate.pdf
    gs://spain-dgt/AyudasElectricas/1234ABC/evidence/20260207_damage_photo.jpg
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
    
    def upload_document(self, company_name, matricula, fisur, file_data, filename, content_type='application/pdf'):
        """
        Upload a document to Cloud Storage with new folder structure
        
        Args:
            company_name (str): Company name (e.g., "AyudasElectricas")
            matricula (str): Vehicle registration plate (e.g., "1234ABC")
            fisur (str): Document type - must be one of: TRA010, TRA020, TRA050, or 'evidence'
            file_data (bytes): File content as bytes
            filename (str): Original filename
            content_type (str): MIME type of the file
        
        Returns:
            dict: Upload result with storage path and URLs
        """
        if not self.bucket:
            raise Exception("Cloud Storage not initialized")
        
        # Validate fisur
        valid_fisur = ['TRA010', 'TRA020', 'TRA050', 'evidence']
        if fisur not in valid_fisur:
            raise ValueError(f"Invalid fisur: {fisur}. Must be one of: {', '.join(valid_fisur)}")
        
        try:
            # Generate timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Clean filename (remove any path components)
            clean_filename = os.path.basename(filename)
            
            # Build path: {company}/{matricula}/{fisur}/{timestamp}_{filename}
            blob_path = f"{company_name}/{matricula}/{fisur}/{timestamp}_{clean_filename}"
            
            # Upload file
            blob = self.bucket.blob(blob_path)
            
            # If file_data is a string (Base64), decode it
            if isinstance(file_data, str):
                if 'base64,' in file_data:
                    file_data = file_data.split('base64,')[1]
                file_data = base64.b64decode(file_data)
            
            blob.upload_from_string(file_data, content_type=content_type)
            
            # Generate signed URL (7 days expiration)
            signed_url = blob.generate_signed_url(
                version='v4',
                expiration=timedelta(days=7),
                method='GET'
            )
            
            result = {
                'success': True,
                'storage_path': blob_path,
                'full_path': f'gs://{self.bucket_name}/{blob_path}',
                'public_url': f'https://storage.googleapis.com/{self.bucket_name}/{blob_path}',
                'signed_url': signed_url,
                'bucket': self.bucket_name,
                'company': company_name,
                'matricula': matricula,
                'fisur': fisur
            }
            
            print(f"✅ Uploaded: {blob_path}")
            return result
            
        except Exception as e:
            print(f"❌ Upload failed: {e}")
            raise
    
    def list_files(self, company_name, matricula, fisur=None):
        """
        List files for a specific company/matricula/fisur
        
        Args:
            company_name (str): Company name
            matricula (str): Vehicle registration
            fisur (str, optional): Document type filter (TRA010, TRA020, TRA050, evidence)
        
        Returns:
            list: List of file information dictionaries
        """
        if not self.bucket:
            raise Exception("Cloud Storage not initialized")
        
        try:
            # Build prefix
            if fisur:
                prefix = f"{company_name}/{matricula}/{fisur}/"
            else:
                prefix = f"{company_name}/{matricula}/"
            
            blobs = self.bucket.list_blobs(prefix=prefix)
            
            files = []
            for blob in blobs:
                # Skip directory markers
                if blob.name.endswith('/'):
                    continue
                
                # Generate signed URL
                signed_url = blob.generate_signed_url(
                    version='v4',
                    expiration=timedelta(days=7),
                    method='GET'
                )
                
                file_info = {
                    'name': os.path.basename(blob.name),
                    'path': f'gs://{self.bucket_name}/{blob.name}',
                    'full_path': blob.name,
                    'size': blob.size,
                    'content_type': blob.content_type,
                    'created': blob.time_created.isoformat() if blob.time_created else None,
                    'updated': blob.updated.isoformat() if blob.updated else None,
                    'signed_url': signed_url
                }
                files.append(file_info)
            
            return files
            
        except Exception as e:
            print(f"❌ List files failed: {e}")
            raise
    
    def delete_file(self, storage_path):
        """
        Delete a file from Cloud Storage
        
        Args:
            storage_path (str): Path to file (e.g., "company/1234ABC/TRA050/file.pdf")
        
        Returns:
            bool: True if successful
        """
        if not self.bucket:
            raise Exception("Cloud Storage not initialized")
        
        try:
            blob = self.bucket.blob(storage_path)
            blob.delete()
            print(f"✅ Deleted: {storage_path}")
            return True
            
        except Exception as e:
            print(f"❌ Delete failed: {e}")
            raise
    
    def get_signed_url(self, storage_path, expiration_hours=168):
        """
        Get a signed URL for a file
        
        Args:
            storage_path (str): Path to file
            expiration_hours (int): URL expiration in hours (default: 168 = 7 days)
        
        Returns:
            str: Signed URL
        """
        if not self.bucket:
            raise Exception("Cloud Storage not initialized")
        
        try:
            # Remove gs:// prefix if present
            if storage_path.startswith('gs://'):
                storage_path = storage_path.replace(f'gs://{self.bucket_name}/', '')
            
            blob = self.bucket.blob(storage_path)
            
            signed_url = blob.generate_signed_url(
                version='v4',
                expiration=timedelta(hours=expiration_hours),
                method='GET'
            )
            
            return signed_url
            
        except Exception as e:
            print(f"❌ Get signed URL failed: {e}")
            raise

# Test the service if run directly
if __name__ == "__main__":
    print("🧪 Testing Cloud Storage Service with NEW schema")
    print("=" * 60)
    
    try:
        storage = CloudStorageService()
        print("✅ Cloud Storage service initialized")
        
    except Exception as e:
        print(f"❌ Error: {e}")
