import hashlib
import hmac
import secrets
import json
from datetime import datetime
from collections import defaultdict

class QuantumHashManager:
    def __init__(self, size=1000):
        self.size = size
        self.hash_table = [None] * size
        self.threat_patterns = {}
        self.quantum_keys = {}
        self.encryption_logs = []
        self.integrity_checks = []
        
    def _hash_function(self, key):
        """Quantum-resistant hash function using multiple algorithms"""
        if isinstance(key, dict):
            key = json.dumps(key, sort_keys=True)
        key_str = str(key)
        
        # Combine multiple hash functions for quantum resistance
        sha256 = hashlib.sha256(key_str.encode()).hexdigest()
        sha3_256 = hashlib.sha3_256(key_str.encode()).hexdigest()
        blake2b = hashlib.blake2b(key_str.encode()).hexdigest()
        
        # Combine hashes
        combined = sha256 + sha3_256 + blake2b
        final_hash = hashlib.sha3_512(combined.encode()).hexdigest()
        
        # Convert to index
        hash_int = int(final_hash, 16) % self.size
        return hash_int, final_hash
        
    def store_threat_pattern(self, threat_info):
        """Store threat pattern in hash table"""
        key = threat_info['type'] + threat_info['source']
        index, hash_value = self._hash_function(key)
        
        # Handle collisions with separate chaining
        if self.hash_table[index] is None:
            self.hash_table[index] = []
            
        # Add threat with timestamp and hash
        threat_entry = {
            'threat_info': threat_info,
            'hash': hash_value,
            'timestamp': datetime.now(),
            'index': index
        }
        
        self.hash_table[index].append(threat_entry)
        self.threat_patterns[hash_value] = threat_entry
        
        return hash_value
        
    def search_threat(self, key):
        """Search for threat pattern in hash table"""
        index, _ = self._hash_function(key)
        
        if self.hash_table[index] is None:
            return None
            
        for entry in self.hash_table[index]:
            if (entry['threat_info']['type'] + entry['threat_info']['source']) == key:
                return entry
                
        return None
        
    def generate_quantum_keys(self, count=5):
        """Generate quantum-resistant encryption keys"""
        result = ["=== QUANTUM-RESISTANT ENCRYPTION KEYS ==="]
        
        for i in range(count):
            # Generate random keys with high entropy
            symmetric_key = secrets.token_bytes(32)
            public_key = secrets.token_bytes(64)
            private_key = secrets.token_bytes(64)
            
            key_id = f"QKEY_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
            
            self.quantum_keys[key_id] = {
                'symmetric_key': symmetric_key.hex(),
                'public_key': public_key.hex(),
                'private_key': private_key.hex(),
                'generated': datetime.now(),
                'algorithm': 'POST-QUANTUM CRYPTOGRAPHY'
            }
            
            result.append(f"\nKEY {key_id}:")
            result.append(f"  SYMMETRIC: {symmetric_key.hex()[:32]}...")
            result.append(f"  PUBLIC: {public_key.hex()[:32]}...")
            result.append(f"  PRIVATE: {private_key.hex()[:32]}...")
            
        return "\n".join(result)
        
    def encrypt_communications(self):
        """Simulate quantum-resistant encryption"""
        result = ["=== QUANTUM ENCRYPTION STATUS ==="]
        
        encryption_methods = [
            "LATTICE-BASED CRYPTOGRAPHY",
            "MULTIVARIATE CRYPTOGRAPHY", 
            "HASH-BASED SIGNATURES",
            "CODE-BASED CRYPTOGRAPHY",
            "SUPERSINGULAR ELLIPTIC CURVE ISOGENY"
        ]
        
        for method in encryption_methods:
            status = "ACTIVE" if secrets.randbelow(2) else "STANDBY"
            strength = secrets.randbelow(100) + 50  # 50-150 bits security
            
            log_entry = {
                'method': method,
                'status': status,
                'security_strength': strength,
                'timestamp': datetime.now()
            }
            
            self.encryption_logs.append(log_entry)
            
            result.append(f"\n{method}:")
            result.append(f"  STATUS: {status}")
            result.append(f"  SECURITY STRENGTH: {strength} BITS")
            
        return "\n".join(result)
        
    def verify_integrity(self):
        """Verify cryptographic integrity"""
        result = ["=== CRYPTOGRAPHIC INTEGRITY VERIFICATION ==="]
        
        # Verify hash table integrity
        corrupt_entries = 0
        total_entries = 0
        
        for i, bucket in enumerate(self.hash_table):
            if bucket is not None:
                for entry in bucket:
                    total_entries += 1
                    # Recompute hash and verify
                    key = entry['threat_info']['type'] + entry['threat_info']['source']
                    _, computed_hash = self._hash_function(key)
                    
                    if computed_hash != entry['hash']:
                        corrupt_entries += 1
                        result.append(f"WARNING: HASH MISMATCH AT INDEX {i}")
                        
        # Verify quantum keys
        for key_id, key_data in self.quantum_keys.items():
            if len(key_data['symmetric_key']) != 64:
                result.append(f"WARNING: INVALID SYMMETRIC KEY FORMAT FOR {key_id}")
                
        integrity_score = ((total_entries - corrupt_entries) / total_entries * 100) if total_entries > 0 else 100
        
        result.append(f"\nINTEGRITY SUMMARY:")
        result.append(f"  TOTAL ENTRIES: {total_entries}")
        result.append(f"  CORRUPT ENTRIES: {corrupt_entries}")
        result.append(f"  INTEGRITY SCORE: {integrity_score:.1f}%")
        
        self.integrity_checks.append({
            'timestamp': datetime.now(),
            'score': integrity_score,
            'total_entries': total_entries,
            'corrupt_entries': corrupt_entries
        })
        
        return "\n".join(result)
        
    def analyze_patterns(self):
        """Analyze threat patterns using hash table"""
        result = ["=== THREAT PATTERN ANALYSIS ==="]
        
        pattern_count = defaultdict(int)
        source_count = defaultdict(int)
        severity_count = defaultdict(int)
        
        for bucket in self.hash_table:
            if bucket is not None:
                for entry in bucket:
                    threat = entry['threat_info']
                    pattern_count[threat['type']] += 1
                    source_count[threat['source']] += 1
                    severity_count[threat['severity']] += 1
                    
        result.append("\nTHREAT TYPES DISTRIBUTION:")
        for threat_type, count in sorted(pattern_count.items(), key=lambda x: x[1], reverse=True):
            result.append(f"  {threat_type}: {count} OCCURRENCES")
            
        result.append("\nTOP THREAT SOURCES:")
        for source, count in sorted(source_count.items(), key=lambda x: x[1], reverse=True)[:5]:
            result.append(f"  {source}: {count} THREATS")
            
        result.append("\nSEVERITY ANALYSIS:")
        for severity, count in severity_count.items():
            result.append(f"  {severity}: {count} THREATS")
            
        return "\n".join(result)
        
    def compute_hmac(self, data, key):
        """Compute HMAC for data integrity"""
        if isinstance(data, dict):
            data = json.dumps(data, sort_keys=True)
        data_bytes = str(data).encode()
        key_bytes = key.encode() if isinstance(key, str) else key
        
        hmac_obj = hmac.new(key_bytes, data_bytes, hashlib.sha3_256)
        return hmac_obj.hexdigest()
        
    def verify_hmac(self, data, key, received_hmac):
        """Verify HMAC for data integrity"""
        computed_hmac = self.compute_hmac(data, key)
        return hmac.compare_digest(computed_hmac, received_hmac)
        
    def display_structure(self):
        """Display hash table structure for DSA visualization"""
        result = ["=== HASH TABLE DATA STRUCTURE ==="]
        result.append(f"TABLE SIZE: {self.size}")
        result.append(f"LOAD FACTOR: {self.calculate_load_factor():.3f}")
        result.append(f"COLLISION RATE: {self.calculate_collision_rate():.2f}%")
        
        result.append("\nHASH TABLE CONTENTS:")
        empty_slots = 0
        collisions = 0
        
        for i, bucket in enumerate(self.hash_table):
            if bucket is None:
                empty_slots += 1
                result.append(f"  INDEX {i}: EMPTY")
            else:
                bucket_size = len(bucket)
                if bucket_size > 1:
                    collisions += bucket_size - 1
                result.append(f"  INDEX {i}: {bucket_size} ENTRIES")
                for j, entry in enumerate(bucket):
                    threat = entry['threat_info']
                    result.append(f"    -> {threat['type']} FROM {threat['source']}")
                    
        result.append(f"\nSTATISTICS:")
        result.append(f"  - EMPTY SLOTS: {empty_slots}")
        result.append(f"  - USED SLOTS: {self.size - empty_slots}")
        result.append(f"  - TOTAL COLLISIONS: {collisions}")
        result.append(f"  - LONGEST CHAIN: {self.find_longest_chain()}")
        
        return "\n".join(result)
        
    def calculate_load_factor(self):
        """Calculate hash table load factor"""
        used_slots = sum(1 for bucket in self.hash_table if bucket is not None)
        return used_slots / self.size
        
    def calculate_collision_rate(self):
        """Calculate collision rate"""
        total_entries = 0
        collisions = 0
        
        for bucket in self.hash_table:
            if bucket is not None:
                bucket_size = len(bucket)
                total_entries += bucket_size
                if bucket_size > 1:
                    collisions += bucket_size - 1
                    
        return (collisions / total_entries * 100) if total_entries > 0 else 0
        
    def find_longest_chain(self):
        """Find the longest collision chain"""
        max_chain = 0
        for bucket in self.hash_table:
            if bucket is not None:
                max_chain = max(max_chain, len(bucket))
        return max_chain
        
    def comprehensive_scan(self):
        """Perform comprehensive hash table analysis"""
        result = ["=== COMPREHENSIVE HASH ANALYSIS ==="]
        
        # Hash table health
        result.append(f"HASH TABLE HEALTH: {self.calculate_health_score():.1f}%")
        result.append(f"LOAD FACTOR: {self.calculate_load_factor():.3f}")
        result.append(f"COLLISION RATE: {self.calculate_collision_rate():.2f}%")
        
        # Threat statistics
        total_threats = sum(len(bucket) for bucket in self.hash_table if bucket is not None)
        result.append(f"TOTAL THREATS STORED: {total_threats}")
        
        # Key distribution analysis
        distribution = self.analyze_key_distribution()
        result.append(f"KEY DISTRIBUTION EFFICIENCY: {distribution:.2f}%")
        
        return "\n".join(result)
        
    def calculate_health_score(self):
        """Calculate overall hash table health score"""
        load_factor = self.calculate_load_factor()
        collision_rate = self.calculate_collision_rate()
        
        # Ideal load factor is 0.7, ideal collision rate is low
        load_score = max(0, 100 - abs(load_factor - 0.7) * 200)
        collision_score = max(0, 100 - collision_rate)
        
        return (load_score + collision_score) / 2
        
    def analyze_key_distribution(self):
        """Analyze how well keys are distributed"""
        distribution = []
        for i in range(10):  # Check 10 segments
            segment_start = i * (self.size // 10)
            segment_end = (i + 1) * (self.size // 10)
            segment_count = sum(len(bucket) for bucket in self.hash_table[segment_start:segment_end] 
                              if bucket is not None)
            distribution.append(segment_count)
            
        avg = sum(distribution) / len(distribution)
        variance = sum((x - avg) ** 2 for x in distribution) / len(distribution)
        
        # Lower variance is better (more uniform distribution)
        max_variance = avg * 2  # Arbitrary threshold
        return max(0, 100 - (variance / max_variance * 100)) if max_variance > 0 else 100
        
    def generate_report(self):
        """Generate hash manager report"""
        result = ["HASH MANAGER REPORT:"]
        result.append(f"- TOTAL THREATS: {sum(len(bucket) for bucket in self.hash_table if bucket is not None)}")
        result.append(f"- QUANTUM KEYS: {len(self.quantum_keys)}")
        result.append(f"- ENCRYPTION METHODS: {len(self.encryption_logs)}")
        result.append(f"- INTEGRITY SCORE: {self.integrity_checks[-1]['score'] if self.integrity_checks else 'N/A'}%")
        
        return "\n".join(result)