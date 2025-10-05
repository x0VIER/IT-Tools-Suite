#!/usr/bin/env python3
"""
Network Diagnostics Toolkit - Advanced network troubleshooting
Author: x0VIER
"""

import socket
import subprocess
import platform
import re
from typing import Dict, List, Optional

class NetworkDiagnostics:
    """Comprehensive network diagnostics toolkit"""
    
    def __init__(self):
        self.os_type = platform.system()
    
    def check_connectivity(self, host: str = "8.8.8.8", port: int = 53, timeout: int = 3) -> Dict:
        """Check network connectivity to a host"""
        try:
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
            return {'status': 'SUCCESS', 'host': host, 'port': port, 'message': 'Connection successful'}
        except socket.error as e:
            return {'status': 'FAILED', 'host': host, 'port': port, 'message': str(e)}
    
    def ping_host(self, host: str, count: int = 4) -> Dict:
        """Ping a host and return results"""
        param = '-n' if self.os_type == 'Windows' else '-c'
        command = ['ping', param, str(count), host]
        
        try:
            output = subprocess.check_output(command, stderr=subprocess.STDOUT, universal_newlines=True, timeout=10)
            
            # Parse ping statistics
            if self.os_type == 'Windows':
                loss_match = re.search(r'(\d+)% loss', output)
                time_match = re.search(r'Average = (\d+)ms', output)
            else:
                loss_match = re.search(r'(\d+)% packet loss', output)
                time_match = re.search(r'avg = ([\d.]+)', output)
            
            packet_loss = int(loss_match.group(1)) if loss_match else 100
            avg_time = float(time_match.group(1)) if time_match else 0
            
            return {
                'status': 'SUCCESS' if packet_loss < 100 else 'FAILED',
                'host': host,
                'packet_loss_percent': packet_loss,
                'avg_response_ms': avg_time,
                'output': output
            }
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            return {
                'status': 'FAILED',
                'host': host,
                'message': 'Ping failed or timed out'
            }
    
    def dns_lookup(self, hostname: str) -> Dict:
        """Perform DNS lookup"""
        try:
            ip_address = socket.gethostbyname(hostname)
            return {
                'status': 'SUCCESS',
                'hostname': hostname,
                'ip_address': ip_address
            }
        except socket.gaierror as e:
            return {
                'status': 'FAILED',
                'hostname': hostname,
                'message': f'DNS lookup failed: {str(e)}'
            }
    
    def reverse_dns_lookup(self, ip_address: str) -> Dict:
        """Perform reverse DNS lookup"""
        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
            return {
                'status': 'SUCCESS',
                'ip_address': ip_address,
                'hostname': hostname
            }
        except socket.herror as e:
            return {
                'status': 'FAILED',
                'ip_address': ip_address,
                'message': f'Reverse DNS lookup failed: {str(e)}'
            }
    
    def get_local_ip(self) -> Dict:
        """Get local IP address"""
        try:
            # Connect to external host to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            hostname = socket.gethostname()
            
            return {
                'status': 'SUCCESS',
                'hostname': hostname,
                'local_ip': local_ip
            }
        except Exception as e:
            return {
                'status': 'FAILED',
                'message': f'Could not determine local IP: {str(e)}'
            }
    
    def port_scan(self, host: str, ports: List[int]) -> Dict:
        """Scan specific ports on a host"""
        open_ports = []
        closed_ports = []
        
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((host, port))
                sock.close()
                
                if result == 0:
                    open_ports.append(port)
                else:
                    closed_ports.append(port)
            except:
                closed_ports.append(port)
        
        return {
            'host': host,
            'open_ports': open_ports,
            'closed_ports': closed_ports,
            'total_scanned': len(ports)
        }
    
    def run_full_diagnostics(self, target_host: str = "google.com") -> Dict:
        """Run comprehensive network diagnostics"""
        print(f"\n{'='*60}")
        print(f"NETWORK DIAGNOSTICS REPORT")
        print(f"{'='*60}\n")
        
        # Local network info
        print("Local Network Information:")
        local_info = self.get_local_ip()
        if local_info['status'] == 'SUCCESS':
            print(f"  Hostname: {local_info['hostname']}")
            print(f"  Local IP: {local_info['local_ip']}")
        
        # DNS lookup
        print(f"\nDNS Lookup for {target_host}:")
        dns_result = self.dns_lookup(target_host)
        if dns_result['status'] == 'SUCCESS':
            print(f"  IP Address: {dns_result['ip_address']}")
        else:
            print(f"  Failed: {dns_result.get('message', 'Unknown error')}")
        
        # Connectivity test
        print(f"\nConnectivity Test:")
        conn_result = self.check_connectivity()
        print(f"  Status: {conn_result['status']}")
        print(f"  Message: {conn_result['message']}")
        
        # Ping test
        print(f"\nPing Test to {target_host}:")
        ping_result = self.ping_host(target_host)
        if ping_result['status'] == 'SUCCESS':
            print(f"  Packet Loss: {ping_result['packet_loss_percent']}%")
            print(f"  Avg Response Time: {ping_result['avg_response_ms']} ms")
        else:
            print(f"  Failed: {ping_result.get('message', 'Unknown error')}")
        
        # Common ports scan
        print(f"\nPort Scan (Common Ports):")
        common_ports = [80, 443, 22, 21, 25, 3389]
        if dns_result['status'] == 'SUCCESS':
            port_result = self.port_scan(dns_result['ip_address'], common_ports)
            print(f"  Open Ports: {port_result['open_ports']}")
        
        print(f"\n{'='*60}\n")
        
        return {
            'local_info': local_info,
            'dns_lookup': dns_result,
            'connectivity': conn_result,
            'ping': ping_result
        }

def main():
    """Main entry point"""
    diagnostics = NetworkDiagnostics()
    diagnostics.run_full_diagnostics()

if __name__ == "__main__":
    main()
