"""
Flask Backend for Network Scanner Tool
Serves the frontend and provides API endpoints for network metrics.
"""

import threading
import time
import webbrowser
import sys
import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from network_scanner import NetworkScanner
from network_info import NetworkInfo

# Handle static files when running as PyInstaller executable
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    base_path = sys._MEIPASS
    static_folder = os.path.join(base_path, 'static')
else:
    # Running as script
    static_folder = 'static'

app = Flask(__name__, static_folder=static_folder)
CORS(app)

# Global variables
scanner = NetworkScanner()
network_info_collector = NetworkInfo()
scanning_active = False
metrics_history = []
max_history_size = 100
current_metrics = {}
network_info = {}  # Store network info (fetched once)
network_info_fetched = False
speedtest_last_run = 0
speedtest_interval = 300  # Run speedtest every 5 minutes


def collect_metrics_continuously():
    """Background thread that continuously collects network metrics."""
    global scanning_active, metrics_history, current_metrics, speedtest_last_run
    
    while scanning_active:
        try:
            # Determine if we should run speedtest
            current_time = time.time()
            include_speedtest = (current_time - speedtest_last_run) >= speedtest_interval
            
            # Collect metrics
            metrics = scanner.scan_network(include_speedtest=include_speedtest)
            
            if include_speedtest:
                speedtest_last_run = current_time
            
            # Update current metrics
            current_metrics = metrics
            
            # Add to history
            metrics_history.append(metrics)
            
            # Keep history size manageable
            if len(metrics_history) > max_history_size:
                metrics_history.pop(0)
            
            # Wait before next scan (2-3 seconds for continuous monitoring)
            time.sleep(2.5)
            
        except Exception as e:
            print(f"Error collecting metrics: {e}")
            time.sleep(2.5)


@app.route('/')
def index():
    """Serve the main HTML page."""
    return send_from_directory(static_folder, 'index.html')


@app.route('/api/metrics')
def get_metrics():
    """Get current network metrics."""
    global current_metrics, metrics_history, network_info
    
    response = {
        "current": current_metrics,
        "history": metrics_history[-20:] if metrics_history else [],  # Last 20 data points
        "network_info": network_info
    }
    
    return jsonify(response)


@app.route('/api/start', methods=['POST'])
def start_scanning():
    """Start continuous network scanning."""
    global scanning_active, network_info, network_info_fetched
    
    if not scanning_active:
        # Fetch network info once when monitoring starts (static data, doesn't change)
        if not network_info_fetched:
            try:
                network_info = network_info_collector.get_all_info()
                network_info_fetched = True
            except Exception as e:
                print(f"Error fetching network info: {e}")
                network_info = {}
        
        scanning_active = True
        thread = threading.Thread(target=collect_metrics_continuously, daemon=True)
        thread.start()
        return jsonify({"status": "started"})
    else:
        return jsonify({"status": "already_running"})


@app.route('/api/stop', methods=['POST'])
def stop_scanning():
    """Stop continuous network scanning."""
    global scanning_active, network_info_fetched
    scanning_active = False
    # Reset flag so network info can be fetched again if monitoring is restarted
    network_info_fetched = False
    return jsonify({"status": "stopped"})


@app.route('/api/status')
def get_status():
    """Get scanning status."""
    global scanning_active
    return jsonify({"scanning": scanning_active})


def open_browser():
    """Open the default browser after a short delay."""
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')


if __name__ == '__main__':
    # Don't start scanning automatically - wait for user to click start
    scanning_active = False
    
    # Open browser automatically
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Run Flask app
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

