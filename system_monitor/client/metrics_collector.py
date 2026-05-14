import psutil
import time

class MetricsCollector:
    @staticmethod
    def get_cpu_percent():
        return psutil.cpu_percent(interval=0.5)
    
    @staticmethod
    def get_ram_percent():
        return psutil.virtual_memory().percent
    
    @staticmethod
    def get_all_metrics():
        return {
            'cpu': MetricsCollector.get_cpu_percent(),
            'ram': MetricsCollector.get_ram_percent(),
            'timestamp': time.time()
        }