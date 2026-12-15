from workers import WorkerEntrypoint, Response
from urllib.parse import urlparse, parse_qs, urlencode
import json

VALID_TYPES = {
    "sale": "خرید و فروش ملک",
    "full_deposit": "رهن کامل",
    "deposit_rent": "رهن و اجاره",
    "pure_rent": "اجاره صرف",
    "renewal": "تمدید اجاره",
    "partnership": "مشارکت در ساخت",
}

def clean_digits(raw_list, default):
    if not raw_list:
        return default
    cleaned = "".join(ch for ch in str(raw_list[0]) if ch.isdigit())
    return cleaned if cleaned else "0"

def format_commas(num_str):
    try:
        return f"{int(num_str):,}"
    except ValueError:
        return "0"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>محاسبه کمیسیون املاک ۱۴۰۵ (SOA)</title>
    <script>
        (function () {
            const saved = localStorage.getItem("amlak-theme") || "dark";
            document.documentElement.setAttribute("data-theme", saved);
        })();
    </script>
    <style>
        :root {
            --bg: radial-gradient(circle at top, #1e293b 0%, #0f172a 100%);
            --card-bg: rgba(30, 41, 59, 0.84);
            --card-border: rgba(255, 255, 255, 0.1);
            --card-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --text-soft: #cbd5e1;
            --accent: #38bdf8;
            --btn-bg: #0284c7;
            --btn-hover: #0369a1;
            --input-bg: #0f172a;
            --input-border: #334155;
            --divider: #334155;
            --highlight-bg: rgba(74, 222, 128, 0.1);
            --highlight-border: rgba(74, 222, 128, 0.35);
            --highlight-title: #86efac;
            --highlight-val: #4ade80;
            --trace-bg: rgba(15, 23, 42, 0.65);
            --words-color: #7dd3fc;
            --toggle-bg: rgba(255, 255, 255, 0.08);
            --toggle-hover: rgba(255, 255, 255, 0.16);
        }

        [data-theme="light"] {
            --bg: linear-gradient(135deg, #e0f2fe 0%, #f1f5f9 100%);
            --card-bg: rgba(255, 255, 255, 0.88);
            --card-border: rgba(15, 23, 42, 0.09);
            --card-shadow: 0 16px 40px rgba(15, 23, 42, 0.1);
            --text: #0f172a;
            --text-muted: #64748b;
            --text-soft: #334155;
            --accent: #0284c7;
            --btn-bg: #0284c7;
            --btn-hover: #0369a1;
            --input-bg: #ffffff;
            --input-border: #cbd5e1;
            --divider: #e2e8f0;
            --highlight-bg: rgba(22, 163, 74, 0.09);
            --highlight-border: rgba(22, 163, 74, 0.32);
            --highlight-title: #166534;
            --highlight-val: #15803d;
            --trace-bg: #f8fafc;
            --words-color: #0369a1;
            --toggle-bg: rgba(15, 23, 42, 0.06);
            --toggle-hover: rgba(15, 23, 42, 0.12);
        }

        * { box-sizing: border-box; }

        body {
            font-family: Tahoma, system-ui, sans-serif;
            background: var(--bg);
            color: var(--text);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px 16px;
            transition: background 0.25s ease, color 0.25s ease;
        }

        .card {
            background: var(--card-bg);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 24px;
            width: 100%;
            max-width: 460px;
            box-shadow: var(--card-shadow);
            transition: background 0.25s ease, border-color 0.25s ease;
        }

        .header-bar {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 12px;
            margin-bottom: 14px;
        }

        h2 {
            margin: 0 0 6px 0;
            font-size: 17px;
            color: var(--accent);
        }

        .subtitle {
            font-size: 12px;
            color: var(--text-muted);
        }

        .theme-btn {
            width: auto;
            margin: 0;
            padding: 7px 12px;
            border-radius: 10px;
            border: 1px solid var(--card-border);
            background: var(--toggle-bg);
            color: var(--text);
            font-size: 12px;
            font-weight: normal;
            cursor: pointer;
            white-space: nowrap;
            transition: background 0.2s ease;
        }

        .theme-btn:hover {
            background: var(--toggle-hover);
        }

        label {
            display: block;
            margin-top: 14px;
            font-size: 13px;
            color: var(--text-soft);
        }

        input, select {
            width: 100%;
            padding: 11px 12px;
            margin-top: 6px;
            border-radius: 10px;
            border: 1px solid var(--input-border);
            background: var(--input-bg);
            color: var(--text);
            font-family: inherit;
            font-size: 14px;
            transition: border-color 0.2s ease, background 0.25s ease;
        }

        input:focus, select:focus {
            outline: none;
            border-color: var(--accent);
        }

        input.money-input {
            direction: ltr;
            text-align: left;
            font-variant-numeric: tabular-nums;
            letter-spacing: 0.5px;
        }

        .words-hint {
            margin-top: 5px;
            min-height: 18px;
            font-size: 11.5px;
            color: var(--words-color);
            line-height: 1.5;
        }

        .submit-btn {
            width: 100%;
            padding: 11px;
            margin-top: 18px;
            border-radius: 10px;
            border: none;
            background: var(--btn-bg);
            color: #ffffff;
            font-family: inherit;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
            transition: background 0.2s ease;
        }

        .submit-btn:hover {
            background: var(--btn-hover);
        }

        .result {
            margin-top: 20px;
            padding-top: 16px;
            border-top: 1px dashed var(--divider);
        }

        .row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 10px;
            font-size: 13px;
            color: var(--text-soft);
        }

        .highlight {
            background: var(--highlight-bg);
            border: 1px solid var(--highlight-border);
            border-radius: 12px;
            padding: 13px 14px;
            margin-top: 12px;
        }

        .highlight .title {
            font-size: 12px;
            color: var(--highlight-title);
        }

        .highlight .val {
            font-size: 20px;
            font-weight: bold;
            color: var(--highlight-val);
            margin-top: 4px;
        }

        .highlight .val-words {
            font-size: 11.5px;
            color: var(--highlight-title);
            margin-top: 4px;
            opacity: 0.9;
        }

        .note {
            font-size: 11.5px;
            color: var(--text-muted);
            margin-top: 12px;
            line-height: 1.6;
        }

        .soa-trace {
            margin-top: 14px;
            padding: 10px 12px;
            background: var(--trace-bg);
            border: 1px solid var(--input-border);
            border-radius: 10px;
            font-size: 11px;
            color: var(--text-muted);
        }

        .soa-trace .trace-title {
            color: var(--accent);
            font-weight: bold;
            margin-bottom: 6px;
        }

        .soa-trace code {
            direction: ltr;
            text-align: left;
            display: block;
            color: var(--text-soft);
            margin-top: 4px;
            font-family: monospace;
        }

        .footer {
            margin-top: 18px;
            padding-top: 14px;
            border-top: 1px solid var(--divider);
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .github-link {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            color: var(--text-muted);
            text-decoration: none;
            font-size: 12px;
            padding: 6px 12px;
            border-radius: 8px;
            transition: color 0.2s ease, background 0.2s ease;
        }

        .github-link:hover {
            color: var(--accent);
            background: var(--toggle-bg);
        }

        .github-link svg {
            width: 16px;
            height: 16px;
            fill: currentColor;
        }
    </style>
</head>
<body>
    <div class="card">
        <div class="header-bar">
            <div>
                <h2> محاسبه کمیسیون مشاور املاک ۱۴۰۵</h2>
                <div class="subtitle">معماری سرویس‌گرا (فراخوانی ۳ متد مجزا از سرویس)</div>
            </div>
            <button type="button" id="theme-toggle" class="theme-btn" onclick="toggleTheme()"></button>
        </div>

        <form id="calc-form" method="GET">
            <label for="deal_type">نوع معامله:</label>
            <select id="deal_type" name="type" onchange="toggleFields()">
                __DEAL_OPTIONS__
            </select>

            <div id="field-amount">
                <label for="input-amount">مبلغ کل معامله / ارزش قرارداد (تومان):</label>
                <input id="input-amount" class="money-input" type="text" inputmode="numeric" autocomplete="off" name="amount" value="__AMOUNT__">
                <div class="words-hint" id="words-amount"></div>
            </div>

            <div id="field-deposit">
                <label for="input-deposit">مبلغ رهن / ودیعه (تومان):</label>
                <input id="input-deposit" class="money-input" type="text" inputmode="numeric" autocomplete="off" name="deposit" value="__DEPOSIT__">
                <div class="words-hint" id="words-deposit"></div>
            </div>

            <div id="field-rent">
                <label for="input-rent">مبلغ اجاره ماهانه (تومان):</label>
                <input id="input-rent" class="money-input" type="text" inputmode="numeric" autocomplete="off" name="rent" value="__RENT__">
                <div class="words-hint" id="words-rent"></div>
            </div>

            <button class="submit-btn" type="submit">محاسبه کمیسیون</button>
        </form>

        <div class="result">
            __EQUIV_ROW__
            <div class="row">
                <span>کمیسیون پایه هر طرف (__SIDES_LABEL__):</span>
                <strong>__BASE_COMMISSION__ تومان</strong>
            </div>
            <div class="row">
                <span>مالیات ارزش افزوده هر طرف (__VAT_PERCENT__٪):</span>
                <strong>__VAT_PER_SIDE__ تومان</strong>
            </div>

            <div class="highlight">
                <div class="title">سهم نهایی هر طرف (با مالیات):</div>
                <div class="val">__TOTAL_PER_SIDE__ تومان</div>
                <div class="val-words" id="total-per-side-words" data-raw="__TOTAL_PER_SIDE_RAW__"></div>
            </div>

            <div class="row" style="margin-top: 12px;">
                <span>مجموع دریافتی بنگاه از دو طرف:</span>
                <strong style="color: var(--accent);">__TOTAL_BOTH_SIDES__ تومان</strong>
            </div>

            <div class="note"> فرمول اعمال‌شده توسط سرویس: __FORMULA_NOTE__</div>

            <div class="soa-trace">
                <div class="trace-title">متدهای فراخوانی‌شده از سرویس (COMMISSION_SERVICE):</div>
                <code>1. GET /rates → __RATES_STATUS__ OK</code>
                <code>2. GET /commission → __COMM_STATUS__ OK</code>
                <code>3. GET /vat → __VAT_STATUS__ OK</code>
            </div>
        </div>

        <div class="footer">
            <a class="github-link" href="https://github.com/MOEINFHW/" target="_blank" rel="noopener noreferrer">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.57.1.78-.25.78-.55 0-.27-.01-1.17-.02-2.12-3.2.69-3.88-1.36-3.88-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.74.4-1.25.73-1.54-2.55-.29-5.23-1.28-5.23-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.04 0 0 .96-.31 3.15 1.18a10.9 10.9 0 0 1 5.74 0c2.19-1.49 3.15-1.18 3.15-1.18.62 1.58.23 2.75.11 3.04.73.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.39-5.25 5.67.41.36.78 1.06.78 2.14 0 1.55-.01 2.8-.01 3.18 0 .31.21.66.79.55A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/>
                </svg>
                <span>سورس پروژه در گیت‌هاب (MOEINFHW)</span>
            </a>
        </div>
    </div>

    <script>
        function updateThemeButton() {
            const theme = document.documentElement.getAttribute("data-theme") || "dark";
            const btn = document.getElementById("theme-toggle");
            btn.textContent = theme === "dark" ? "☀️ حالت روشن" : "🌙 حالت تاریک";
        }

        function toggleTheme() {
            const current = document.documentElement.getAttribute("data-theme") || "dark";
            const next = current === "dark" ? "light" : "dark";
            document.documentElement.setAttribute("data-theme", next);
            localStorage.setItem("amlak-theme", next);
            updateThemeButton();
        }

        function toEnglishDigits(str) {
            return str
                .replace(/[۰-۹]/g, (d) => "۰۱۲۳۴۵۶۷۸۹".indexOf(d))
                .replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d));
        }

        function threeDigitToWords(num) {
            const ones = ["", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه"];
            const teens = ["ده", "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده", "نوزده"];
            const tens = ["", "", "بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود"];
            const hundreds = ["", "یکصد", "دویست", "سیصد", "چهارصد", "پانصد", "ششصد", "هفتصد", "هشتصد", "نهصد"];

            const parts = [];
            const h = Math.floor(num / 100);
            const rem = num % 100;

            if (h > 0) parts.push(hundreds[h]);
            if (rem >= 10 && rem <= 19) {
                parts.push(teens[rem - 10]);
            } else {
                const t = Math.floor(rem / 10);
                const o = rem % 10;
                if (t > 0) parts.push(tens[t]);
                if (o > 0) parts.push(ones[o]);
            }
            return parts.join(" و ");
        }

        function numberToPersianWords(digitsStr) {
            if (!digitsStr) return "";
            let clean = digitsStr.replace(/^0+/, "");
            if (!clean) return "صفر تومان";
            if (clean.length > 15) return "مبلغ بیش از حد مجاز";

            const scales = ["", "هزار", "میلیون", "میلیارد", "تریلیون"];
            const groups = [];
            while (clean.length > 0) {
                groups.push(parseInt(clean.slice(-3), 10));
                clean = clean.slice(0, -3);
            }

            const parts = [];
            for (let i = groups.length - 1; i >= 0; i--) {
                if (groups[i] > 0) {
                    const words = threeDigitToWords(groups[i]);
                    parts.push(scales[i] ? words + " " + scales[i] : words);
                }
            }
            return parts.join(" و ") + " تومان";
        }

        function formatMoneyInput(inputEl) {
            const raw = toEnglishDigits(inputEl.value).replace(/[^0-9]/g, "");
            inputEl.value = raw ? raw.replace(/\B(?=(\d{3})+(?!\d))/g, ",") : "";
            const hint = document.getElementById("words-" + inputEl.name);
            if (hint) {
                hint.textContent = raw ? numberToPersianWords(raw) : "";
            }
        }

        function toggleFields() {
            const t = document.getElementById("deal_type").value;
            document.getElementById("field-amount").style.display = (t === "sale" || t === "partnership") ? "block" : "none";
            document.getElementById("field-deposit").style.display = (t === "full_deposit" || t === "deposit_rent" || t === "renewal") ? "block" : "none";
            document.getElementById("field-rent").style.display = (t === "deposit_rent" || t === "pure_rent" || t === "renewal") ? "block" : "none";
        }

        document.querySelectorAll(".money-input").forEach((el) => {
            el.addEventListener("input", () => formatMoneyInput(el));
            formatMoneyInput(el);
        });

        document.getElementById("calc-form").addEventListener("submit", () => {
            document.querySelectorAll(".money-input").forEach((el) => {
                el.value = toEnglishDigits(el.value).replace(/[^0-9]/g, "") || "0";
            });
        });

        const totalWordsEl = document.getElementById("total-per-side-words");
        if (totalWordsEl) {
            totalWordsEl.textContent = numberToPersianWords(totalWordsEl.dataset.raw || "0");
        }

        updateThemeButton();
        toggleFields();
    </script>
</body>
</html>
"""


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        url = urlparse(request.url)
        params = parse_qs(url.query)

        deal_type = params.get("type", ["sale"])[0]
        if deal_type not in VALID_TYPES:
            deal_type = "sale"

        amount = clean_digits(params.get("amount"), "5000000000")
        deposit = clean_digits(params.get("deposit"), "500000000")
        rent = clean_digits(params.get("rent"), "15000000")

        # ۱. فراخوانی متد اول سرویس: دریافت تعرفه و قوانین
        rates_query = urlencode({"type": deal_type})
        rates_res = await self.env.COMMISSION_SERVICE.fetch(f"http://internal/rates?{rates_query}")
        rates_data = json.loads(await rates_res.text())

        # ۲. فراخوانی متد دوم سرویس: محاسبه کمیسیون پایه و اجاره معادل
        comm_query = urlencode({
            "type": deal_type,
            "amount": amount,
            "deposit": deposit,
            "rent": rent
        })
        comm_res = await self.env.COMMISSION_SERVICE.fetch(f"http://internal/commission?{comm_query}")
        comm_data = json.loads(await comm_res.text())

        # ۳. فراخوانی متد سوم سرویس: محاسبه مالیات و جمع نهایی
        vat_query = urlencode({"base": comm_data["base_commission_per_side"]})
        vat_res = await self.env.COMMISSION_SERVICE.fetch(f"http://internal/vat?{vat_query}")
        vat_data = json.loads(await vat_res.text())

        deal_options = "\n".join(
            f'<option value="{k}" {"selected" if deal_type == k else ""}>{label}</option>'
            for k, label in VALID_TYPES.items()
        )

        equiv_row = ""
        if comm_data.get("equivalent_monthly_rent", 0) > 0:
            equiv_row = (
                '<div class="row">'
                '<span>اجاره معادل یک ماه:</span>'
                f'<strong>{comm_data["equivalent_monthly_rent"]:,} تومان</strong>'
                '</div>'
            )

        replacements = {
            "__DEAL_OPTIONS__": deal_options,
            "__AMOUNT__": format_commas(amount),
            "__DEPOSIT__": format_commas(deposit),
            "__RENT__": format_commas(rent),
            "__EQUIV_ROW__": equiv_row,
            "__SIDES_LABEL__": str(rates_data["sides_label"]),
            "__BASE_COMMISSION__": f'{comm_data["base_commission_per_side"]:,}',
            "__VAT_PERCENT__": str(rates_data["vat_percent"]),
            "__VAT_PER_SIDE__": f'{vat_data["vat_per_side"]:,}',
            "__TOTAL_PER_SIDE__": f'{vat_data["total_per_side"]:,}',
            "__TOTAL_PER_SIDE_RAW__": str(vat_data["total_per_side"]),
            "__TOTAL_BOTH_SIDES__": f'{vat_data["total_both_sides"]:,}',
            "__FORMULA_NOTE__": str(rates_data["formula_note"]),
            "__RATES_STATUS__": str(rates_res.status),
            "__COMM_STATUS__": str(comm_res.status),
            "__VAT_STATUS__": str(vat_res.status),
        }

        html = HTML_TEMPLATE
        for key, value in replacements.items():
            html = html.replace(key, value)

        return Response(html, headers={"Content-Type": "text/html; charset=utf-8"})
