from server.server import app

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 ЗАПУСК СЕРВЕРА МОНИТОРИНГА")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)