const http = require('http');
const url = require('url');

const RATE = 70000;

const server = http.createServer((req, res) => {
    const parsed = url.parse(req.url, true);
    res.setHeader('Content-Type', 'application/json; charset=utf-8');

    if (parsed.pathname === '/') {
        res.writeHead(200);
        res.end(JSON.stringify({ message: 'سرویس تبدیل ارز (Node.js) فعال است.' }));
        return;
    }

    if (parsed.pathname === '/convert') {
        const usd = Number(parsed.query.usd);
        if (Number.isNaN(usd) || usd < 0) {
            res.writeHead(400);
            res.end(JSON.stringify({ error: 'مقدار دلار معتبر نیست.' }));
            return;
        }
        res.writeHead(200);
        res.end(JSON.stringify({ usd: usd, rate: RATE, toman: Math.round(usd * RATE) }));
        return;
    }

    res.writeHead(404);
    res.end(JSON.stringify({ error: 'مسیر پیدا نشد.' }));
});

server.listen(5001, '127.0.0.1', () => {
    console.log('Currency service running on http://127.0.0.1:5001');
});
