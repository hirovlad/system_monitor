import unittest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from client.metrics_collector import MetricsCollector

class TestMetricsCollector(unittest.TestCase):
    
    def test_cpu_percent_range(self):
        cpu = MetricsCollector.get_cpu_percent()
        print(f"\nCPU загрузка: {cpu}%")
        self.assertGreaterEqual(cpu, 0)
        self.assertLessEqual(cpu, 100)
    
    def test_ram_percent_range(self):
        ram = MetricsCollector.get_ram_percent()
        print(f"\nRAM загрузка: {ram}%")
        self.assertGreaterEqual(ram, 0)
        self.assertLessEqual(ram, 100)
    
    def test_cpu_returns_number(self):
        cpu = MetricsCollector.get_cpu_percent()
        self.assertIsInstance(cpu, (int, float))
    
    def test_ram_returns_number(self):
        ram = MetricsCollector.get_ram_percent()
        self.assertIsInstance(ram, (int, float))

if __name__ == '__main__':
    unittest.main()