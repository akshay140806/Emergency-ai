#!/usr/bin/env python3
"""
Emergency AI System - Master Startup Script
Starts all components with proper configuration
"""

import os
import sys
import subprocess
import time
import socket
from pathlib import Path

def is_port_open(port):
    """Check if port is already in use"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        result = sock.connect_ex(('127.0.0.1', port))
        return result == 0
    finally:
        sock.close()

def print_banner():
    """Print system startup banner"""
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║        EMERGENCY AI SYSTEM - UNIFIED GATEWAY                  ║
║                                                               ║
║  Powered by Google Gemini API                                 ║
║  Real-time Emergency Detection & Response Coordination        ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)

def start_gateway():
    """Start the Integration Gateway"""
    print("\n[1] Starting Integration Gateway...")
    print("    Port: 5000")
    print("    API: Google Gemini (gemini-2.5-flash)")
    print("    Status: Initializing...")
    
    gateway_dir = Path("integration-gateway")
    
    if not gateway_dir.exists():
        print("    ERROR: integration-gateway directory not found")
        return None
    
    # Set environment variables
    env = os.environ.copy()
    env["GEMINI_API_KEY"] = "AIzaSyDcc609Q0rQtxkaquytV-Lwnz7t-efXdSY"
    env["FLASK_ENV"] = "development"
    
    try:
        # Start gateway in background
        process = subprocess.Popen(
            ["python", "gateway.py"],
            cwd=str(gateway_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for port to be open
        max_wait = 30
        for i in range(max_wait):
            if is_port_open(5000):
                print("    ✓ Gateway started successfully")
                print("    ✓ Listening on http://localhost:5000")
                return process
            time.sleep(1)
            if i % 5 == 0:
                print(f"    Waiting... ({i}/{max_wait}s)")
        
        print("    ✗ Failed to start gateway - timeout")
        return None
        
    except Exception as e:
        print(f"    ✗ Error starting gateway: {e}")
        return None

def display_system_info():
    """Display system information"""
    print("\n" + "=" * 70)
    print("SYSTEM CONFIGURATION")
    print("=" * 70)
    
    info = {
        "Gateway": "http://localhost:5000",
        "API Model": "gemini-2.5-flash",
        "Environment": "development",
        "Debug Mode": "enabled",
        "Classification Types": "9 (FIRE, MEDICAL, ACCIDENT, CRIME, POLICE, DISTRESS, TRAFFIC, RESCUE, OTHER)",
        "Features": "Text, Voice, Image, Location Extraction"
    }
    
    for key, value in info.items():
        print(f"  {key:.<30} {value}")

def display_endpoints():
    """Display available API endpoints"""
    print("\n" + "=" * 70)
    print("AVAILABLE API ENDPOINTS")
    print("=" * 70)
    
    endpoints = [
        ("POST", "/api/user/report", "Submit emergency report"),
        ("POST", "/api/classify/text", "Classify text emergency"),
        ("POST", "/api/classify/voice", "Classify voice/audio"),
        ("POST", "/api/classify/image", "Analyze image for incidents"),
        ("GET", "/health", "System health check"),
        ("GET", "/metrics", "Prometheus metrics"),
    ]
    
    for method, path, desc in endpoints:
        print(f"  [{method:4}] http://localhost:5000{path:30} -> {desc}")

def display_next_steps():
    """Display next steps"""
    print("\n" + "=" * 70)
    print("QUICK START")
    print("=" * 70)
    
    steps = [
        ("Health Check", 'curl http://localhost:5000/health'),
        ("View Metrics", 'curl http://localhost:5000/metrics'),
        ("Test Classification", 'python test_gemini_simple.py'),
        ("Submit Emergency", 'python -m requests.post http://localhost:5000/api/user/report -H "Content-Type: application/json" -d \'{"text":"Fire emergency","incident_type":"FIRE"}\''),
    ]
    
    for i, (name, cmd) in enumerate(steps, 1):
        print(f"  {i}. {name}")
        print(f"     {cmd}")

def main():
    """Main startup sequence"""
    print_banner()
    
    print("\nStarting Emergency AI System Components...")
    print("=" * 70)
    
    # Start gateway
    gateway_process = start_gateway()
    
    if not gateway_process:
        print("\n✗ Failed to start system")
        return 1
    
    # Display system info
    display_system_info()
    display_endpoints()
    display_next_steps()
    
    print("\n" + "=" * 70)
    print("SYSTEM STATUS: OPERATIONAL")
    print("=" * 70)
    print("\n✓ Emergency AI Gateway is running!")
    print("✓ Ready to receive emergency reports")
    print("✓ Real-time incident classification active")
    print("\nPress CTRL+C to stop the system")
    print("\nFor help, see:")
    print("  - QUICK_REFERENCE.md")
    print("  - GEMINI_SETUP_COMPLETE.md")
    print("  - GEMINI_API_GUIDE.md")
    
    # Keep system running
    try:
        gateway_process.wait()
    except KeyboardInterrupt:
        print("\n\nShutting down Emergency AI System...")
        gateway_process.terminate()
        gateway_process.wait()
        print("System stopped.")
        return 0
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
