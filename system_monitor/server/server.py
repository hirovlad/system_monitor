from flask import Flask, request, jsonify
from flask_cors import CORS
from .db import init_db, insert_metric, get_metrics, cleanup_old_data
import time
import threading

app = Flask(__name__)
CORS(app)
init_db()

def scheduled_cleanup():
    while True:
        time.sleep(3600)
        deleted = cleanup_old_data(days=7)
        print(f"Очистка БД: удалено {deleted} записей")

cleanup_thread = threading.Thread(target=scheduled_cleanup, daemon=True)
cleanup_thread.start()

@app.route('/metrics', methods=['POST'])
def post_metrics():
    try:
        data = request.get_json()
        if not data or 'cpu' not in data or 'ram' not in data:
            return jsonify({'error': 'Invalid data'}), 400
        timestamp = data.get('timestamp', time.time())
        insert_metric(timestamp, data['cpu'], data['ram'])
        return jsonify({'status': 'success'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/metrics', methods=['GET'])
def get_metrics_range():
    try:
        from_ts = request.args.get('from', type=float)
        to_ts = request.args.get('to', type=float)
        if from_ts is None or to_ts is None:
            return jsonify({'error': 'Need ?from=&to='}), 400
        metrics = get_metrics(from_ts, to_ts)
        return jsonify(metrics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)