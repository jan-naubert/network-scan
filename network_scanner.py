"""
Network Scanner Module
Collects various network metrics including latency, packet loss, speeds, jitter, and DNS lookup times.
"""

import time
import socket
import statistics
from typing import Dict, List, Optional
import ping3
import speedtest
import psutil
from network_info import NetworkInfo


class NetworkScanner:
    """Main class for scanning network metrics."""
    
    def __init__(self):
        self.ping_servers = [
            "8.8.8.8",      # Google DNS
            "1.1.1.1",      # Cloudflare DNS
            "208.67.222.222",  # OpenDNS
        ]
        self.ping_count = 5
        self.ping_timeout = 3
        self.network_info = NetworkInfo()
        
    def get_ping_metrics(self) -> Dict:
        """
        Ping multiple servers to measure latency and packet loss.
        Returns: dict with latency (ms), packet_loss (%), and individual pings
        """
        latencies = []
        successful_pings = 0
        total_pings = 0
        ping_results = []
        
        for server in self.ping_servers:
            server_pings = []
            for _ in range(self.ping_count):
                total_pings += 1
                try:
                    latency = ping3.ping(server, timeout=self.ping_timeout)
                    if latency is not None:
                        latency_ms = latency * 1000  # Convert to milliseconds
                        latencies.append(latency_ms)
                        server_pings.append(latency_ms)
                        successful_pings += 1
                    else:
                        server_pings.append(None)
                except Exception as e:
                    server_pings.append(None)
            
            ping_results.append({
                "server": server,
                "pings": server_pings,
                "avg_latency": statistics.mean([p for p in server_pings if p is not None]) if any(p is not None for p in server_pings) else None
            })
        
        packet_loss = ((total_pings - successful_pings) / total_pings * 100) if total_pings > 0 else 0
        avg_latency = statistics.mean(latencies) if latencies else None
        
        return {
            "latency": round(avg_latency, 2) if avg_latency else None,
            "packet_loss": round(packet_loss, 2),
            "ping_results": ping_results,
            "latencies": latencies
        }
    
    def calculate_jitter(self, latencies: List[float]) -> Optional[float]:
        """
        Calculate jitter (latency variation) from a list of latency values.
        Jitter is the standard deviation of latency measurements.
        """
        if not latencies or len(latencies) < 2:
            return None
        
        # Calculate jitter as standard deviation
        if len(latencies) == 1:
            return 0.0
        
        mean_latency = statistics.mean(latencies)
        variance = sum((x - mean_latency) ** 2 for x in latencies) / len(latencies)
        jitter = variance ** 0.5
        
        return round(jitter, 2)
    
    def get_dns_lookup_time(self, hostname: str = "google.com") -> Optional[float]:
        """
        Measure DNS lookup time for a given hostname.
        Returns: DNS lookup time in milliseconds
        """
        try:
            start_time = time.time()
            socket.gethostbyname(hostname)
            end_time = time.time()
            dns_time = (end_time - start_time) * 1000  # Convert to milliseconds
            return round(dns_time, 2)
        except Exception:
            return None
    
    def get_speed_test(self) -> Dict:
        """
        Run speedtest to measure download and upload speeds.
        Returns: dict with download (Mbps) and upload (Mbps) speeds
        """
        try:
            st = speedtest.Speedtest()
            st.get_best_server()
            
            download_speed = st.download() / 1_000_000  # Convert to Mbps
            upload_speed = st.upload() / 1_000_000  # Convert to Mbps
            
            return {
                "download": round(download_speed, 2),
                "upload": round(upload_speed, 2)
            }
        except Exception as e:
            return {
                "download": None,
                "upload": None,
                "error": str(e)
            }
    
    def get_network_interface_stats(self) -> Dict:
        """
        Get network interface statistics using psutil.
        Returns: dict with bytes sent/received and packets sent/received
        """
        try:
            net_io = psutil.net_io_counters()
            return {
                "bytes_sent": net_io.bytes_sent,
                "bytes_recv": net_io.bytes_recv,
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv,
                "errin": net_io.errin,
                "errout": net_io.errout,
                "dropin": net_io.dropin,
                "dropout": net_io.dropout
            }
        except Exception:
            return {}
    
    def get_network_info(self) -> Dict:
        """
        Get general network information including connection type, IP addresses, etc.
        Returns: dict with network information
        """
        return self.network_info.get_all_info()
    
    def scan_network(self, include_speedtest: bool = False, include_network_info: bool = False) -> Dict:
        """
        Main function that collects all network metrics.
        
        Args:
            include_speedtest: Whether to run speedtest (can be slow, so optional)
            include_network_info: Whether to include general network info (only fetch once)
        
        Returns: dict with all collected metrics
        """
        metrics = {
            "timestamp": time.time(),
            "ping": {},
            "dns": {},
            "speed": {},
            "interface_stats": {}
        }
        
        # Get ping metrics (latency, packet loss)
        ping_metrics = self.get_ping_metrics()
        metrics["ping"] = ping_metrics
        
        # Calculate jitter from ping latencies
        if ping_metrics.get("latencies"):
            jitter = self.calculate_jitter(ping_metrics["latencies"])
            metrics["ping"]["jitter"] = jitter
        
        # Get DNS lookup time
        dns_time = self.get_dns_lookup_time()
        metrics["dns"] = {
            "lookup_time": dns_time
        }
        
        # Get network interface stats
        interface_stats = self.get_network_interface_stats()
        metrics["interface_stats"] = interface_stats
        
        # Optionally run speedtest (can be slow)
        if include_speedtest:
            speed_metrics = self.get_speed_test()
            metrics["speed"] = speed_metrics
        
        # Get general network info (only when requested, as it's relatively static)
        if include_network_info:
            network_info = self.get_network_info()
            metrics["network_info"] = network_info
        
        return metrics

