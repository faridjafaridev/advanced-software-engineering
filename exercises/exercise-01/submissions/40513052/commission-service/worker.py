from workers import WorkerEntrypoint, Response
from urllib.parse import urlparse, parse_qs
import json

VAT_RATE = 0.10  # مالیات بر ارزش افزوده ۱۰ درصد

TARIFFS_1405 = {
    "sale": {
        "title": "خرید و فروش ملک",
        "sides_label": "خریدار / فروشنده",
        "formula_note": "۰٫۲۵٪ از ارزش معامله برای هر طرف"
    },
    "full_deposit": {
        "title": "رهن کامل",
        "sides_label": "موجر / مستأجر",
        "formula_note": "تبدیل رهن به اجاره (۳٪) ← ۲۵٪ اجاره معادل برای هر طرف"
    },
    "deposit_rent": {
        "title": "رهن و اجاره",
        "sides_label": "موجر / مستأجر",
        "formula_note": "۲۵٪ از (اجاره ماهانه + ۳٪ مبلغ رهن) برای هر طرف"
    },
    "pure_rent": {
        "title": "اجاره صرف",
        "sides_label": "موجر / مستأجر",
        "formula_note": "۲۵٪ از اجاره ماهانه برای هر طرف"
    },
    "renewal": {
        "title": "تمدید اجاره",
        "sides_label": "موجر / مستأجر",
        "formula_note": "۱۰٪ از نرخ کمیسیون اجاره عادی برای هر طرف"
    },
    "partnership": {
        "title": "مشارکت در ساخت",
        "sides_label": "مالک / سازنده",
        "formula_note": "۰٫۲٪ از ارزش قرارداد برای هر طرف (مجموعاً ۰٫۴٪)"
    }
}

def parse_number(raw_value, default=0.0):
    try:
        cleaned = str(raw_value).replace(",", "").strip()
        return max(0.0, float(cleaned)) if cleaned else default
    except ValueError:
        return default

def json_response(data, status=200):
    return Response(
        json.dumps(data, ensure_ascii=False),
        status=status,
        headers={"Content-Type": "application/json; charset=utf-8"}
    )


class CommissionService:
    """سرویس محاسبه کمیسیون املاک ۱۴۰۵ با ۳ متد مجزا"""

    # متد ۱: دریافت اطلاعات تعرفه و قوانین نوع معامله
    def get_rates(self, deal_type):
        if deal_type not in TARIFFS_1405:
            return None
        info = TARIFFS_1405[deal_type]
        return {
            "deal_type": deal_type,
            "title": info["title"],
            "sides_label": info["sides_label"],
            "formula_note": info["formula_note"],
            "vat_percent": int(VAT_RATE * 100)
        }

    # متد ۲: محاسبه اجاره معادل و کمیسیون پایه هر طرف
    def calculate_base_commission(self, deal_type, amount, deposit, rent):
        equiv_rent = 0.0
        base_per_side = 0.0

        if deal_type == "sale":
            base_per_side = amount * 0.0025
        elif deal_type == "full_deposit":
            equiv_rent = deposit * 0.03
            base_per_side = equiv_rent * 0.25
        elif deal_type == "deposit_rent":
            equiv_rent = (deposit * 0.03) + rent
            base_per_side = equiv_rent * 0.25
        elif deal_type == "pure_rent":
            equiv_rent = rent
            base_per_side = rent * 0.25
        elif deal_type == "renewal":
            equiv_rent = (deposit * 0.03) + rent
            base_per_side = (equiv_rent * 0.25) * 0.10
        elif deal_type == "partnership":
            base_per_side = amount * 0.002
        else:
            return None

        return {
            "deal_type": deal_type,
            "equivalent_monthly_rent": int(round(equiv_rent)),
            "base_commission_per_side": int(round(base_per_side))
        }

    # متد ۳: محاسبه مالیات ارزش افزوده و جمع نهایی هر طرف و کل بنگاه
    def calculate_tax_and_totals(self, base_commission):
        base = int(round(base_commission))
        vat_per_side = int(round(base * VAT_RATE))
        total_per_side = base + vat_per_side
        return {
            "base_commission_per_side": base,
            "vat_per_side": vat_per_side,
            "total_per_side": total_per_side,
            "total_both_sides": total_per_side * 2
        }


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        url = urlparse(request.url)
        params = parse_qs(url.query)
        service = CommissionService()

        # صفحه معرفی سرویس و لیست متدهای قابل فراخوانی
        if url.path == "/":
            return json_response({
                "service": "Real Estate Commission SOA Service (1405)",
                "methods": [
                    {"endpoint": "/rates", "method": "get_rates", "params": ["type"]},
                    {"endpoint": "/commission", "method": "calculate_base_commission", "params": ["type", "amount", "deposit", "rent"]},
                    {"endpoint": "/vat", "method": "calculate_tax_and_totals", "params": ["base"]}
                ]
            })

        # اندپوینت متد ۱
        if url.path == "/rates":
            deal_type = params.get("type", ["sale"])[0]
            result = service.get_rates(deal_type)
            if not result:
                return json_response({"error": "نوع معامله نامعتبر است."}, status=400)
            return json_response(result)

        # اندپوینت متد ۲
        if url.path == "/commission":
            deal_type = params.get("type", ["sale"])[0]
            amount = parse_number(params.get("amount", ["0"])[0])
            deposit = parse_number(params.get("deposit", ["0"])[0])
            rent = parse_number(params.get("rent", ["0"])[0])
            result = service.calculate_base_commission(deal_type, amount, deposit, rent)
            if not result:
                return json_response({"error": "نوع معامله نامعتبر است."}, status=400)
            return json_response(result)

        # اندپوینت متد ۳
        if url.path == "/vat":
            base = parse_number(params.get("base", ["0"])[0])
            result = service.calculate_tax_and_totals(base)
            return json_response(result)

        return json_response(
            {"error": "مسیر نامعتبر است. متدهای مجاز: /rates ، /commission ، /vat"},
            status=404
        )
