# pii_tokenizer.py
import requests
import json
import hashlib
import sqlite3
from typing import Dict, List, Tuple
from datetime import datetime
import config

class PIITokenizer:
    def __init__(self):
        self.endpoint = config.AZURE_ENDPOINT
        self.api_key = config.AZURE_API_KEY
        self.db_path = config.DB_PATH
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database for token mapping"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS token_map (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_value TEXT NOT NULL,
                token TEXT UNIQUE NOT NULL,
                entity_type TEXT NOT NULL,
                confidence_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for fast lookups
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_original 
            ON token_map(original_value)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_token 
            ON token_map(token)
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")
    
    def _generate_token(self, value: str, entity_type: str) -> str:
        """Generate a consistent token for a PII value"""
        # Use hash to ensure same value always gets same token
        hash_obj = hashlib.sha256(value.lower().encode())
        hash_hex = hash_obj.hexdigest()[:12]
        return f"TOKEN_{entity_type.upper()}_{hash_hex.upper()}"
    
    def _store_or_update_token(self, original: str, token: str, 
                               entity_type: str, confidence: float):
        """Store or update token mapping in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if token already exists
        cursor.execute('SELECT id FROM token_map WHERE token = ?', (token,))
        existing = cursor.fetchone()
        
        if existing:
            # Update last_seen
            cursor.execute('''
                UPDATE token_map 
                SET last_seen = ?, confidence_score = ?
                WHERE token = ?
            ''', (datetime.now(), confidence, token))
        else:
            # Insert new
            cursor.execute('''
                INSERT INTO token_map 
                (original_value, token, entity_type, confidence_score)
                VALUES (?, ?, ?, ?)
            ''', (original, token, entity_type, confidence))
        
        conn.commit()
        conn.close()
    
    def detect_pii(self, text: str) -> Dict:
        """Call Azure AI Language PII Detection API"""
        url = f"{self.endpoint}language/:analyze-text?api-version={config.API_VERSION}"
        
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "kind": "PiiEntityRecognition",
            "parameters": {
                "modelVersion": config.MODEL_VERSION,
                "redactionPolicy": {
                    "policyKind": "EntityMask"
                }
            },
            "analysisInput": {
                "documents": [
                    {
                        "id": "1",
                        "language": "en",
                        "text": text
                    }
                ]
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ API Error: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            raise
    
    def tokenize(self, text: str, verbose: bool = True) -> Tuple[str, List[Dict]]:
        """
        Tokenize PII in text with persistent tokens
        
        Args:
            text: Input text with PII
            verbose: Print progress messages
            
        Returns:
            - tokenized_text: Text with PII replaced by tokens
            - entities: List of detected entities with their tokens
        """
        if verbose:
            print(f"\n📝 Processing text ({len(text)} characters)...")
        
        # Detect PII using Azure API
        result = self.detect_pii(text)
        
        if not result.get('results', {}).get('documents'):
            if verbose:
                print("⚠️  No documents in response")
            return text, []
        
        doc = result['results']['documents'][0]
        entities = doc.get('entities', [])
        
        if not entities:
            if verbose:
                print("✅ No PII detected")
            return text, []
        
        if verbose:
            print(f"🔍 Found {len(entities)} PII entities")
        
        tokenized_text = text
        token_info = []
        
        # Sort entities by offset (reverse) to replace from end to start
        sorted_entities = sorted(entities, key=lambda x: x['offset'], reverse=True)
        
        for entity in sorted_entities:
            original_value = entity['text']
            entity_type = entity['category']
            offset = entity['offset']
            length = entity['length']
            confidence = entity.get('confidenceScore', 0)
            
            # Generate consistent token
            token = self._generate_token(original_value, entity_type)
            
            # Store mapping
            self._store_or_update_token(original_value, token, entity_type, confidence)
            
            # Replace in text
            tokenized_text = (
                tokenized_text[:offset] + 
                token + 
                tokenized_text[offset + length:]
            )
            
            if verbose:
                print(f"  • {entity_type}: '{original_value}' → {token} "
                      f"(confidence: {confidence:.2f})")
            
            token_info.append({
                'original': original_value,
                'token': token,
                'type': entity_type,
                'confidence': confidence,
                'offset': offset
            })
        
        return tokenized_text, token_info
    
    def detokenize(self, tokenized_text: str, verbose: bool = True) -> str:
        """Convert tokens back to original values"""
        if verbose:
            print(f"\n🔓 Detokenizing text...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT token, original_value FROM token_map')
        
        result_text = tokenized_text
        replacements = 0
        
        for token, original in cursor.fetchall():
            if token in result_text:
                result_text = result_text.replace(token, original)
                replacements += 1
                if verbose:
                    print(f"  • {token} → '{original}'")
        
        conn.close()
        
        if verbose:
            print(f"✅ Replaced {replacements} tokens")
        
        return result_text
    
    def get_stats(self) -> Dict:
        """Get tokenization statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total tokens
        cursor.execute('SELECT COUNT(*) FROM token_map')
        total = cursor.fetchone()[0]
        
        # By entity type
        cursor.execute('''
            SELECT entity_type, COUNT(*) 
            FROM token_map 
            GROUP BY entity_type 
            ORDER BY COUNT(*) DESC
        ''')
        by_type = dict(cursor.fetchall())
        
        # Recent tokens
        cursor.execute('''
            SELECT token, entity_type, created_at 
            FROM token_map 
            ORDER BY created_at DESC 
            LIMIT 10
        ''')
        recent = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_tokens': total,
            'by_type': by_type,
            'recent': recent
        }