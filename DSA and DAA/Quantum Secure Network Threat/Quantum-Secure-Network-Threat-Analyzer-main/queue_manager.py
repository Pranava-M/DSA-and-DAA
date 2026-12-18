from collections import deque, defaultdict
import heapq
from datetime import datetime, timedelta
import threading
import time
import random

class Packet:
    def __init__(self, packet_id, src_ip, dst_ip, protocol, size, timestamp, priority=0):
        self.packet_id = packet_id
        self.src_ip = src_ip
        self.dst_ip = dst_ip
        self.protocol = protocol
        self.size = size
        self.timestamp = timestamp
        self.priority = priority  # Higher number = higher priority
        self.processed = False
        self.threat_level = "LOW"
        
    def __lt__(self, other):
        # For priority queue: higher priority packets come first
        return self.priority > other.priority
        
    def __repr__(self):
        return f"PACKET({self.packet_id}, {self.src_ip}->{self.dst_ip}, {self.protocol})"

class PacketQueueManager:
    def __init__(self, max_size=10000):
        self.max_size = max_size
        self.standard_queue = deque()
        self.priority_queue = []
        self.processing_queue = deque()
        self.processed_packets = []
        self.packet_stats = defaultdict(int)
        self.threat_packets = []
        # Re-entrant: methods that hold the lock call other locked methods (find_alert, get_queue_stats...).
        # A plain Lock deadlocks there and froze the GUI's structure view.
        self.lock = threading.RLock()
        self.processing = False
        
        # Statistics
        self.total_processed = 0
        self.total_dropped = 0
        self.avg_processing_time = 0
        
    def enqueue_packet(self, packet_data):
        """Add packet to appropriate queue"""
        with self.lock:
            if len(self.standard_queue) + len(self.priority_queue) >= self.max_size:
                self.total_dropped += 1
                return False
                
            packet = self._create_packet_from_data(packet_data)
            
            # Determine queue based on priority and content
            if self._is_high_priority(packet):
                heapq.heappush(self.priority_queue, packet)
                self.packet_stats['priority_enqueued'] += 1
            else:
                self.standard_queue.append(packet)
                self.packet_stats['standard_enqueued'] += 1
                
            return True
            
    def _create_packet_from_data(self, packet_data):
        """Create Packet object from raw data"""
        packet_id = f"PKT_{datetime.now().strftime('%Y%m%d_%H%M%S%f')}"
        priority = self._calculate_priority(packet_data)
        
        return Packet(
            packet_id=packet_id,
            src_ip=packet_data.get('src_ip', '0.0.0.0'),
            dst_ip=packet_data.get('dst_ip', '0.0.0.0'),
            protocol=packet_data.get('protocol', 'UNKNOWN'),
            size=packet_data.get('size', random.randint(40, 1500)),
            timestamp=packet_data.get('timestamp', datetime.now()),
            priority=priority
        )
        
    def _calculate_priority(self, packet_data):
        """Calculate packet priority based on various factors"""
        priority = 0
        
        # Source-based priority
        src_ip = packet_data.get('src_ip', '')
        if src_ip.startswith('192.168.') or src_ip.startswith('10.'):
            priority += 1  # Internal traffic
        elif src_ip in ['external.com', 'suspicious.domain']:
            priority += 3  # External/unknown sources
            
        # Protocol-based priority
        protocol = packet_data.get('protocol', '').upper()
        if protocol in ['HTTP', 'HTTPS', 'DNS']:
            priority += 1
        elif protocol in ['SSH', 'RDP', 'FTP']:
            priority += 2
            
        # Threat-based priority
        if packet_data.get('threat'):
            priority += 5
            
        return priority
        
    def _is_high_priority(self, packet):
        """Determine if packet should go to priority queue"""
        return (packet.priority >= 3 or 
                packet.protocol in ['SSH', 'RDP'] or
                'suspicious' in packet.src_ip.lower())
                
    def dequeue_packet(self):
        """Get next packet for processing (priority first)"""
        with self.lock:
            if self.priority_queue:
                packet = heapq.heappop(self.priority_queue)
                self.packet_stats['priority_dequeued'] += 1
            elif self.standard_queue:
                packet = self.standard_queue.popleft()
                self.packet_stats['standard_dequeued'] += 1
            else:
                return None
                
            packet.processing_start = datetime.now()
            self.processing_queue.append(packet)
            return packet
            
    def process_batch(self, batch_size=10):
        """Process a batch of packets"""
        processed = []
        start_time = datetime.now()
        
        for _ in range(min(batch_size, self.get_total_queued())):
            packet = self.dequeue_packet()
            if packet:
                self._process_single_packet(packet)
                processed.append(packet)
                self.total_processed += 1
                
        # Update average processing time
        if processed:
            processing_time = (datetime.now() - start_time).total_seconds()
            batch_avg = processing_time / len(processed)
            self.avg_processing_time = (self.avg_processing_time * 0.9 + batch_avg * 0.1)
            
        return processed
        
    def _process_single_packet(self, packet):
        """Process a single packet"""
        # Simulate packet processing and threat analysis
        packet.threat_level = self._analyze_packet_threat(packet)
        packet.processed = True
        packet.processing_end = datetime.now()
        
        # Move to processed queue
        self.processing_queue.remove(packet)
        self.processed_packets.append(packet)
        
        if packet.threat_level != "LOW":
            self.threat_packets.append(packet)
            self.packet_stats['threats_detected'] += 1
            
    def _analyze_packet_threat(self, packet):
        """Analyze packet for potential threats"""
        threat_indicators = [
            (packet.src_ip in ['malicious.com', 'attacker.net'], "CRITICAL"),
            (packet.size > 1400 and packet.protocol == 'TCP', "MEDIUM"),
            (packet.dst_ip.startswith('192.168.1.1'), "HIGH"),  # Gateway
            (packet.protocol == 'ICMP' and packet.size > 100, "LOW")
        ]
        
        for condition, level in threat_indicators:
            if condition:
                return level
                
        return "LOW"
        
    def get_queue_stats(self):
        """Get comprehensive queue statistics"""
        with self.lock:
            stats = {
                'standard_queue_size': len(self.standard_queue),
                'priority_queue_size': len(self.priority_queue),
                'processing_queue_size': len(self.processing_queue),
                'processed_count': len(self.processed_packets),
                'threat_packets': len(self.threat_packets),
                'total_processed': self.total_processed,
                'total_dropped': self.total_dropped,
                'avg_processing_time': self.avg_processing_time,
                'queue_utilization': (len(self.standard_queue) + len(self.priority_queue)) / self.max_size
            }
            stats.update(self.packet_stats)
            stats.setdefault('threats_detected', 0)
            return stats
            
    def clear_processed(self, older_than=3600):
        """Clear processed packets older than specified seconds"""
        with self.lock:
            cutoff_time = datetime.now() - timedelta(seconds=older_than)
            self.processed_packets = [
                p for p in self.processed_packets 
                if p.processing_end and p.processing_end > cutoff_time
            ]
            
    def find_packet_by_id(self, packet_id):
        """Find packet by ID across all queues"""
        with self.lock:
            # Check processing queue
            for packet in self.processing_queue:
                if packet.packet_id == packet_id:
                    return packet
                    
            # Check priority queue (inefficient but simple)
            for packet in self.priority_queue:
                if packet.packet_id == packet_id:
                    return packet
                    
            # Check standard queue
            for packet in self.standard_queue:
                if packet.packet_id == packet_id:
                    return packet
                    
            # Check processed packets
            for packet in self.processed_packets:
                if packet.packet_id == packet_id:
                    return packet
                    
            return None
            
    def get_recent_threats(self, count=10):
        """Get most recent threat packets"""
        with self.lock:
            recent_threats = sorted(
                self.threat_packets, 
                key=lambda x: x.timestamp, 
                reverse=True
            )[:count]
            return recent_threats
            
    def display_structure(self):
        """Display queue structure for DSA visualization"""
        with self.lock:
            result = ["=== PACKET QUEUE MANAGEMENT SYSTEM ==="]
            result.append("QUEUE STRUCTURE:")
            result.append(f"  STANDARD QUEUE (FIFO): {len(self.standard_queue)} PACKETS")
            result.append(f"  PRIORITY QUEUE (HEAP): {len(self.priority_queue)} PACKETS")
            result.append(f"  PROCESSING QUEUE: {len(self.processing_queue)} PACKETS")
            result.append(f"  PROCESSED PACKETS: {len(self.processed_packets)} PACKETS")
            
            result.append("\nQUEUE CONTENTS:")
            
            # Show next few packets in each queue
            result.append("\nNEXT IN STANDARD QUEUE:")
            for i, packet in enumerate(list(self.standard_queue)[:5]):
                result.append(f"  {i+1}. {packet}")
                
            result.append("\nNEXT IN PRIORITY QUEUE:")
            for i, packet in enumerate(heapq.nsmallest(5, self.priority_queue)):
                result.append(f"  {i+1}. {packet} [PRIORITY: {packet.priority}]")
                
            result.append("\nRECENT THREATS:")
            for i, packet in enumerate(self.get_recent_threats(3)):
                result.append(f"  {i+1}. {packet} [THREAT: {packet.threat_level}]")
                
            result.append(f"\nPERFORMANCE STATISTICS:")
            stats = self.get_queue_stats()
            for key, value in stats.items():
                result.append(f"  {key}: {value}")
                
            return "\n".join(result)
            
    def optimize_queues(self):
        """Optimize queue performance"""
        with self.lock:
            # Re-prioritize based on current conditions
            temp_priority = []
            temp_standard = []
            
            # Process standard queue to find high priority packets
            while self.standard_queue:
                packet = self.standard_queue.popleft()
                if self._is_high_priority(packet):
                    heapq.heappush(temp_priority, packet)
                else:
                    temp_standard.append(packet)
                    
            # Merge with existing priority queue
            while self.priority_queue:
                packet = heapq.heappop(self.priority_queue)
                heapq.heappush(temp_priority, packet)
                
            self.priority_queue = temp_priority
            self.standard_queue = deque(temp_standard)
            
            return f"OPTIMIZATION COMPLETE. PRIORITY: {len(self.priority_queue)}, STANDARD: {len(self.standard_queue)}"
            
    def get_total_queued(self):
        """Get total packets in all queues"""
        return len(self.standard_queue) + len(self.priority_queue) + len(self.processing_queue)
        
    def generate_traffic_report(self):
        """Generate traffic analysis report"""
        stats = self.get_queue_stats()
        result = ["=== NETWORK TRAFFIC ANALYSIS ==="]
        
        result.append(f"TOTAL PACKETS PROCESSED: {stats['total_processed']}")
        result.append(f"CURRENT QUEUE LOAD: {stats['queue_utilization']:.1%}")
        result.append(f"AVERAGE PROCESSING TIME: {stats['avg_processing_time']:.3f}S")
        result.append(f"THREAT DETECTION RATE: {stats['threats_detected'] / max(1, stats['total_processed']):.2%}")
        
        # Protocol distribution
        protocol_count = defaultdict(int)
        for packet in self.processed_packets[-1000:]:  # Last 1000 packets
            protocol_count[packet.protocol] += 1
            
        result.append("\nPROTOCOL DISTRIBUTION:")
        for protocol, count in sorted(protocol_count.items(), key=lambda x: x[1], reverse=True)[:5]:
            result.append(f"  {protocol}: {count}")
            
        return "\n".join(result)
        
    def emergency_flush(self):
        """Emergency flush of queues (for critical situations)"""
        with self.lock:
            flushed_count = len(self.standard_queue) + len(self.priority_queue)
            self.standard_queue.clear()
            self.priority_queue.clear()
            self.packet_stats['emergency_flush'] = flushed_count
            
            return f"EMERGENCY FLUSH COMPLETED. {flushed_count} PACKETS FLUSHED."
            
    def get_performance_metrics(self):
        """Get comprehensive performance metrics"""
        stats = self.get_queue_stats()
        
        metrics = {
            'efficiency': min(100, (stats['total_processed'] / max(1, stats['total_processed'] + stats['total_dropped'])) * 100),
            'throughput': stats['total_processed'] / max(1, self.avg_processing_time) if self.avg_processing_time > 0 else 0,
            'threat_detection_rate': (stats['threats_detected'] / max(1, stats['total_processed'])) * 100,
            'queue_health': (1 - stats['queue_utilization']) * 100
        }
        
        return metrics