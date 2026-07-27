class TreeNode:
    def __init__(self, threat_type, severity, count=0):
        self.threat_type = threat_type
        self.severity = severity
        self.count = count
        self.children = []
        self.parent = None
        
    def add_child(self, child_node):
        child_node.parent = self
        self.children.append(child_node)
        
    def get_level(self):
        level = 0
        p = self.parent
        while p:
            level += 1
            p = p.parent
        return level

class ThreatClassificationTree:
    def __init__(self):
        self.root = TreeNode("CYBERSECURITY THREATS", "ROOT")
        self.build_threat_tree()
        self.threat_log = []
        
    def build_threat_tree(self):
        """Build comprehensive threat classification tree"""
        # Level 1: Major threat categories
        malware = TreeNode("MALWARE", "HIGH", 0)
        network_attacks = TreeNode("NETWORK ATTACKS", "HIGH", 0)
        web_attacks = TreeNode("WEB ATTACKS", "MEDIUM", 0)
        social_engineering = TreeNode("SOCIAL ENGINEERING", "MEDIUM", 0)
        insider_threats = TreeNode("INSIDER THREATS", "HIGH", 0)
        
        self.root.add_child(malware)
        self.root.add_child(network_attacks)
        self.root.add_child(web_attacks)
        self.root.add_child(social_engineering)
        self.root.add_child(insider_threats)
        
        # Level 2: Malware subtypes
        viruses = TreeNode("VIRUSES", "HIGH", 0)
        trojans = TreeNode("TROJANS", "HIGH", 0)
        ransomware = TreeNode("RANSOMWARE", "CRITICAL", 0)
        spyware = TreeNode("SPYWARE", "MEDIUM", 0)
        
        malware.add_child(viruses)
        malware.add_child(trojans)
        malware.add_child(ransomware)
        malware.add_child(spyware)
        
        # Level 2: Network attacks
        ddos = TreeNode("DDOS", "HIGH", 0)
        mitm = TreeNode("MAN-IN-THE-MIDDLE", "HIGH", 0)
        port_scanning = TreeNode("PORT SCANNING", "LOW", 0)
        sniffing = TreeNode("PACKET SNIFFING", "MEDIUM", 0)
        
        network_attacks.add_child(ddos)
        network_attacks.add_child(mitm)
        network_attacks.add_child(port_scanning)
        network_attacks.add_child(sniffing)
        
        # Level 2: Web attacks
        sql_injection = TreeNode("SQL INJECTION", "HIGH", 0)
        xss = TreeNode("XSS", "MEDIUM", 0)
        csrf = TreeNode("CSRF", "MEDIUM", 0)
        brute_force = TreeNode("BRUTE FORCE", "MEDIUM", 0)
        
        web_attacks.add_child(sql_injection)
        web_attacks.add_child(xss)
        web_attacks.add_child(csrf)
        web_attacks.add_child(brute_force)
        
        # Level 3: Add more specific subtypes
        zero_day = TreeNode("ZERO-DAY EXPLOITS", "CRITICAL", 0)
        viruses.add_child(zero_day)
        
        phishing = TreeNode("PHISHING", "MEDIUM", 0)
        social_engineering.add_child(phishing)
        
    def add_threat(self, threat_info):
        """Add a detected threat to the tree"""
        threat_type = threat_info['type']
        severity = threat_info['severity']
        
        # Find the node and increment count
        node = self.find_node(self.root, threat_type)
        if node:
            node.count += 1
        else:
            # If not found, add to appropriate parent
            self.add_new_threat_type(threat_type, severity)
            
        # Log the threat
        self.threat_log.append({
            'threat': threat_info,
            'timestamp': threat_info['time'],
            'tree_path': self.get_threat_path(threat_type)
        })
        
    def find_node(self, node, threat_type):
        """Find node by threat type using DFS"""
        if node.threat_type == threat_type:
            return node
            
        for child in node.children:
            found = self.find_node(child, threat_type)
            if found:
                return found
                
        return None
        
    def add_new_threat_type(self, threat_type, severity):
        """Add a new threat type to the tree"""
        # For simplicity, add to the root
        new_node = TreeNode(threat_type, severity, 1)
        self.root.add_child(new_node)
        
    def get_threat_path(self, threat_type):
        """Get the classification path for a threat"""
        node = self.find_node(self.root, threat_type)
        if not node:
            return "UNCLASSIFIED"
            
        path = []
        while node:
            path.append(node.threat_type)
            node = node.parent
            
        return " -> ".join(reversed(path))
        
    def correlate_threats(self):
        """Correlate threats and find patterns"""
        result = ["=== THREAT INTELLIGENCE CORRELATION ==="]
        
        # Count threats by category
        category_counts = self.count_by_category()
        result.append("\nTHREATS BY CATEGORY:")
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            result.append(f"  {category}: {count} THREATS")
            
        # Find emerging threats
        emerging = self.find_emerging_threats()
        result.append("\nEMERGING THREATS (RECENT ACTIVITY):")
        for threat in emerging[:5]:
            result.append(f"  {threat['type']} - {threat['count']} OCCURRENCES")
            
        # Severity analysis
        severity_analysis = self.analyze_by_severity()
        result.append("\nTHREAT SEVERITY DISTRIBUTION:")
        for severity, count in severity_analysis.items():
            result.append(f"  {severity}: {count} THREATS")
            
        return "\n".join(result)
        
    def count_by_category(self):
        """Count threats by major categories"""
        counts = {}
        
        def count_nodes(node):
            if node.get_level() == 1:  # Major categories
                total = self.sum_subtree(node)
                counts[node.threat_type] = total
            for child in node.children:
                count_nodes(child)
                
        count_nodes(self.root)
        return counts
        
    def sum_subtree(self, node):
        """Sum all threat counts in subtree"""
        total = node.count
        for child in node.children:
            total += self.sum_subtree(child)
        return total
        
    def find_emerging_threats(self, time_window=3600):
        """Find threats with recent activity"""
        from datetime import datetime, timedelta
        
        recent_threshold = datetime.now() - timedelta(seconds=time_window)
        recent_threats = {}
        
        for log_entry in self.threat_log:
            if log_entry['timestamp'] > recent_threshold:
                threat_type = log_entry['threat']['type']
                recent_threats[threat_type] = recent_threats.get(threat_type, 0) + 1
                
        # Convert to list of dicts
        emerging = [{'type': k, 'count': v} for k, v in recent_threats.items()]
        return sorted(emerging, key=lambda x: x['count'], reverse=True)
        
    def analyze_by_severity(self):
        """Analyze threat distribution by severity"""
        severity_counts = {}
        
        def analyze_node(node):
            if node.count > 0:
                severity_counts[node.severity] = severity_counts.get(node.severity, 0) + node.count
            for child in node.children:
                analyze_node(child)
                
        analyze_node(self.root)
        return severity_counts
        
    def display_structure(self):
        """Display tree structure for DSA visualization"""
        result = ["=== THREAT CLASSIFICATION TREE ==="]
        result.append("TREE STRUCTURE (PRE-ORDER TRAVERSAL):")
        
        def build_display(node, level=0):
            indent = "  " * level
            node_info = f"{indent}|-- {node.threat_type}"
            if node.count > 0:
                node_info += f" [COUNT: {node.count}]"
            if node.severity != "ROOT":
                node_info += f" ({node.severity})"
            result.append(node_info)
            
            for child in node.children:
                build_display(child, level + 1)
                
        build_display(self.root)
        
        result.append(f"\nTREE STATISTICS:")
        result.append(f"  - TOTAL NODES: {self.count_nodes()}")
        result.append(f"  - TREE HEIGHT: {self.get_height()}")
        result.append(f"  - LEAF NODES: {self.count_leaves()}")
        result.append(f"  - MAXIMUM DEPTH: {self.get_max_depth()}")
        
        return "\n".join(result)
        
    def count_nodes(self):
        """Count total nodes in tree"""
        def count_recursive(node):
            total = 1
            for child in node.children:
                total += count_recursive(child)
            return total
            
        return count_recursive(self.root)
        
    def get_height(self):
        """Get height of the tree"""
        def height_recursive(node):
            if not node.children:
                return 0
            return 1 + max(height_recursive(child) for child in node.children)
            
        return height_recursive(self.root)
        
    def count_leaves(self):
        """Count leaf nodes"""
        def leaves_recursive(node):
            if not node.children:
                return 1
            return sum(leaves_recursive(child) for child in node.children)
            
        return leaves_recursive(self.root)
        
    def get_max_depth(self):
        """Get maximum depth of any node"""
        def depth_recursive(node, current_depth):
            max_depth = current_depth
            for child in node.children:
                max_depth = max(max_depth, depth_recursive(child, current_depth + 1))
            return max_depth
            
        return depth_recursive(self.root, 0)
        
    def find_common_patterns(self):
        """Find common threat patterns using tree traversal"""
        patterns = {}
        
        def traverse_patterns(node, path=[]):
            if node.count > 0:
                pattern_key = " -> ".join(path + [node.threat_type])
                patterns[pattern_key] = node.count
                
            for child in node.children:
                traverse_patterns(child, path + [node.threat_type])
                
        traverse_patterns(self.root)
        return dict(sorted(patterns.items(), key=lambda x: x[1], reverse=True)[:10])
        
    def deep_analysis(self):
        """Perform deep tree analysis"""
        result = ["=== DEEP TREE ANALYSIS ==="]
        
        result.append(f"TREE BALANCE SCORE: {self.calculate_balance_score():.2f}%")
        result.append(f"THREAT DIVERSITY: {self.calculate_diversity():.2f}%")
        
        # Common patterns
        patterns = self.find_common_patterns()
        result.append("\nMOST COMMON THREAT PATTERNS:")
        for pattern, count in list(patterns.items())[:5]:
            result.append(f"  {pattern}: {count}")
            
        # Hot spots
        hot_spots = self.find_hot_spots()
        result.append("\nTHREAT HOT SPOTS:")
        for spot in hot_spots[:3]:
            result.append(f"  {spot['path']}: {spot['count']} THREATS")
            
        return "\n".join(result)
        
    def calculate_balance_score(self):
        """Calculate how balanced the tree is"""
        depths = []
        
        def get_depths(node, depth=0):
            if not node.children:
                depths.append(depth)
            for child in node.children:
                get_depths(child, depth + 1)
                
        get_depths(self.root)
        
        if not depths:
            return 100
            
        avg_depth = sum(depths) / len(depths)
        variance = sum((d - avg_depth) ** 2 for d in depths) / len(depths)
        
        # Lower variance is better (more balanced)
        max_variance = avg_depth  # Arbitrary threshold
        return max(0, 100 - (variance / max_variance * 100)) if max_variance > 0 else 100
        
    def calculate_diversity(self):
        """Calculate threat type diversity"""
        total_threats = self.sum_subtree(self.root)
        if total_threats == 0:
            return 0
            
        unique_types = set()
        
        def collect_types(node):
            if node.count > 0:
                unique_types.add(node.threat_type)
            for child in node.children:
                collect_types(child)
                
        collect_types(self.root)
        
        # Diversity score based on unique types per total threats
        return (len(unique_types) / total_threats * 100) if total_threats > 0 else 0
        
    def find_hot_spots(self):
        """Find nodes with high threat concentration"""
        hot_spots = []
        
        def find_hot_nodes(node, path=[]):
            if node.count > 10:  # Threshold for hot spot
                hot_spots.append({
                    'path': " -> ".join(path + [node.threat_type]),
                    'count': node.count,
                    'severity': node.severity
                })
                
            for child in node.children:
                find_hot_nodes(child, path + [node.threat_type])
                
        find_hot_nodes(self.root)
        return sorted(hot_spots, key=lambda x: x['count'], reverse=True)
        
    def generate_report(self):
        """Generate tree analysis report"""
        result = ["THREAT TREE ANALYSIS REPORT:"]
        result.append(f"- TOTAL THREAT CATEGORIES: {self.count_nodes()}")
        result.append(f"- TOTAL THREATS LOGGED: {self.sum_subtree(self.root)}")
        result.append(f"- THREAT DIVERSITY: {self.calculate_diversity():.1f}%")
        result.append(f"- TREE BALANCE: {self.calculate_balance_score():.1f}%")
        
        return "\n".join(result)