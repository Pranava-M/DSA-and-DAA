import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx
from collections import deque
import hashlib
import json
from datetime import datetime

# Import our DSA modules
from graph_analyzer import NetworkGraphAnalyzer
from hash_manager import QuantumHashManager
from tree_analyzer import ThreatClassificationTree
from queue_manager import PacketQueueManager
from stack_analyzer import ThreatStackAnalyzer

class QuantumSecurityAnalyzer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QUANTUM-SECURE NETWORK THREAT ANALYZER v3.0")
        self.root.geometry("1600x1000")
        self.root.configure(bg='white')
        
        # Initialize DSA components
        self.graph_analyzer = NetworkGraphAnalyzer()
        self.hash_manager = QuantumHashManager()
        self.tree_analyzer = ThreatClassificationTree()
        self.queue_manager = PacketQueueManager()
        self.stack_analyzer = ThreatStackAnalyzer()
        
        self.running = False
        self.analysis_thread = None
        self.threat_level = "LOW"
        self.packet_count = 0
        self.threat_count = 0
        
        self.setup_gui()
        self.load_sample_data()
        
    def setup_gui(self):
        # Create clean style with larger fonts
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles with larger fonts
        style.configure('TFrame', background='white')
        style.configure('TLabel', background='white', foreground='black', font=('Arial', 14))
        style.configure('Title.TLabel', background='white', foreground='black', font=('Arial', 20, 'bold'))
        style.configure('TButton', font=('Arial', 12), background='#f0f0f0')
        style.configure('Warning.TButton', font=('Arial', 12), background='#d0d0d0')
        style.configure('TNotebook', background='white')
        style.configure('TNotebook.Tab', background='#e0e0e0', foreground='black', font=('Arial', 12))
        
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = ttk.Label(header_frame, text="QUANTUM-SECURE NETWORK THREAT ANALYZER", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Status frame
        status_frame = ttk.Frame(header_frame)
        status_frame.pack(side=tk.RIGHT)
        
        self.threat_label = ttk.Label(status_frame, text=f"THREAT LEVEL: {self.threat_level}", 
                                    font=('Arial', 16, 'bold'),
                                    foreground=self.get_threat_color())
        self.threat_label.pack(side=tk.RIGHT, padx=15)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = ttk.Button(control_frame, text="START ANALYSIS", command=self.start_analysis)
        self.start_btn.pack(side=tk.LEFT, padx=8)
        
        self.stop_btn = ttk.Button(control_frame, text="STOP ANALYSIS", command=self.stop_analysis, state='disabled')
        self.stop_btn.pack(side=tk.LEFT, padx=8)
        
        ttk.Button(control_frame, text="GENERATE REPORT", command=self.generate_report).pack(side=tk.LEFT, padx=8)
        ttk.Button(control_frame, text="CLEAR DATA", command=self.clear_data).pack(side=tk.LEFT, padx=8)
        ttk.Button(control_frame, text="DEEP SCAN", command=self.deep_scan).pack(side=tk.LEFT, padx=8)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Dashboard Tab
        dashboard_frame = ttk.Frame(notebook)
        notebook.add(dashboard_frame, text="DASHBOARD")
        self.setup_dashboard_tab(dashboard_frame)
        
        # Network Graph Tab
        graph_frame = ttk.Frame(notebook)
        notebook.add(graph_frame, text="NETWORK GRAPH")
        self.setup_graph_tab(graph_frame)
        
        # Threat Analysis Tab
        threat_frame = ttk.Frame(notebook)
        notebook.add(threat_frame, text="THREAT ANALYSIS")
        self.setup_threat_tab(threat_frame)
        
        # Quantum Security Tab
        quantum_frame = ttk.Frame(notebook)
        notebook.add(quantum_frame, text="QUANTUM SECURITY")
        self.setup_quantum_tab(quantum_frame)
        
        # Data Structures Tab
        dsa_frame = ttk.Frame(notebook)
        notebook.add(dsa_frame, text="DSA VISUALIZATION")
        self.setup_dsa_tab(dsa_frame)
        
        # Log Tab
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="SYSTEM LOG")
        self.setup_log_tab(log_frame)
        
    def setup_dashboard_tab(self, parent):
        # Metrics frame
        metrics_frame = ttk.Frame(parent)
        metrics_frame.pack(fill=tk.X, pady=15)
        
        # Real-time metrics
        metrics = [
            ("PACKETS ANALYZED", "0"),
            ("THREATS DETECTED", "0"),
            ("ENCRYPTED SESSIONS", "0"),
            ("NETWORK NODES", "0")
        ]
        
        self.metric_labels = {}
        for i, (name, value) in enumerate(metrics):
            frame = ttk.Frame(metrics_frame)
            frame.pack(side=tk.LEFT, expand=True, padx=15)
            
            ttk.Label(frame, text=name, font=('Arial', 14, 'bold')).pack()
            label = ttk.Label(frame, text=value, font=('Arial', 24, 'bold'), foreground='black')
            label.pack()
            self.metric_labels[name] = label
        
        # Charts frame
        charts_frame = ttk.Frame(parent)
        charts_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        # Left chart - Threat distribution
        left_chart_frame = ttk.Frame(charts_frame)
        left_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        ttk.Label(left_chart_frame, text="THREAT DISTRIBUTION", font=('Arial', 16, 'bold')).pack()
        self.setup_threat_chart(left_chart_frame)
        
        # Right chart - Network traffic
        right_chart_frame = ttk.Frame(charts_frame)
        right_chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)
        
        ttk.Label(right_chart_frame, text="NETWORK TRAFFIC", font=('Arial', 16, 'bold')).pack()
        self.setup_traffic_chart(right_chart_frame)
        
    def setup_threat_chart(self, parent):
        # Set larger font for matplotlib
        plt.rcParams.update({'font.size': 12})
        
        fig, ax = plt.subplots(figsize=(7, 5), facecolor='white')
        ax.set_facecolor('white')
        
        threats = ['MALWARE', 'DDOS', 'PHISHING', 'BRUTE FORCE', 'ZERO-DAY']
        counts = [0, 0, 0, 0, 0]
        
        # Use red for the bars
        bars = ax.bar(threats, counts, color='red', edgecolor='black', alpha=0.8)
        ax.tick_params(colors='black', labelsize=12)
        ax.set_ylabel('COUNT', color='black', fontsize=14)
        ax.set_title('THREAT DISTRIBUTION', color='black', fontsize=16, fontweight='bold')
        
        for spine in ax.spines.values():
            spine.set_color('black')
            spine.set_linewidth(2)
            
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.threat_chart = (fig, ax, bars)
        
    def setup_traffic_chart(self, parent):
        # Set larger font for matplotlib
        plt.rcParams.update({'font.size': 12})
        
        fig, ax = plt.subplots(figsize=(7, 5), facecolor='white')
        ax.set_facecolor('white')
        
        time_points = list(range(10))
        traffic_data = [0] * 10
        
        # Use red for the line
        line, = ax.plot(time_points, traffic_data, color='red', linewidth=3)
        ax.tick_params(colors='black', labelsize=12)
        ax.set_ylabel('PACKETS/SECOND', color='black', fontsize=14)
        ax.set_title('REAL-TIME NETWORK TRAFFIC', color='black', fontsize=16, fontweight='bold')
        ax.set_ylim(0, 100)
        
        for spine in ax.spines.values():
            spine.set_color('black')
            spine.set_linewidth(2)
            
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.traffic_chart = (fig, ax, line, traffic_data)
        
    def setup_graph_tab(self, parent):
        # Network graph visualization
        graph_control_frame = ttk.Frame(parent)
        graph_control_frame.pack(fill=tk.X, pady=15)
        
        ttk.Button(graph_control_frame, text="GENERATE NETWORK MAP", 
                  command=self.generate_network_map).pack(side=tk.LEFT, padx=8)
        ttk.Button(graph_control_frame, text="DETECT COMMUNITIES", 
                  command=self.detect_communities).pack(side=tk.LEFT, padx=8)
        ttk.Button(graph_control_frame, text="FIND CRITICAL NODES", 
                  command=self.find_critical_nodes).pack(side=tk.LEFT, padx=8)
        
        # Graph display area with larger font
        self.graph_text = scrolledtext.ScrolledText(parent, height=20, bg='white', fg='black', 
                                                   font=('Consolas', 14), wrap=tk.WORD)
        self.graph_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
    def setup_threat_tab(self, parent):
        # Threat analysis controls
        threat_control_frame = ttk.Frame(parent)
        threat_control_frame.pack(fill=tk.X, pady=15)
        
        ttk.Button(threat_control_frame, text="SCAN FOR ANOMALIES", 
                  command=self.scan_anomalies).pack(side=tk.LEFT, padx=8)
        ttk.Button(threat_control_frame, text="PATTERN ANALYSIS", 
                  command=self.pattern_analysis).pack(side=tk.LEFT, padx=8)
        ttk.Button(threat_control_frame, text="THREAT CORRELATION", 
                  command=self.threat_correlation).pack(side=tk.LEFT, padx=8)
        
        # Threat display
        threat_display_frame = ttk.Frame(parent)
        threat_display_frame.pack(fill=tk.BOTH, expand=True)
        
        # Threat list
        threat_list_frame = ttk.Frame(threat_display_frame)
        threat_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8)
        
        ttk.Label(threat_list_frame, text="DETECTED THREATS", font=('Arial', 16, 'bold')).pack()
        
        # Configure treeview with larger font
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 12))
        style.configure("Treeview.Heading", font=('Arial', 14, 'bold'))
        
        self.threat_tree = ttk.Treeview(threat_list_frame, columns=('Time', 'Type', 'Severity', 'Source', 'Target'), 
                                       show='headings', height=15)
        self.threat_tree.heading('Time', text='TIME')
        self.threat_tree.heading('Type', text='TYPE')
        self.threat_tree.heading('Severity', text='SEVERITY')
        self.threat_tree.heading('Source', text='SOURCE')
        self.threat_tree.heading('Target', text='TARGET')
        
        # Set column widths
        self.threat_tree.column('Time', width=150)
        self.threat_tree.column('Type', width=120)
        self.threat_tree.column('Severity', width=100)
        self.threat_tree.column('Source', width=150)
        self.threat_tree.column('Target', width=150)
        
        self.threat_tree.pack(fill=tk.BOTH, expand=True)
        
        # Threat details
        detail_frame = ttk.Frame(threat_display_frame)
        detail_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8)
        
        ttk.Label(detail_frame, text="THREAT DETAILS", font=('Arial', 16, 'bold')).pack()
        self.threat_details = scrolledtext.ScrolledText(detail_frame, height=15, bg='white', 
                                                       fg='black', font=('Consolas', 14))
        self.threat_details.pack(fill=tk.BOTH, expand=True)
        
    def setup_quantum_tab(self, parent):
        # Quantum security controls
        quantum_control_frame = ttk.Frame(parent)
        quantum_control_frame.pack(fill=tk.X, pady=15)
        
        ttk.Button(quantum_control_frame, text="GENERATE QUANTUM KEYS", 
                  command=self.generate_quantum_keys).pack(side=tk.LEFT, padx=8)
        ttk.Button(quantum_control_frame, text="ENCRYPT COMMUNICATIONS", 
                  command=self.encrypt_comms).pack(side=tk.LEFT, padx=8)
        ttk.Button(quantum_control_frame, text="HASH INTEGRITY CHECK", 
                  command=self.hash_check).pack(side=tk.LEFT, padx=8)
        
        # Quantum security display
        quantum_display_frame = ttk.Frame(parent)
        quantum_display_frame.pack(fill=tk.BOTH, expand=True)
        
        self.quantum_text = scrolledtext.ScrolledText(quantum_display_frame, bg='white', fg='black',
                                                     font=('Consolas', 14))
        self.quantum_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
    def setup_dsa_tab(self, parent):
        # DSA visualization controls
        dsa_control_frame = ttk.Frame(parent)
        dsa_control_frame.pack(fill=tk.X, pady=15)
        
        ttk.Button(dsa_control_frame, text="SHOW GRAPH STRUCTURE", 
                  command=self.show_graph_dsa).pack(side=tk.LEFT, padx=8)
        ttk.Button(dsa_control_frame, text="SHOW HASH TABLE", 
                  command=self.show_hash_dsa).pack(side=tk.LEFT, padx=8)
        ttk.Button(dsa_control_frame, text="SHOW THREAT TREE", 
                  command=self.show_tree_dsa).pack(side=tk.LEFT, padx=8)
        ttk.Button(dsa_control_frame, text="SHOW PACKET QUEUE", 
                  command=self.show_queue_dsa).pack(side=tk.LEFT, padx=8)
        ttk.Button(dsa_control_frame, text="SHOW ALERT STACK", 
                  command=self.show_stack_dsa).pack(side=tk.LEFT, padx=8)
        
        # DSA visualization area
        self.dsa_text = scrolledtext.ScrolledText(parent, height=20, bg='white', fg='black',
                                                 font=('Consolas', 14))
        self.dsa_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
    def setup_log_tab(self, parent):
        # System log
        self.log_text = scrolledtext.ScrolledText(parent, bg='white', fg='black',
                                                 font=('Consolas', 14))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
    def get_threat_color(self):
        colors = {
            "LOW": "black",
            "MEDIUM": "#666666", 
            "HIGH": "#333333",
            "CRITICAL": "black"
        }
        return colors.get(self.threat_level, "black")
        
    def load_sample_data(self):
        # Load initial sample data for demonstration
        self.log_message("SYSTEM INITIALIZED WITH QUANTUM-RESISTANT ALGORITHMS")
        self.log_message("DSA COMPONENTS LOADED: GRAPH, HASH, TREE, QUEUE, STACK")
        self.log_message("READY TO START NETWORK ANALYSIS")
        
    def start_analysis(self):
        self.running = True
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        
        self.analysis_thread = threading.Thread(target=self.analysis_worker, daemon=True)
        self.analysis_thread.start()
        
        self.log_message("NETWORK THREAT ANALYSIS STARTED")
        
    def stop_analysis(self):
        self.running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.log_message("ANALYSIS STOPPED")
        
    def analysis_worker(self):
        while self.running:
            # Simulate network packet processing
            self.process_packets()
            self.update_dashboard()
            time.sleep(1)
            
    def process_packets(self):
        # Simulate packet processing using our DSA components
        packets_processed = random.randint(5, 20)
        self.packet_count += packets_processed
        
        # Use queue for packet processing
        for i in range(packets_processed):
            packet = self.generate_simulated_packet()
            self.queue_manager.enqueue_packet(packet)
            
        # Process packets from queue
        processed = self.queue_manager.process_batch(5)
        
        # Analyze packets for threats
        for packet in processed:
            threat_detected = self.analyze_packet_for_threats(packet)
            if threat_detected:
                self.threat_count += 1
                # Use stack for threat alerts
                self.stack_analyzer.push_alert(threat_detected)
                
        # Update threat level
        self.update_threat_level()
        
    def generate_simulated_packet(self):
        sources = ["192.168.1." + str(i) for i in range(1, 50)]
        destinations = ["10.0.0." + str(i) for i in range(1, 30)] + ["external.com"]
        protocols = ["TCP", "UDP", "HTTP", "HTTPS", "DNS"]
        threat_types = [None, "MALWARE", "DDOS", "PHISHING", "BRUTE FORCE"]
        
        return {
            'src_ip': random.choice(sources),
            'dst_ip': random.choice(destinations),
            'protocol': random.choice(protocols),
            'timestamp': datetime.now(),
            'threat': random.choice(threat_types) if random.random() < 0.1 else None
        }
        
    def analyze_packet_for_threats(self, packet):
        if packet['threat']:
            threat_info = {
                'time': packet['timestamp'],
                'type': packet['threat'],
                'severity': random.choice(['LOW', 'MEDIUM', 'HIGH']),
                'source': packet['src_ip'],
                'target': packet['dst_ip'],
                'details': f"DETECTED {packet['threat']} ACTIVITY FROM {packet['src_ip']}"
            }
            
            # Add to threat tree and hash table
            self.tree_analyzer.add_threat(threat_info)
            self.hash_manager.store_threat_pattern(threat_info)
            
            return threat_info
        return None
        
    def update_threat_level(self):
        threat_rate = self.threat_count / max(1, self.packet_count)
        
        if threat_rate > 0.1:
            self.threat_level = "CRITICAL"
        elif threat_rate > 0.05:
            self.threat_level = "HIGH" 
        elif threat_rate > 0.02:
            self.threat_level = "MEDIUM"
        else:
            self.threat_level = "LOW"
            
        self.threat_label.config(text=f"THREAT LEVEL: {self.threat_level}", 
                               foreground=self.get_threat_color())
        
    def update_dashboard(self):
        # Update metrics
        self.metric_labels["PACKETS ANALYZED"].config(text=str(self.packet_count))
        self.metric_labels["THREATS DETECTED"].config(text=str(self.threat_count))
        self.metric_labels["ENCRYPTED SESSIONS"].config(text=str(random.randint(50, 200)))
        self.metric_labels["NETWORK NODES"].config(text=str(self.graph_analyzer.get_node_count()))
        
        # Update charts
        self.update_charts()
        
    def update_charts(self):
        # Update threat chart
        fig, ax, bars = self.threat_chart
        threats = ['MALWARE', 'DDOS', 'PHISHING', 'BRUTE FORCE', 'ZERO-DAY']
        counts = [random.randint(0, 20) for _ in threats]
        
        for bar, count in zip(bars, counts):
            bar.set_height(count)
            
        ax.relim()
        ax.autoscale_view()
        self.threat_chart[0].canvas.draw()
        
        # Update traffic chart
        fig, ax, line, data = self.traffic_chart
        data.append(random.randint(10, 100))
        if len(data) > 10:
            data.pop(0)
            
        line.set_ydata(data)
        ax.relim()
        ax.autoscale_view()
        self.traffic_chart[0].canvas.draw()
        
    def generate_network_map(self):
        self.log_message("GENERATING NETWORK TOPOLOGY MAP...")
        graph_info = self.graph_analyzer.generate_network_map()
        self.graph_text.delete(1.0, tk.END)
        self.graph_text.insert(tk.END, graph_info)
        
    def detect_communities(self):
        self.log_message("DETECTING NETWORK COMMUNITIES...")
        communities = self.graph_analyzer.detect_communities()
        self.graph_text.delete(1.0, tk.END)
        self.graph_text.insert(tk.END, communities)
        
    def find_critical_nodes(self):
        self.log_message("FINDING CRITICAL NETWORK NODES...")
        critical_nodes = self.graph_analyzer.find_critical_nodes()
        self.graph_text.delete(1.0, tk.END)
        self.graph_text.insert(tk.END, critical_nodes)
        
    def scan_anomalies(self):
        self.log_message("SCANNING FOR NETWORK ANOMALIES...")
        anomalies = self.graph_analyzer.detect_anomalies()
        
        # Display in threat tab
        self.threat_details.delete(1.0, tk.END)
        self.threat_details.insert(tk.END, anomalies)
        
    def pattern_analysis(self):
        self.log_message("PERFORMING THREAT PATTERN ANALYSIS...")
        patterns = self.hash_manager.analyze_patterns()
        self.threat_details.delete(1.0, tk.END)
        self.threat_details.insert(tk.END, patterns)
        
    def threat_correlation(self):
        self.log_message("CORRELATING THREAT INTELLIGENCE...")
        correlation = self.tree_analyzer.correlate_threats()
        self.threat_details.delete(1.0, tk.END)
        self.threat_details.insert(tk.END, correlation)
        
    def generate_quantum_keys(self):
        self.log_message("GENERATING QUANTUM-RESISTANT ENCRYPTION KEYS...")
        keys = self.hash_manager.generate_quantum_keys()
        self.quantum_text.delete(1.0, tk.END)
        self.quantum_text.insert(tk.END, keys)
        
    def encrypt_comms(self):
        self.log_message("ENCRYPTING NETWORK COMMUNICATIONS...")
        encryption_info = self.hash_manager.encrypt_communications()
        self.quantum_text.delete(1.0, tk.END)
        self.quantum_text.insert(tk.END, encryption_info)
        
    def hash_check(self):
        self.log_message("PERFORMING CRYPTOGRAPHIC INTEGRITY CHECK...")
        integrity = self.hash_manager.verify_integrity()
        self.quantum_text.delete(1.0, tk.END)
        self.quantum_text.insert(tk.END, integrity)
        
    def show_graph_dsa(self):
        self.log_message("DISPLAYING GRAPH DATA STRUCTURE...")
        graph_info = self.graph_analyzer.display_structure()
        self.dsa_text.delete(1.0, tk.END)
        self.dsa_text.insert(tk.END, graph_info)
        
    def show_hash_dsa(self):
        self.log_message("DISPLAYING HASH TABLE STRUCTURE...")
        hash_info = self.hash_manager.display_structure()
        self.dsa_text.delete(1.0, tk.END)
        self.dsa_text.insert(tk.END, hash_info)
        
    def show_tree_dsa(self):
        self.log_message("DISPLAYING THREAT TREE STRUCTURE...")
        tree_info = self.tree_analyzer.display_structure()
        self.dsa_text.delete(1.0, tk.END)
        self.dsa_text.insert(tk.END, tree_info)
        
    def show_queue_dsa(self):
        self.log_message("DISPLAYING PACKET QUEUE STRUCTURE...")
        queue_info = self.queue_manager.display_structure()
        self.dsa_text.delete(1.0, tk.END)
        self.dsa_text.insert(tk.END, queue_info)
        
    def show_stack_dsa(self):
        self.log_message("DISPLAYING ALERT STACK STRUCTURE...")
        stack_info = self.stack_analyzer.display_structure()
        self.dsa_text.delete(1.0, tk.END)
        self.dsa_text.insert(tk.END, stack_info)
        
    def generate_report(self):
        self.log_message("GENERATING COMPREHENSIVE SECURITY REPORT...")
        report = self.generate_comprehensive_report()
        messagebox.showinfo("SECURITY REPORT", "COMPREHENSIVE REPORT GENERATED SUCCESSFULLY!")
        
    def clear_data(self):
        self.packet_count = 0
        self.threat_count = 0
        self.threat_level = "LOW"
        self.update_dashboard()
        self.log_message("ALL DATA CLEARED. SYSTEM RESET.")
        
    def deep_scan(self):
        self.log_message("INITIATING DEEP SECURITY SCAN...")
        # Perform comprehensive analysis using all DSA components
        results = []
        results.append(self.graph_analyzer.deep_analysis())
        results.append(self.hash_manager.comprehensive_scan())
        results.append(self.tree_analyzer.deep_analysis())
        
        self.threat_details.delete(1.0, tk.END)
        self.threat_details.insert(tk.END, "\n".join(results))
        
    def generate_comprehensive_report(self):
        report = []
        report.append("=== QUANTUM-SECURE NETWORK ANALYSIS REPORT ===")
        report.append(f"GENERATED: {datetime.now()}")
        report.append(f"TOTAL PACKETS ANALYZED: {self.packet_count}")
        report.append(f"THREATS DETECTED: {self.threat_count}")
        report.append(f"CURRENT THREAT LEVEL: {self.threat_level}")
        report.append("\n--- GRAPH ANALYSIS ---")
        report.append(self.graph_analyzer.generate_report())
        report.append("\n--- THREAT INTELLIGENCE ---")
        report.append(self.tree_analyzer.generate_report())
        report.append("\n--- CRYPTOGRAPHIC SECURITY ---")
        report.append(self.hash_manager.generate_report())
        
        return "\n".join(report)
        
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = QuantumSecurityAnalyzer()
    app.run()