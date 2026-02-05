#!/usr/bin/env python3
"""
Vector Embeddings Module
Generate and store embeddings for vehicle data for semantic search
"""

from pymongo import MongoClient
from datetime import datetime
import json

MONGO_URI = "REDACTED_DB_URL"
DB_NAME = "cae_spain"

def get_db():
    """Get database connection"""
    client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
    return client[DB_NAME]

def generate_vehicle_text(vehicle: dict) -> str:
    """
    Generate text representation of vehicle for embedding
    
    Args:
        vehicle: Vehicle document
    
    Returns:
        Text representation
    """
    parts = []
    
    # Basic info
    if vehicle.get('matricula'):
        parts.append(f"Matrícula: {vehicle['matricula']}")
    if vehicle.get('marca'):
        parts.append(f"Marca: {vehicle['marca']}")
    if vehicle.get('modelo'):
        parts.append(f"Modelo: {vehicle['modelo']}")
    if vehicle.get('categoria_vehiculo'):
        parts.append(f"Categoría: {vehicle['categoria_vehiculo']}")
    if vehicle.get('tipo_combustible'):
        parts.append(f"Combustible: {vehicle['tipo_combustible']}")
    if vehicle.get('tipo_vehiculo'):
        parts.append(f"Tipo: {vehicle['tipo_vehiculo']}")
    
    # Technical details
    if vehicle.get('km_anuales_promedio'):
        parts.append(f"Kilómetros anuales: {vehicle['km_anuales_promedio']}")
    if vehicle.get('fecha_matriculacion'):
        parts.append(f"Fecha matriculación: {vehicle['fecha_matriculacion']}")
    
    return " | ".join(parts)

def generate_simple_embedding(text: str, dimension: int = 384) -> list:
    """
    Generate simple hash-based embedding for text
    This is a placeholder - in production, use OpenAI, Cohere, or HuggingFace
    
    Args:
        text: Text to embed
        dimension: Embedding dimension
    
    Returns:
        List of floats representing the embedding
    """
    import hashlib
    import struct
    
    # Create deterministic hash-based embedding
    text_bytes = text.encode('utf-8')
    embedding = []
    
    for i in range(0, dimension, 4):
        # Use different hash seeds for each segment
        hash_obj = hashlib.sha256(f"{text}_{i}".encode())
        hash_bytes = hash_obj.digest()
        
        # Convert first 4 bytes to float
        value = struct.unpack('f', hash_bytes[:4])[0]
        
        # Normalize to [-1, 1]
        normalized = max(-1.0, min(1.0, value / 1e10))
        embedding.append(normalized)
    
    # Ensure exact dimension
    embedding = embedding[:dimension]
    
    # Normalize vector to unit length
    magnitude = sum(x**2 for x in embedding) ** 0.5
    if magnitude > 0:
        embedding = [x / magnitude for x in embedding]
    
    return embedding

def add_embedding_to_vehicle(vehicle_id: str, user_email: str) -> dict:
    """
    Generate and store embedding for a vehicle
    
    Args:
        vehicle_id: Vehicle matricula
        user_email: User email who owns the vehicle
    
    Returns:
        dict with success status
    """
    try:
        db = get_db()
        vehicles_col = db['vehicles']
        embeddings_col = db['vehicle_embeddings']
        
        # Get vehicle data
        vehicle = vehicles_col.find_one({
            'matricula': vehicle_id,
            'user_email': user_email
        })
        
        if not vehicle:
            return {'success': False, 'error': 'Vehicle not found'}
        
        # Generate text representation
        vehicle_text = generate_vehicle_text(vehicle)
        
        # Generate embedding
        embedding = generate_simple_embedding(vehicle_text)
        
        # Store embedding
        embedding_doc = {
            'matricula': vehicle_id,
            'user_email': user_email,
            'embedding': embedding,
            'text': vehicle_text,
            'created_at': datetime.now(),
            'dimension': len(embedding)
        }
        
        # Upsert embedding
        embeddings_col.update_one(
            {'matricula': vehicle_id, 'user_email': user_email},
            {'$set': embedding_doc},
            upsert=True
        )
        
        return {
            'success': True,
            'matricula': vehicle_id,
            'dimension': len(embedding)
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def generate_embeddings_for_user(user_email: str) -> dict:
    """
    Generate embeddings for all vehicles of a user
    
    Args:
        user_email: User email
    
    Returns:
        dict with success status and count
    """
    try:
        db = get_db()
        vehicles_col = db['vehicles']
        
        # Get all user vehicles
        vehicles = list(vehicles_col.find({'user_email': user_email}))
        
        success_count = 0
        failed_count = 0
        
        for vehicle in vehicles:
            result = add_embedding_to_vehicle(vehicle['matricula'], user_email)
            if result['success']:
                success_count += 1
            else:
                failed_count += 1
        
        return {
            'success': True,
            'total_vehicles': len(vehicles),
            'success_count': success_count,
            'failed_count': failed_count
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def cosine_similarity(vec1: list, vec2: list) -> float:
    """Calculate cosine similarity between two vectors"""
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = sum(a**2 for a in vec1) ** 0.5
    mag2 = sum(b**2 for b in vec2) ** 0.5
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
    
    return dot_product / (mag1 * mag2)

def semantic_search_vehicles(query: str, user_email: str, limit: int = 10) -> dict:
    """
    Search vehicles using semantic similarity
    
    Args:
        query: Search query
        user_email: User email
        limit: Maximum results
    
    Returns:
        dict with search results
    """
    try:
        db = get_db()
        embeddings_col = db['embedding']
        vehicles_col = db['vehicles']
        
        # Generate query embedding
        query_embedding = generate_simple_embedding(query)
        
        # Get all user vehicle embeddings
        user_embeddings = list(embeddings_col.find({'user_email': user_email}))
        
        if not user_embeddings:
            return {
                'success': True,
                'results': [],
                'message': 'No embeddings found for user vehicles'
            }
        
        # Calculate similarities
        results = []
        for emb_doc in user_embeddings:
            similarity = cosine_similarity(query_embedding, emb_doc['embedding'])
            
            # Get vehicle data
            vehicle = vehicles_col.find_one({
                'matricula': emb_doc['matricula'],
                'user_email': user_email
            })
            
            if vehicle:
                results.append({
                    'matricula': emb_doc['matricula'],
                    'similarity': similarity,
                    'vehicle': vehicle,
                    'text': emb_doc.get('text', '')
                })
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        results = results[:limit]
        
        return {
            'success': True,
            'query': query,
            'results': results,
            'count': len(results)
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def setup_embeddings_collection():
    """Setup embeddings collection with indexes"""
    try:
        db = get_db()
        
        # Create embeddings collection
        if 'vehicle_embeddings' not in db.list_collection_names():
            db.create_collection('vehicle_embeddings')
        
        embeddings_col = db['vehicle_embeddings']
        
        # Create indexes
        embeddings_col.create_index([('matricula', 1), ('user_email', 1)], unique=True)
        embeddings_col.create_index('user_email')
        embeddings_col.create_index('created_at')
        
        print("✅ Embeddings collection created with indexes")
        
        return {'success': True}
        
    except Exception as e:
        print(f"❌ Error setting up embeddings collection: {e}")
        return {'success': False, 'error': str(e)}

if __name__ == '__main__':
    print("🔧 Setting up vector embeddings system...")
    setup_embeddings_collection()
    print("\n✅ Vector embeddings system ready!")
    print("\n📝 Note: Currently using simple hash-based embeddings.")
    print("   For production, integrate OpenAI, Cohere, or HuggingFace embeddings.")
