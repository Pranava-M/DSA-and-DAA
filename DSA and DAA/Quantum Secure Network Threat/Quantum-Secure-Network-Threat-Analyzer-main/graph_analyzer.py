import networkx as nx
import random
from collections import defaultdict, deque
import heapq
from datetime import datetime

class NetworkGraphAnalyzer:
    def __init__(self):
        self.graph = nx.Graph()
        self.node_threats = defaultdict(list)
        self.communities = []
        self.anomalies = []
        self.initialize_sample_network()
        
    def initialize_sample_network(self):
        # Create a sample network topology
        nodes = [
            'FIREWALL', 'ROUTER_MAIN', 'SWITCH_CORE', 'SERVER_WEB', 'SERVER_DB',
            'WORKSTATION_01', 'WORKSTATION_02', 'WORKSTATION_03', 'WORKSTATION_04',
            'IOT_DEVICE_01', 'IOT_DEVICE_02', 'MOBILE_01', 'MOBILE_02',
            'EXTERNAL_API', 'CLOUD_SERVICE'
        ]
        
        # Add nodes
        for node in nodes:
            self.graph.add_node(node, type=node.split('_')[0], risk=random.randint(1, 10))
            
        # Add edges with weights
        edges = [
            ('FIREWALL', 'ROUTER_MAIN', 1),
            ('ROUTER_MAIN', 'SWITCH_CORE', 1),
            ('SWITCH_CORE', 'SERVER_WEB', 2),
            ('SWITCH_CORE', 'SERVER_DB', 3),
            ('SWITCH_CORE', 'WORKSTATION_01', 1),
            ('SWITCH_CORE', 'WORKSTATION_02', 1),
            ('SWITCH_CORE', 'WORKSTATION_03', 1),
            ('SWITCH_CORE', 'WORKSTATION_04', 1),
            ('ROUTER_MAIN', 'IOT_DEVICE_01', 4),
            ('ROUTER_MAIN', 'IOT_DEVICE_02', 4),
            ('ROUTER_MAIN', 'MOBILE_01', 2),
            ('ROUTER_MAIN', 'MOBILE_02', 2),
            ('FIREWALL', 'EXTERNAL_API', 5),
            ('FIREWALL', 'CLOUD_SERVICE', 2)
        ]
        
        for src, dst, weight in edges:
            self.graph.add_edge(src, dst, weight=weight, traffic=random.randint(10, 1000))
            
    def add_connection(self, src, dst, weight=1):
        """Add a connection between nodes using graph"""
        self.graph.add_edge(src, dst, weight=weight)
        
    def remove_connection(self, src, dst):
        """Remove connection between nodes"""
        if self.graph.has_edge(src, dst):
            self.graph.remove_edge(src, dst)
            
    def find_shortest_path(self, src, dst):
        """Use Dijkstra's algorithm to find shortest path"""
        try:
            path = nx.shortest_path(self.graph, src, dst, weight='weight')
            return path
        except nx.NetworkXNoPath:
            return None
            
    def detect_communities(self):
        """Use community detection algorithms"""
        try:
            # Use greedy modularity communities
            communities = list(nx.algorithms.community.greedy_modularity_communities(self.graph))
            self.communities = communities
            
            result = ["=== NETWORK COMMUNITIES DETECTED ==="]
            for i, community in enumerate(communities):
                result.append(f"COMMUNITY {i+1}: {list(community)}")
                
            return "\n".join(result)
        except Exception as e:
            return f"COMMUNITY DETECTION FAILED: {str(e)}"
            
    def find_critical_nodes(self):
        """Find critical nodes using centrality measures"""
        result = ["=== CRITICAL NETWORK NODES ==="]
        
        # Degree centrality
        degree_centrality = nx.degree_centrality(self.graph)
        result.append("\nDEGREE CENTRALITY (MOST CONNECTED):")
        for node in sorted(degree_centrality, key=degree_centrality.get, reverse=True)[:5]:
            result.append(f"  {node}: {degree_centrality[node]:.3f}")
            
        # Betweenness centrality
        betweenness = nx.betweenness_centrality(self.graph)
        result.append("\nBETWEENNESS CENTRALITY (BRIDGE NODES):")
        for node in sorted(betweenness, key=betweenness.get, reverse=True)[:5]:
            result.append(f"  {node}: {betweenness[node]:.3f}")
            
        # Eigenvector centrality
        try:
            eigenvector = nx.eigenvector_centrality(self.graph, max_iter=1000)
            result.append("\nEIGENVECTOR CENTRALITY (INFLUENTIAL NODES):")
            for node in sorted(eigenvector, key=eigenvector.get, reverse=True)[:5]:
                result.append(f"  {node}: {eigenvector[node]:.3f}")
        except:
            result.append("\nEIGENVECTOR CALCULATION FAILED FOR THIS GRAPH")
            
        return "\n".join(result)
        
    def detect_anomalies(self):
        """Detect network anomalies using graph analysis"""
        self.anomalies = []
        result = ["=== NETWORK ANOMALIES DETECTED ==="]
        
        # Check for isolated nodes
        isolated = list(nx.isolates(self.graph))
        if isolated:
            self.anomalies.append(("ISOLATED NODES", isolated))
            result.append(f"ISOLATED NODES (POTENTIAL RISK): {isolated}")
            
        # Check for high degree nodes (potential hubs)
        degrees = dict(self.graph.degree())
        avg_degree = sum(degrees.values()) / len(degrees) if degrees else 0
        high_degree_nodes = [node for node, degree in degrees.items() 
                           if degree > avg_degree * 2]
        if high_degree_nodes:
            self.anomalies.append(("HIGH DEGREE NODES", high_degree_nodes))
            result.append(f"HIGH DEGREE NODES (POTENTIAL HUBS): {high_degree_nodes}")
            
        # Check for bridge edges
        bridges = list(nx.bridges(self.graph))
        if bridges:
            self.anomalies.append(("BRIDGE EDGES", bridges))
            result.append(f"CRITICAL BRIDGE EDGES: {bridges}")
            
        if not self.anomalies:
            result.append("NO SIGNIFICANT ANOMALIES DETECTED")
            
        return "\n".join(result)
        
    def generate_network_map(self):
        """Generate comprehensive network map"""
        result = ["=== NETWORK TOPOLOGY MAP ==="]
        result.append(f"TOTAL NODES: {self.graph.number_of_nodes()}")
        result.append(f"TOTAL CONNECTIONS: {self.graph.number_of_edges()}")
        result.append(f"NETWORK DENSITY: {nx.density(self.graph):.3f}")
        
        result.append("\n--- NODE DETAILS ---")
        for node in self.graph.nodes():
            neighbors = list(self.graph.neighbors(node))
            result.append(f"{node} -> CONNECTED TO: {neighbors}")
            
        result.append("\n--- CONNECTION METRICS ---")
        for edge in self.graph.edges(data=True):
            src, dst, data = edge
            result.append(f"{src} <-> {dst} [WEIGHT: {data.get('weight', 1)}]")
            
        return "\n".join(result)
        
    def breadth_first_search(self, start_node):
        """BFS for network exploration"""
        visited = set()
        queue = deque([start_node])
        bfs_order = []
        
        while queue:
            node = queue.popleft()
            if node not in visited:
                visited.add(node)
                bfs_order.append(node)
                queue.extend(neighbor for neighbor in self.graph.neighbors(node) 
                           if neighbor not in visited)
                
        return bfs_order
        
    def depth_first_search(self, start_node):
        """DFS for network exploration"""
        visited = set()
        dfs_order = []
        
        def dfs_util(node):
            visited.add(node)
            dfs_order.append(node)
            for neighbor in self.graph.neighbors(node):
                if neighbor not in visited:
                    dfs_util(neighbor)
                    
        dfs_util(start_node)
        return dfs_order
        
    def calculate_network_robustness(self):
        """Calculate how robust the network is to failures"""
        try:
            # Node connectivity
            node_connectivity = nx.node_connectivity(self.graph)
            # Average shortest path length
            avg_path_length = nx.average_shortest_path_length(self.graph)
            # Clustering coefficient
            clustering = nx.average_clustering(self.graph)
            
            return {
                'node_connectivity': node_connectivity,
                'average_path_length': avg_path_length,
                'clustering_coefficient': clustering
            }
        except:
            return {'error': 'COULD NOT CALCULATE ROBUSTNESS METRICS'}
            
    def add_threat_to_node(self, node, threat_info):
        """Add threat information to a node"""
        self.node_threats[node].append({
            'timestamp': datetime.now(),
            'threat': threat_info
        })
        
    def get_node_threats(self, node):
        """Get all threats for a node"""
        return self.node_threats.get(node, [])
        
    def find_suspicious_subgraphs(self):
        """Find subgraphs with high threat concentration"""
        suspicious = []
        for node in self.graph.nodes():
            if len(self.node_threats[node]) > 2:  # More than 2 threats
                # Get connected component
                component = nx.node_connected_component(self.graph, node)
                threat_count = sum(len(self.node_threats[n]) for n in component)
                if threat_count > 5:
                    suspicious.append((component, threat_count))
                    
        return suspicious
        
    def display_structure(self):
        """Display graph structure for DSA visualization"""
        result = ["=== GRAPH DATA STRUCTURE ==="]
        result.append("IMPLEMENTATION: ADJACENCY LIST USING NETWORKX")
        result.append(f"NODES: {list(self.graph.nodes())}")
        result.append("\nADJACENCY LIST:")
        for node in self.graph.nodes():
            neighbors = list(self.graph.neighbors(node))
            result.append(f"  {node}: {neighbors}")
            
        result.append("\nGRAPH PROPERTIES:")
        result.append(f"  - DIRECTED: {self.graph.is_directed()}")
        result.append(f"  - CONNECTED: {nx.is_connected(self.graph)}")
        result.append(f"  - CYCLIC: {not nx.is_directed_acyclic_graph(self.graph)}")
        
        return "\n".join(result)
        
    def deep_analysis(self):
        """Perform deep graph analysis"""
        result = ["=== DEEP GRAPH ANALYSIS ==="]
        
        # Centrality measures
        result.append("\nCENTRALITY ANALYSIS:")
        centrality = nx.degree_centrality(self.graph)
        for node, cent in sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:3]:
            result.append(f"  {node}: {cent:.3f}")
            
        # Clustering
        result.append(f"\nGLOBAL CLUSTERING COEFFICIENT: {nx.average_clustering(self.graph):.3f}")
        
        # Path analysis
        if nx.is_connected(self.graph):
            result.append(f"DIAMETER: {nx.diameter(self.graph)}")
            result.append(f"AVERAGE PATH LENGTH: {nx.average_shortest_path_length(self.graph):.3f}")
            
        return "\n".join(result)
        
    def generate_report(self):
        """Generate graph analysis report"""
        result = ["GRAPH ANALYSIS REPORT:"]
        result.append(f"- TOTAL NODES: {self.graph.number_of_nodes()}")
        result.append(f"- TOTAL EDGES: {self.graph.number_of_edges()}")
        result.append(f"- NETWORK DENSITY: {nx.density(self.graph):.3f}")
        result.append(f"- CONNECTED COMPONENTS: {nx.number_connected_components(self.graph)}")
        
        return "\n".join(result)
        
    def get_node_count(self):
        """Get total number of nodes"""
        return self.graph.number_of_nodes()