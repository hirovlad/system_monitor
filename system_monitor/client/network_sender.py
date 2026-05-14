import requests
import time

class NetworkSender:
    def __init__(self, server_url="http://localhost:5000"):
        self.server_url = server_url.rstrip('/')
        self.metrics_endpoint = f"{self.server_url}/metrics"
        self.connected = True
        self.last_success = time.time()
    
    def send_metrics(self, cpu, ram, timestamp=None):
        if timestamp is None:
            timestamp = time.time()
        data = {"cpu": float(cpu), "ram": float(ram), "timestamp": timestamp}
        try:
            response = requests.post(self.metrics_endpoint, json=data, timeout=2)
            if response.status_code == 200:
                self.connected = True
                self.last_success = time.time()
                return True
            else:
                self.connected = False
                return False
        except:
            self.connected = False
            return False
    
    def is_connected(self):
        if not self.connected and (time.time() - self.last_success) > 5:
            return False
        return self.connected
    
    def set_server_url(self, url):
        self.server_url = url.rstrip('/')
        self.metrics_endpoint = f"{self.server_url}/metrics"