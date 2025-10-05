#!/usr/bin/env python3
"""
System Health Monitor - Real-time system monitoring with alerts
Author: x0VIER
"""

import platform
import psutil
import datetime
import json
from typing import Dict, List

class SystemHealthMonitor:
    """Monitor system health and generate reports"""
    
    def __init__(self):
        self.thresholds = {
            'cpu_percent': 80,
            'memory_percent': 85,
            'disk_percent': 90
        }
    
    def get_system_info(self) -> Dict:
        """Get basic system information"""
        return {
            'hostname': platform.node(),
            'os': f"{platform.system()} {platform.release()}",
            'architecture': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version()
        }
    
    def get_cpu_info(self) -> Dict:
        """Get CPU usage information"""
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        return {
            'usage_percent': cpu_percent,
            'cores': cpu_count,
            'frequency_mhz': cpu_freq.current if cpu_freq else 0,
            'status': 'CRITICAL' if cpu_percent > self.thresholds['cpu_percent'] else 'OK'
        }
    
    def get_memory_info(self) -> Dict:
        """Get memory usage information"""
        memory = psutil.virtual_memory()
        
        return {
            'total_gb': round(memory.total / (1024**3), 2),
            'available_gb': round(memory.available / (1024**3), 2),
            'used_gb': round(memory.used / (1024**3), 2),
            'percent': memory.percent,
            'status': 'CRITICAL' if memory.percent > self.thresholds['memory_percent'] else 'OK'
        }
    
    def get_disk_info(self) -> List[Dict]:
        """Get disk usage information"""
        disks = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'percent': usage.percent,
                    'status': 'CRITICAL' if usage.percent > self.thresholds['disk_percent'] else 'OK'
                })
            except PermissionError:
                continue
        return disks
    
    def get_network_info(self) -> Dict:
        """Get network interface information"""
        net_io = psutil.net_io_counters()
        
        return {
            'bytes_sent_mb': round(net_io.bytes_sent / (1024**2), 2),
            'bytes_recv_mb': round(net_io.bytes_recv / (1024**2), 2),
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv,
            'errors_in': net_io.errin,
            'errors_out': net_io.errout
        }
    
    def get_process_info(self, top_n=5) -> List[Dict]:
        """Get top processes by CPU usage"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Sort by CPU usage
        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        return processes[:top_n]
    
    def generate_report(self) -> Dict:
        """Generate comprehensive system health report"""
        report = {
            'timestamp': datetime.datetime.now().isoformat(),
            'system': self.get_system_info(),
            'cpu': self.get_cpu_info(),
            'memory': self.get_memory_info(),
            'disks': self.get_disk_info(),
            'network': self.get_network_info(),
            'top_processes': self.get_process_info()
        }
        
        # Determine overall status
        statuses = [
            report['cpu']['status'],
            report['memory']['status'],
            *[disk['status'] for disk in report['disks']]
        ]
        report['overall_status'] = 'CRITICAL' if 'CRITICAL' in statuses else 'OK'
        
        return report
    
    def print_report(self):
        """Print formatted system health report"""
        report = self.generate_report()
        
        print("=" * 60)
        print(f"SYSTEM HEALTH REPORT - {report['timestamp']}")
        print("=" * 60)
        print(f"\nOverall Status: {report['overall_status']}")
        print(f"\nSystem: {report['system']['hostname']} ({report['system']['os']})")
        print(f"\nCPU: {report['cpu']['usage_percent']}% ({report['cpu']['cores']} cores) - {report['cpu']['status']}")
        print(f"Memory: {report['memory']['used_gb']}/{report['memory']['total_gb']} GB ({report['memory']['percent']}%) - {report['memory']['status']}")
        
        print("\nDisk Usage:")
        for disk in report['disks']:
            print(f"  {disk['mountpoint']}: {disk['used_gb']}/{disk['total_gb']} GB ({disk['percent']}%) - {disk['status']}")
        
        print(f"\nNetwork: Sent {report['network']['bytes_sent_mb']} MB, Received {report['network']['bytes_recv_mb']} MB")
        
        print("\nTop Processes:")
        for proc in report['top_processes']:
            print(f"  PID {proc['pid']}: {proc['name']} - CPU: {proc.get('cpu_percent', 0)}%")
        
        print("=" * 60)

def main():
    """Main entry point"""
    monitor = SystemHealthMonitor()
    monitor.print_report()

if __name__ == "__main__":
    main()
