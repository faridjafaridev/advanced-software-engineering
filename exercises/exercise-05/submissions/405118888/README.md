نام و نام خانوادگی: یلدا شعبانی

شماره‌ی دانشجویی: 405118888

زبان برنامه‌نویسی و نسخه: Python 3.13 (FastAPI), JavaScript (Node.js 22)

روش اجرای برنامه: در بخش Run توضیح داده شده است.

# Trip expenses

Friends on a trip write down who paid for what, and the program tells them who should pay whom. It has two services in different languages:

| Service | Language | Port | Job |
|---|---|---|---|
| Expense service | Python | 8501 | keeps the people and expenses, shows the web page |
| Settlement service | JavaScript | 8502 | works out the balances and the payments |

```text
browser  -->  expense service (Python)  -- POST /settle, JSON -->  settlement service (JavaScript)
```

The settlement service stores nothing and knows nothing about the web page, so another program could use it too. If it is stopped, people and expenses can still be added, and the page says that the settlement service is not available.

## Run

Needs Python and Node.js. Open two terminals in this folder.

```bash
node settlement_service/server.js
```

```bash
python -m pip install -r expense_service/requirements.txt
python expense_service/app.py
```

Then open http://127.0.0.1:8501

Tests, from the `settlement_service` folder: `node --test`

Expenses are kept in memory, so they are gone after a restart.

The receipt font, paper texture and icon on the page are open source. `expense_service/static/CREDITS.md` lists where they come from.
