from datetime import datetime, timedelta
import threading
from collections import deque

class Alert:
    def __init__(self, alert_id, threat_type, severity, source, description):
        self.alert_id = alert_id
        self.threat_type = threat_type
        self.severity = severity
        self.source = source
        self.description = description
        self.timestamp = datetime.now()
        self.acknowledged = False
        self.resolved = False
        self.investigation_stack = []  # Stack for investigation steps
        
    def add_investigation_step(self, step):
        """Add investigation step to the stack"""
        self.investigation_stack.append({
            'step': step,
            'timestamp': datetime.now()
        })
        
    def pop_investigation_step(self):
        """Pop the last investigation step (undo)"""
        if self.investigation_stack:
            return self.investigation_stack.pop()
        return None
        
    def get_investigation_path(self):
        """Get the investigation path as string"""
        return " -> ".join([step['step'] for step in self.investigation_stack])
        
    def __repr__(self):
        return f"ALERT({self.alert_id}, {self.threat_type}, {self.severity})"

class ThreatStackAnalyzer:
    def __init__(self, max_size=1000):
        self.max_size = max_size
        self.alert_stack = []  # Main stack for alerts (LIFO)
        self.acknowledged_stack = []  # Stack for acknowledged alerts
        self.alert_history = deque(maxlen=500)  # Circular buffer for history
        self.alert_counters = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0
        }
        # Re-entrant: methods that hold the lock call other locked methods (find_alert, get_queue_stats...).
        # A plain Lock deadlocks there and froze the GUI's structure view.
        self.lock = threading.RLock()
        
    def push_alert(self, threat_info):
        """Push a new alert onto the stack"""
        with self.lock:
            if len(self.alert_stack) >= self.max_size:
                # Remove oldest alert if stack is full
                removed = self.alert_stack.pop()
                self.alert_history.append(removed)
                
            alert_id = f"ALT_{datetime.now().strftime('%Y%m%d_%H%M%S%f')}"
            alert = Alert(
                alert_id=alert_id,
                threat_type=threat_info['type'],
                severity=threat_info['severity'],
                source=threat_info['source'],
                description=threat_info.get('details', 'NO DETAILS PROVIDED')
            )
            
            self.alert_stack.append(alert)
            self.alert_counters[alert.severity] += 1
            
            return alert_id
            
    def pop_alert(self):
        """Pop the most recent alert from the stack"""
        with self.lock:
            if not self.alert_stack:
                return None
                
            alert = self.alert_stack.pop()
            self.alert_history.append(alert)
            return alert
            
    def peek_alert(self):
        """Peek at the most recent alert without removing it"""
        with self.lock:
            if not self.alert_stack:
                return None
            return self.alert_stack[-1]
            
    def acknowledge_alert(self, alert_id):
        """Acknowledge an alert and move it to acknowledged stack"""
        with self.lock:
            for i, alert in enumerate(self.alert_stack):
                if alert.alert_id == alert_id:
                    alert.acknowledged = True
                    acknowledged_alert = self.alert_stack.pop(i)
                    self.acknowledged_stack.append(acknowledged_alert)
                    return True
            return False
            
    def resolve_alert(self, alert_id):
        """Mark an alert as resolved"""
        with self.lock:
            # Check in alert stack
            for alert in self.alert_stack:
                if alert.alert_id == alert_id:
                    alert.resolved = True
                    return True
                    
            # Check in acknowledged stack
            for alert in self.acknowledged_stack:
                if alert.alert_id == alert_id:
                    alert.resolved = True
                    return True
                    
            return False
            
    def get_alert_stack_size(self):
        """Get current stack size"""
        return len(self.alert_stack)
        
    def get_acknowledged_size(self):
        """Get acknowledged stack size"""
        return len(self.acknowledged_stack)
        
    def get_critical_alerts(self):
        """Get all critical alerts"""
        with self.lock:
            return [alert for alert in self.alert_stack if alert.severity == 'CRITICAL']
            
    def get_recent_alerts(self, count=10):
        """Get most recent alerts"""
        with self.lock:
            return list(self.alert_stack)[-count:]
            
    def add_investigation_step(self, alert_id, step):
        """Add investigation step to an alert"""
        with self.lock:
            alert = self.find_alert(alert_id)
            if alert:
                alert.add_investigation_step(step)
                return True
            return False
            
    def undo_investigation_step(self, alert_id):
        """Undo the last investigation step"""
        with self.lock:
            alert = self.find_alert(alert_id)
            if alert:
                return alert.pop_investigation_step()
            return None
            
    def find_alert(self, alert_id):
        """Find alert by ID across all stacks"""
        with self.lock:
            # Check alert stack
            for alert in self.alert_stack:
                if alert.alert_id == alert_id:
                    return alert
                    
            # Check acknowledged stack
            for alert in self.acknowledged_stack:
                if alert.alert_id == alert_id:
                    return alert
                    
            # Check history
            for alert in self.alert_history:
                if alert.alert_id == alert_id:
                    return alert
                    
            return None
            
    def clear_old_alerts(self, older_than_hours=24):
        """Clear alerts older than specified hours"""
        with self.lock:
            cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
            
            # Clear from alert stack
            self.alert_stack = [
                alert for alert in self.alert_stack 
                if alert.timestamp > cutoff_time
            ]
            
            # Clear from acknowledged stack
            self.acknowledged_stack = [
                alert for alert in self.acknowledged_stack 
                if alert.timestamp > cutoff_time
            ]
            
            return f"CLEARED ALERTS OLDER THAN {older_than_hours} HOURS"
            
    def get_alert_statistics(self):
        """Get comprehensive alert statistics"""
        with self.lock:
            stats = {
                'total_active': len(self.alert_stack),
                'total_acknowledged': len(self.acknowledged_stack),
                'total_history': len(self.alert_history),
                'severity_distribution': self.alert_counters.copy(),
                'oldest_alert': min([alert.timestamp for alert in self.alert_stack]) if self.alert_stack else None,
                'newest_alert': max([alert.timestamp for alert in self.alert_stack]) if self.alert_stack else None
            }
            
            # Calculate resolution statistics
            resolved_count = sum(1 for alert in self.alert_stack if alert.resolved)
            stats['resolution_rate'] = (resolved_count / len(self.alert_stack)) if self.alert_stack else 0
            
            return stats
            
    def display_structure(self):
        """Display stack structure for DSA visualization"""
        with self.lock:
            result = ["=== THREAT ALERT STACK SYSTEM ==="]
            result.append("STACK STRUCTURE (LIFO):")
            result.append(f"  ACTIVE ALERTS STACK: {len(self.alert_stack)} ALERTS")
            result.append(f"  ACKNOWLEDGED STACK: {len(self.acknowledged_stack)} ALERTS")
            result.append(f"  ALERT HISTORY: {len(self.alert_history)} ALERTS")
            
            result.append("\nRECENT ACTIVE ALERTS (TOP OF STACK):")
            for i, alert in enumerate(reversed(self.alert_stack[-5:])):
                result.append(f"  {i+1}. {alert.threat_type} [{alert.severity}] - {alert.timestamp.strftime('%H:%M:%S')}")
                
            result.append("\nALERT STATISTICS:")
            stats = self.get_alert_statistics()
            for key, value in stats.items():
                if key != 'severity_distribution':
                    result.append(f"  {key}: {value}")
                    
            result.append("  SEVERITY DISTRIBUTION:")
            for severity, count in stats['severity_distribution'].items():
                result.append(f"    {severity}: {count}")
                
            # Show stack operations example
            result.append("\nSTACK OPERATIONS:")
            if self.alert_stack:
                top_alert = self.peek_alert()
                result.append(f"  NEXT ALERT TO PROCESS: {top_alert.alert_id}")
                result.append(f"  INVESTIGATION STEPS: {len(top_alert.investigation_stack)}")
                
            return "\n".join(result)
            
    def backtrack_investigation(self, alert_id):
        """Backtrack investigation steps for an alert"""
        with self.lock:
            alert = self.find_alert(alert_id)
            if not alert:
                return "ALERT NOT FOUND"
                
            result = [f"INVESTIGATION BACKTRACKING FOR {alert_id}:"]
            steps = alert.investigation_stack.copy()
            
            while steps:
                step = steps.pop()
                result.append(f"  UNDO: {step['step']} AT {step['timestamp'].strftime('%H:%M:%S')}")
                
            return "\n".join(result)
            
    def correlate_alerts(self, time_window_minutes=30):
        """Correlate alerts within a time window"""
        with self.lock:
            cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
            recent_alerts = [
                alert for alert in self.alert_stack 
                if alert.timestamp > cutoff_time
            ]
            
            # Group by source and type
            correlation_groups = {}
            for alert in recent_alerts:
                key = (alert.source, alert.threat_type)
                if key not in correlation_groups:
                    correlation_groups[key] = []
                correlation_groups[key].append(alert)
                
            # Filter groups with multiple alerts
            correlated = {k: v for k, v in correlation_groups.items() if len(v) > 1}
            
            result = ["=== ALERT CORRELATION ANALYSIS ==="]
            if correlated:
                for (source, threat_type), alerts in correlated.items():
                    result.append(f"\n{threat_type} FROM {source}: {len(alerts)} ALERTS")
                    for alert in alerts[:3]:  # Show first 3
                        result.append(f"  - {alert.timestamp.strftime('%H:%M:%S')}")
            else:
                result.append("NO CORRELATED ALERTS FOUND IN THE SPECIFIED TIME WINDOW.")
                
            return "\n".join(result)
            
    def generate_alert_report(self):
        """Generate comprehensive alert report"""
        stats = self.get_alert_statistics()
        result = ["=== THREAT ALERT REPORT ==="]
        
        result.append(f"TOTAL ACTIVE ALERTS: {stats['total_active']}")
        result.append(f"TOTAL ACKNOWLEDGED: {stats['total_acknowledged']}")
        result.append(f"RESOLUTION RATE: {stats['resolution_rate']:.1%}")
        
        result.append("\nSEVERITY BREAKDOWN:")
        for severity, count in stats['severity_distribution'].items():
            result.append(f"  {severity}: {count}")
            
        # Recent critical alerts
        critical_alerts = self.get_critical_alerts()
        if critical_alerts:
            result.append("\nCRITICAL ALERTS REQUIRING ATTENTION:")
            for alert in critical_alerts[:5]:
                result.append(f"  - {alert.threat_type} FROM {alert.source} AT {alert.timestamp.strftime('%H:%M:%S')}")
                
        return "\n".join(result)
        
    def emergency_clear(self, severity_filter=None):
        """Emergency clear of alerts (for critical situations)"""
        with self.lock:
            if severity_filter:
                cleared = [alert for alert in self.alert_stack if alert.severity in severity_filter]
                self.alert_stack = [alert for alert in self.alert_stack if alert.severity not in severity_filter]
            else:
                cleared = self.alert_stack.copy()
                self.alert_stack.clear()
                
            # Update counters
            for alert in cleared:
                self.alert_counters[alert.severity] -= 1
                
            return f"EMERGENCY CLEAR COMPLETED. {len(cleared)} ALERTS CLEARED."
            
    def get_investigation_timeline(self, alert_id):
        """Get investigation timeline for an alert"""
        alert = self.find_alert(alert_id)
        if not alert:
            return "ALERT NOT FOUND"
            
        result = [f"INVESTIGATION TIMELINE FOR {alert_id}:"]
        result.append(f"THREAT: {alert.threat_type}")
        result.append(f"SEVERITY: {alert.severity}")
        result.append(f"SOURCE: {alert.source}")
        result.append(f"FIRST DETECTED: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if alert.investigation_stack:
            result.append("\nINVESTIGATION STEPS:")
            for i, step in enumerate(alert.investigation_stack, 1):
                result.append(f"  {i}. {step['timestamp'].strftime('%H:%M:%S')} - {step['step']}")
        else:
            result.append("\nNO INVESTIGATION STEPS RECORDED.")
            
        return "\n".join(result)