"""
Network Information Module
Collects general network information including IP addresses, connection type, gateway, DNS, etc.
"""

import socket
import platform
import urllib.request
import json
import subprocess
from typing import Dict
import psutil


class NetworkInfo:
    """Class for collecting general network information."""
    
    def __init__(self):
        pass
    
    def get_hostname(self) -> str:
        """Get the system hostname."""
        try:
            return socket.gethostname()
        except Exception:
            return "Unknown"
    
    def get_local_ip(self) -> str:
        """Get the local IP address of the primary network interface."""
        try:
            # Connect to a remote address to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "Unknown"
    
    def get_public_ip(self) -> str:
        """Get the public IP address."""
        try:
            response = urllib.request.urlopen("https://api.ipify.org?format=json", timeout=5)
            data = json.loads(response.read().decode())
            return data.get("ip", "Unknown")
        except Exception:
            try:
                # Fallback method
                response = urllib.request.urlopen("https://ifconfig.me/ip", timeout=5)
                return response.read().decode().strip()
            except Exception:
                return "Unknown"
    
    def get_connection_type(self, interfaces: dict) -> str:
        """
        Determine connection type (LAN/WLAN) based on interface names and stats.
        
        Args:
            interfaces: Dictionary of network interfaces from psutil
            
        Returns:
            Connection type string
        """
        connection_type = "Unknown"
        
        for interface_name, addresses in interfaces.items():
            for addr in addresses:
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    # Determine connection type based on interface name
                    interface_lower = interface_name.lower()
                    if any(keyword in interface_lower for keyword in ["wifi", "wlan", "wireless", "802.11"]):
                        return "WLAN (Wireless)"
                    elif any(keyword in interface_lower for keyword in ["ethernet", "eth", "lan", "local"]):
                        if connection_type == "Unknown":
                            connection_type = "LAN (Wired)"
                    elif "bluetooth" in interface_lower:
                        if connection_type == "Unknown":
                            connection_type = "Bluetooth"
        
        # If still unknown, try to infer from interface stats
        if connection_type == "Unknown":
            try:
                net_if_stats = psutil.net_if_stats()
                for interface_name, addresses in interfaces.items():
                    for addr in addresses:
                        if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                            if interface_name in net_if_stats:
                                stats = net_if_stats[interface_name]
                                # Wireless interfaces typically have different speed characteristics
                                if stats.speed > 0 and stats.speed < 100:  # Often wireless is < 100 Mbps
                                    return "WLAN (Wireless)"
                                else:
                                    return "LAN (Wired)"
                            break
            except Exception:
                pass
        
        return connection_type if connection_type != "Unknown" else "LAN (Wired)"
    
    def get_active_interfaces(self, interfaces: dict) -> list:
        """
        Get list of active network interfaces.
        
        Args:
            interfaces: Dictionary of network interfaces from psutil
            
        Returns:
            List of active interface dictionaries
        """
        active_interfaces = []
        
        for interface_name, addresses in interfaces.items():
            for addr in addresses:
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    active_interfaces.append({
                        "name": interface_name,
                        "ip": addr.address,
                        "netmask": addr.netmask
                    })
                    break
        
        return active_interfaces
    
    def get_mac_address(self, interfaces: dict, primary_interface_name: str) -> str:
        """
        Get MAC address of the primary network interface.
        
        Args:
            interfaces: Dictionary of network interfaces from psutil
            primary_interface_name: Name of the primary interface
            
        Returns:
            MAC address string
        """
        try:
            if primary_interface_name in interfaces:
                for addr in interfaces[primary_interface_name]:
                    if addr.family == psutil.AF_LINK:
                        return addr.address
        except Exception:
            pass
        
        return "Unknown"
    
    def get_dns_servers_windows(self) -> list:
        """Get DNS servers on Windows."""
        try:
            result = subprocess.run(["ipconfig", "/all"], capture_output=True, text=True, timeout=5)
            dns_servers = []
            lines = result.stdout.split("\n")
            
            for i, line in enumerate(lines):
                if "DNS Servers" in line or "DNS servers" in line:
                    parts = line.split(":")
                    if len(parts) > 1:
                        dns_ip = parts[1].strip()
                        if dns_ip and dns_ip != "":
                            dns_servers.append(dns_ip)
                    # Check next line for additional DNS servers
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].strip()
                        if next_line and not next_line.startswith(("IPv4", "IPv6", "Subnet", "Default")):
                            if ":" not in next_line and next_line.replace(".", "").replace(":", "").isdigit():
                                dns_servers.append(next_line)
            
            return dns_servers[:2] if dns_servers else ["Unknown"]
        except Exception:
            return ["Unknown"]
    
    def get_dns_servers_unix(self) -> list:
        """Get DNS servers on Linux/Mac."""
        try:
            with open("/etc/resolv.conf", "r") as f:
                dns_servers = []
                for line in f:
                    if line.startswith("nameserver"):
                        dns_ip = line.split()[1]
                        dns_servers.append(dns_ip)
                return dns_servers[:2] if dns_servers else ["8.8.8.8", "1.1.1.1"]
        except Exception:
            return ["8.8.8.8", "1.1.1.1"]
    
    def get_dns_servers(self) -> list:
        """Get DNS servers (platform-specific)."""
        if platform.system() == "Windows":
            return self.get_dns_servers_windows()
        else:
            return self.get_dns_servers_unix()
    
    def get_gateway_windows(self) -> str:
        """Get default gateway on Windows."""
        try:
            result = subprocess.run(["ipconfig"], capture_output=True, text=True, timeout=5)
            for line in result.stdout.split("\n"):
                if "Default Gateway" in line:
                    parts = line.split(":")
                    if len(parts) > 1:
                        return parts[1].strip()
        except Exception:
            pass
        
        return "Unknown"
    
    def get_gateway_unix(self) -> str:
        """Get default gateway on Linux/Mac."""
        try:
            result = subprocess.run(["route", "-n", "get", "default"], capture_output=True, text=True, timeout=5)
            for line in result.stdout.split("\n"):
                if "gateway:" in line.lower():
                    return line.split(":")[1].strip()
        except Exception:
            pass
        
        return "Unknown"
    
    def get_gateway(self) -> str:
        """Get default gateway (platform-specific)."""
        if platform.system() == "Windows":
            return self.get_gateway_windows()
        else:
            return self.get_gateway_unix()
    
    def get_all_info(self) -> Dict:
        """
        Get all network information.
        
        Returns:
            Dictionary containing all network information
        """
        info = {}
        
        # Get basic info
        info["hostname"] = self.get_hostname()
        info["local_ip"] = self.get_local_ip()
        info["public_ip"] = self.get_public_ip()
        
        # Get interface information
        try:
            interfaces = psutil.net_if_addrs()
            active_interfaces = self.get_active_interfaces(interfaces)
            connection_type = self.get_connection_type(interfaces)
            
            info["connection_type"] = connection_type
            info["interfaces"] = active_interfaces
            
            # Get MAC address of primary interface
            if active_interfaces:
                primary_interface_name = active_interfaces[0]["name"]
                info["mac_address"] = self.get_mac_address(interfaces, primary_interface_name)
            else:
                info["mac_address"] = "Unknown"
                
        except Exception:
            info["connection_type"] = "Unknown"
            info["interfaces"] = []
            info["mac_address"] = "Unknown"
        
        # Get DNS servers and gateway
        info["dns_servers"] = self.get_dns_servers()
        info["gateway"] = self.get_gateway()
        
        return info

