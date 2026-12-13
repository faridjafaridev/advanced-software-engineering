from flask import Flask, jsonify, request

from calculator import final_invoice

app = Flask(__name__)


@app.route('/')
def home():
    return jsonify({'message': 'مولفه محاسبه فاکتور فعال است.'})


@app.route('/invoice')
def invoice():
    try:
        price = int(request.args.get('price', 0))
        discount = float(request.args.get('discount', 0))
        tax = float(request.args.get('tax', 9))
        result = final_invoice(price, discount, tax)
        return jsonify(result)
    except ValueError as err:
        return jsonify({'error': str(err)}), 400


if __name__ == '__main__':
    app.run(port=5000)
