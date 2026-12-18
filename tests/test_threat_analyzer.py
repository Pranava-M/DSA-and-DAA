"""Regression tests for the Quantum-Secure Network Threat Analyzer's data structures."""
import sys
import threading
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DSA and DAA" / "Quantum Secure Network Threat" / "Quantum-Secure-Network-Threat-Analyzer-main"))
from queue_manager import PacketQueueManager  # noqa: E402
from stack_analyzer import ThreatStackAnalyzer  # noqa: E402

THREAT = {"type": "DDoS", "severity": "HIGH", "source": "10.0.0.9", "details": "flood", "time": datetime.now()}


def finishes(fn, *args, timeout=5):
    """Run fn in a thread and report whether it returned (a deadlock never does)."""
    out = {}
    t = threading.Thread(target=lambda: out.setdefault("value", fn(*args)), daemon=True)
    t.start()
    t.join(timeout)
    assert not t.is_alive(), f"{fn.__qualname__} deadlocked"
    return out.get("value")


def test_stack_structure_view_does_not_deadlock():
    stack = ThreatStackAnalyzer()
    stack.push_alert(THREAT)
    assert "ALERT" in finishes(stack.display_structure)


def test_investigation_steps_can_be_added_undone_and_backtracked():
    stack = ThreatStackAnalyzer()
    stack.push_alert(THREAT)
    alert_id = stack.alert_stack[-1].alert_id
    assert finishes(stack.add_investigation_step, alert_id, "checked firewall logs") is True
    assert alert_id in finishes(stack.backtrack_investigation, alert_id)
    assert finishes(stack.undo_investigation_step, alert_id) is not None


def test_queue_structure_view_does_not_deadlock():
    queue = PacketQueueManager()
    queue.enqueue_packet({"src_ip": "10.0.0.1", "dst_ip": "10.0.0.2", "protocol": "TCP"})
    assert "QUEUE" in finishes(queue.display_structure)


def test_traffic_report_works_before_any_threat_is_seen():
    queue = PacketQueueManager()
    queue.enqueue_packet({"src_ip": "10.0.0.1", "dst_ip": "10.0.0.2", "protocol": "TCP"})
    assert "TRAFFIC" in finishes(queue.generate_traffic_report)
    assert finishes(queue.get_performance_metrics)["threat_detection_rate"] == 0
