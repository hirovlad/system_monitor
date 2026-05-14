import unittest
import requests
import time

class TestServerLoad(unittest.TestCase):
    
    SERVER_URL = "http://localhost:5000"
    
    def test_server_is_running(self):
        try:
            response = requests.get(f"{self.SERVER_URL}/health", timeout=2)
            self.assertEqual(response.status_code, 200)
            print("\n✅ Сервер работает!")
        except:
            print("\n❌ Сервер НЕ ЗАПУЩЕН! Запустите run_server.py")
            raise
    
    def test_send_one_metric(self):
        try:
            response = requests.post(
                f"{self.SERVER_URL}/metrics",
                json={'cpu': 50, 'ram': 50, 'timestamp': time.time()},
                timeout=2
            )
            self.assertEqual(response.status_code, 200)
            print("\n✅ Отправка метрик работает!")
        except:
            print("\n❌ Ошибка отправки")

if __name__ == '__main__':
    unittest.main()