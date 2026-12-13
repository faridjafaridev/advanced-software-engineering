from flask import Flask, jsonify, request
import requests

app = Flask(__name__)
CURRENCY_SERVICE_URL = 'http://127.0.0.1:5001'


@app.route('/')
def home():
    return jsonify({'message': 'سرویس سفارش (Python Flask) فعال است.'})


@app.route('/order')
def create_order():
    product = request.args.get('product', '').strip()
    usd = request.args.get('usd', '')
    if not product or not usd:
        return jsonify({'error': 'نام محصول و مبلغ دلاری الزامی است.'}), 400

    try:
        resp = requests.get(f'{CURRENCY_SERVICE_URL}/convert', params={'usd': usd}, timeout=5)
    except requests.RequestException:
        return jsonify({'error': 'ارتباط با سرویس تبدیل ارز برقرار نشد.'}), 502

    data = resp.json()
    if resp.status_code != 200:
        return jsonify(data), resp.status_code

    return jsonify({
        'product': product,
        'usd': data['usd'],
        'rate': data['rate'],
        'total_toman': data['toman'],
    })


if __name__ == '__main__':
    app.run(port=5000)
