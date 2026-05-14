from client.gui import SystemMonitorGUI

if __name__ == '__main__':
    print("=" * 60)
    print("🖥️ ЗАПУСК КЛИЕНТА МОНИТОРИНГА")
    print("=" * 60)
    app = SystemMonitorGUI(server_url="http://localhost:5000")
    app.run()