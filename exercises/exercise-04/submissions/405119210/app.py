from flask import Flask, jsonify, request
import pythoncom
import win32com.client

app = Flask(__name__)


@app.route('/')
def home():
    return jsonify({'message': 'سرویس فلسک متصل به مولفه استاندارد COM فعال است.'})


@app.route('/calc')
def calc():
    op = request.args.get('op', 'add')
    a = float(request.args.get('a', 0))
    b = float(request.args.get('b', 0))

    pythoncom.CoInitialize()
    try:
        com_obj = win32com.client.Dispatch('Student.CalculatorCOM')
        if op == 'add':
            result = com_obj.Add(a, b)
        elif op == 'mul':
            result = com_obj.Multiply(a, b)
        elif op == 'discount':
            result = com_obj.ApplyDiscount(a, b)
            if result == -1:
                return jsonify({'error': 'مقادیر ورودی معتبر نیست.'}), 400
        else:
            return jsonify({'error': 'عملیات پشتیبانی نمی‌شود.'}), 400
        return jsonify({'op': op, 'a': a, 'b': b, 'result': result})
    finally:
        pythoncom.CoUninitialize()


if __name__ == '__main__':
    app.run(port=5000)
