

import json
import re
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8000

# اگر True شود، جلوی هر سؤال شماره (۱ : ۲ : ...) نمایش داده می‌شود.
SHOW_NUMBERS = False

DISCLAIMER = (
    "این اطلاعات عمومی است و جایگزین تشخیص یا توصیه‌ی پزشک نیست. "
    "برای توصیه‌ای متناسب با شرایط خودتان با پزشک یا داروساز صحبت کنید."
)

EMERGENCY = "با اورژانس تماس بگیرید (در ایران ۱۱۵) یا همین الان به نزدیک‌ترین مرکز اورژانس بروید."

YES_NO = [{"value": "yes", "label": "بله"}, {"value": "no", "label": "خیر"}]

AGE_GROUPS = [
    {"value": "child", "label": "نوزاد و کودک (تا ۱۲ سال)"},
    {"value": "teen", "label": "نوجوان (۱۳ تا ۱۷ سال)"},
    {"value": "adult", "label": "بزرگسال (۱۸ سال و بالاتر)"},
]
AGE_GROUP_LABEL = {o["value"]: o["label"] for o in AGE_GROUPS}

# همه‌ی نشانه‌های هشدار در یک سؤال تیک‌دار. «هیچ‌کدام» با بقیه هم‌زمان انتخاب نمی‌شود.
RED_FLAG_OPTIONS = [
    {"value": "rf_chest", "label": "درد قفسه‌ی سینه"},
    {"value": "rf_breath", "label": "مشکل در نفس کشیدن"},
    {"value": "rf_faint", "label": "گیجی یا حالت از حال رفتن"},
    {"value": "rf_allergy", "label": "واکنش آلرژیک شدید (تورم صورت یا گلو)"},
    {"value": "rf_bleed", "label": "استفراغ خونی یا مدفوع خونی"},
    {"value": "rf_neck", "label": "گردن‌درد شدید همراه با تب"},
    {"value": "rf_weak", "label": "ضعف ناگهانی در دست، پا یا صورت"},
    {"value": "rf_speech", "label": "اختلال ناگهانی در حرف زدن"},
    {"value": "rf_selfharm", "label": "فکر آسیب زدن به خود"},
    {"value": "none", "label": "هیچ‌کدام از این موارد"},
]

# فهرست کامل علائم برای تیک‌زدن. (کلید، عنوان، گروه، دسته‌ی توصیه)
# گروه‌های هم‌نام باید پشت سر هم بیایند.
SYMPTOMS = [
    ("fever", "تب", "علائم عمومی", "fever"),
    ("chills", "لرز", "علائم عمومی", "fever"),
    ("fatigue", "ضعف و خستگی", "علائم عمومی", "general"),
    ("appetite", "بی‌اشتهایی", "علائم عمومی", "general"),
    ("dizzy", "سرگیجه‌ی خفیف", "علائم عمومی", "general"),
    ("headache", "سردرد", "سر، گوش، چشم و گلو", "headache"),
    ("sore_throat", "گلودرد", "سر، گوش، چشم و گلو", "sore_throat"),
    ("runny_nose", "آبریزش یا گرفتگی بینی", "سر، گوش، چشم و گلو", "cold_cough"),
    ("cough_dry", "سرفه‌ی خشک", "سر، گوش، چشم و گلو", "cold_cough"),
    ("cough_phlegm", "سرفه‌ی همراه با خلط", "سر، گوش، چشم و گلو", "cold_cough"),
    ("sneeze", "عطسه‌ی پشت سر هم", "سر، گوش، چشم و گلو", "allergy"),
    ("itchy_eyes", "خارش یا اشک‌ریزش چشم", "سر، گوش، چشم و گلو", "allergy"),
    ("ear", "گوش‌درد", "سر، گوش، چشم و گلو", "other"),
    ("nausea", "تهوع", "گوارش", "stomach"),
    ("vomiting", "استفراغ", "گوارش", "stomach"),
    ("diarrhea", "اسهال", "گوارش", "stomach"),
    ("stomach_pain", "دل‌درد", "گوارش", "other"),
    ("heartburn", "سوزش سر دل", "گوارش", "other"),
    ("constipation", "یبوست", "گوارش", "other"),
    ("muscle", "درد عضلانی یا بدن‌درد", "درد", "pain"),
    ("joint", "درد مفاصل", "درد", "pain"),
    ("back", "کمردرد", "درد", "pain"),
    ("toothache", "دندان‌درد", "درد", "other"),
    ("itch", "خارش پوست", "پوست", "allergy"),
    ("rash", "جوش یا کهیر پوستی", "پوست", "other"),
]
SYMPTOM_CATEGORY = {v: cat for v, _l, _g, cat in SYMPTOMS}
SYMPTOM_OPTIONS = [{"value": v, "label": l, "group": g} for v, l, g, _c in SYMPTOMS]
SYMPTOM_LABEL = {v: l for v, l, _g, _c in SYMPTOMS}

SEVERITY_OPTIONS = [
    {"value": "mild", "label": "خفیف"},
    {"value": "moderate", "label": "متوسط"},
    {"value": "severe", "label": "شدید"},
]
SEVERITY_LABEL = {o["value"]: o["label"] for o in SEVERITY_OPTIONS}

# شرایط پرخطر برای تیک‌زدن. «هیچ‌کدام» با بقیه هم‌زمان انتخاب نمی‌شود.
RISK_OPTIONS = [
    {"value": "pregnant", "label": "بارداری یا شیردهی"},
    {"value": "heart", "label": "بیماری قلبی یا فشار خون بالا"},
    {"value": "kidney", "label": "بیماری کلیوی"},
    {"value": "liver", "label": "بیماری کبدی"},
    {"value": "ulcer", "label": "زخم معده یا سابقه‌ی خون‌ریزی گوارشی"},
    {"value": "asthma", "label": "آسم"},
    {"value": "diabetes", "label": "دیابت"},
    {"value": "other_meds", "label": "مصرف داروهای دیگر"},
    {"value": "drug_allergy", "label": "حساسیت به دارو"},
    {"value": "none", "label": "هیچ‌کدام"},
]
RISK_LABEL = {o["value"]: o["label"] for o in RISK_OPTIONS}

# ترتیب مراحل پرسش
STEPS = ["age_group", "age", "red_flags", "symptoms", "duration", "severity", "risk"]

CATEGORY_LABEL = {
    "fever": "تب و لرز",
    "headache": "سردرد",
    "cold_cough": "سرماخوردگی و سرفه",
    "sore_throat": "گلودرد",
    "stomach": "تهوع، استفراغ یا اسهال",
    "allergy": "آلرژی و خارش",
    "pain": "درد عضلانی، مفصلی یا کمر",
    "general": "ضعف و بی‌حالی",
    "other": "سایر علائم",
}

SELF_CARE = {
    "fever": "استراحت کنید، مایعات فراوان بنوشید و لباس سبک بپوشید.",
    "headache": "در جای آرام و کم‌نور استراحت کنید، آب بنوشید و از ماندن پشت صفحه‌ی نمایش و حذف وعده‌های غذایی پرهیز کنید.",
    "cold_cough": "استراحت، نوشیدنی‌های گرم، عسل در آب گرم، بخار آب و شست‌وشوی بینی با آب نمک (سالین) کمک‌کننده است.",
    "sore_throat": "نوشیدنی‌های گرم، عسل و غرغره با آب نمک ولرم کمک‌کننده است.",
    "stomach": "جرعه‌جرعه مایعات یا محلول جبران آب بدن (ORS) بنوشید و وقتی توانستید غذای سبک بخورید.",
    "allergy": "اگر محرک را می‌شناسید از آن دوری کنید و بینی را با آب نمک (سالین) بشویید.",
    "pain": "به ناحیه‌ی دردناک استراحت بدهید و از کیسه‌ی گرم یا سرد، هر کدام که راحت‌تر بود، استفاده کنید.",
    "general": "استراحت کنید، مایعات بنوشید و غذای سبک و مقوی بخورید.",
    "other": "استراحت کنید و مایعات بنوشید؛ برای این علائم بهتر است از داروساز مشورت بگیرید.",
}

SELF_CARE_CHILD = {
    "fever": "کودک را استراحت بدهید، مایعات فراوان بدهید و لباس سبک بپوشانید.",
    "cold_cough": "استراحت، مایعات گرم و ولرم و شست‌وشوی بینی با آب نمک (سالین) کمک‌کننده است.",
    "sore_throat": "نوشیدنی‌های ولرم و غذای نرم بدهید؛ برای کودک کوچک غرغره توصیه نمی‌شود.",
    "stomach": "جرعه‌جرعه مایعات یا محلول جبران آب بدن (ORS) بدهید و وقتی توانست غذای سبک بدهید.",
}

# فقط «نوع» داروی بدون نسخه برای پرسیدن از داروساز؛ عمداً بدون دوز.
# دسته‌هایی که اینجا نیستند (general, other) پیشنهاد دارویی ندارند.
OTC_IDEAS = {
    "fever": "پاراستامول (استامینوفن)، یا ایبوپروفن اگر مشکل معده، کلیه یا قلبی ندارید",
    "headache": "پاراستامول (استامینوفن)، یا ایبوپروفن اگر مشکل معده، کلیه یا قلبی ندارید",
    "cold_cough": "اسپری یا قطره‌ی سالین بینی، قرص مکیدنی یا شربت ساده‌ی سرفه",
    "sore_throat": "قرص مکیدنی گلو، یا پاراستامول (استامینوفن) برای تسکین درد",
    "stomach": "پودر ORS (مهم‌ترین چیز در استفراغ یا اسهال)",
    "allergy": "آنتی‌هیستامین بدون خواب‌آلودگی",
    "pain": "پاراستامول (استامینوفن)، یا ایبوپروفن اگر مشکل معده، کلیه یا قلبی ندارید",
}

# حداکثر مدتی که می‌شود با مراقبت در منزل صبر کرد (روز) تا بهتر شدن.
FOLLOW_UP_DAYS = {
    "fever": 2,
    "headache": 2,
    "cold_cough": 4,
    "sore_throat": 3,
    "stomach": 2,
    "allergy": 4,
    "pain": 3,
    "general": 2,
    "other": 2,
}

# اگر هم‌زمان این تعداد علامت یا بیشتر تیک خورده باشد، بهتر است معاینه شود.
MANY_SYMPTOMS = 6
MANY_SYMPTOMS_CHILD = 4

SESSIONS = {}

# ارقام فارسی و عربی را به لاتین تبدیل می‌کند تا «۳» هم پذیرفته شود.
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
TO_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n):
    return str(n).translate(TO_FA)


def clinician_threshold(categories):
    """از این تعداد روز به بعد، مراجعه به پزشک لازم است (برای تب زودتر)."""
    return 3 if "fever" in categories else 5


# ---------------------------------------------------------------- سؤال‌ها


def question_for(key, a):
    """(متن، گزینه‌ها، نوع، اطلاعات اضافه) برای یک مرحله؛ بسته به پاسخ‌های قبلی."""
    group = a.get("age_group")
    if key == "age_group":
        return "این مشاوره برای چه کسی است؟", AGE_GROUPS, "single", {}
    if key == "age":
        if group == "child":
            return (
                "سن کودک چقدر است؟ (سال یا ماه را انتخاب کنید؛ از این به بعد همه‌ی پاسخ‌ها را درباره‌ی کودک بدهید)",
                None,
                "age",
                {"units": ["year", "month"]},
            )
        if group == "teen":
            return "سن شما چند سال است؟ (بین ۱۳ تا ۱۷)", None, "age", {"units": ["year"]}
        return "سن شما چند سال است؟", None, "age", {"units": ["year"]}
    if key == "red_flags":
        opts = RED_FLAG_OPTIONS
        # پرسش درباره‌ی فکر آسیب به خود برای کودک خردسال (زیر ۶ سال) نمایش داده نمی‌شود.
        if group == "child" and a.get("age_months", 0) < 72:
            opts = [o for o in opts if o["value"] != "rf_selfharm"]
        return (
            "کدام یک از این نشانه‌های هشدار را همین الان دارید؟ (هر کدام را که دارید تیک بزنید)",
            opts,
            "multi",
            {},
        )
    if key == "symptoms":
        return (
            "کدام یک از این علائم را دارید؟ (هر کدام را که دارید تیک بزنید)",
            SYMPTOM_OPTIONS,
            "multi",
            {},
        )
    if key == "duration":
        return "چند روز است که این مشکل را دارید؟ (یک عدد وارد کنید)", None, "number", {}
    if key == "severity":
        return "شدت مشکل چقدر است؟", SEVERITY_OPTIONS, "single", {}
    if key == "risk":
        opts = RISK_OPTIONS
        if group == "child":
            opts = [o for o in opts if o["value"] != "pregnant"]
        return (
            "کدام یک از این موارد در مورد شما صدق می‌کند؟ (هر کدام را که دارید تیک بزنید)",
            opts,
            "multi",
            {},
        )
    raise KeyError(key)


def question_payload(sid, s):
    key = STEPS[s["step"]]
    text, options, qtype, extra = question_for(key, s["answers"])
    return {
        "session_id": sid,
        "done": False,
        "key": key,
        "number": s["step"] + 1,
        "total": len(STEPS),
        "type": qtype,
        "question": text,
        "options": options,
        **extra,
    }


def parse_age(value, group):
    """سن را بررسی می‌کند. خروجی: (ماه، برچسب فارسی) یا None."""
    m = re.fullmatch(r"(\d{1,3})([ym]?)", value)
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2) or "y"
    if group == "child":
        if unit == "m" and 0 <= n <= 35:
            return n, f"{fa(n)} ماه"
        if unit == "y" and 1 <= n <= 12:
            return n * 12, f"{fa(n)} سال"
    elif unit == "y":
        if group == "teen" and 13 <= n <= 17:
            return n * 12, f"{fa(n)} سال"
        if group == "adult" and 18 <= n <= 120:
            return n * 12, f"{fa(n)} سال"
    return None


# ---------------------------------------------------------------- نتیجه


def urgent_for(flags):
    if "rf_selfharm" in flags:
        return {
            "done": True,
            "level": "urgent",
            "message": (
                "ممنون که این را گفتید؛ شما تنها نیستید. همین الان با یک نفر مورد اعتماد "
                "صحبت کنید و با اورژانس تماس بگیرید (در ایران ۱۱۵، اورژانس اجتماعی ۱۲۳) "
                "یا به نزدیک‌ترین مرکز اورژانس بروید."
            ),
            "disclaimer": DISCLAIMER,
        }
    return {
        "done": True,
        "level": "urgent",
        "message": (
            f"نشانه‌ای که گفتید می‌تواند جدی باشد. {EMERGENCY} منتظر پاسخ آنلاین نمانید. "
            "در این وضعیت دارویی پیشنهاد نمی‌شود."
        ),
        "disclaimer": DISCLAIMER,
    }


def urgent_baby_fever():
    return {
        "done": True,
        "level": "urgent",
        "message": (
            "تب در نوزاد و شیرخوار زیر ۳ ماه اورژانسی است. "
            f"{EMERGENCY} پیش از معاینه به نوزاد هیچ دارویی ندهید."
        ),
        "disclaimer": DISCLAIMER,
    }


def see_clinician(reason):
    return {
        "done": True,
        "level": "see_clinician",
        "message": (
            f"{reason} پیش از مصرف هر دارویی با پزشک یا داروساز صحبت کنید. "
            "سن، علائم، مدت‌زمان بیماری و داروها یا بیماری‌های موجود را به او بگویید."
        ),
        "disclaimer": DISCLAIMER,
    }


def self_care_result(sections):
    return {
        "done": True,
        "level": "self_care",
        "sections": sections,
        "message": " ".join(f"{s['title']}: {s['text']}".replace("\n", " ") for s in sections),
        "disclaimer": DISCLAIMER,
    }


def conclude(a):
    # ۱) نشانه‌های خطر همیشه اولویت دارند (در روند عادی پیش از این مرحله متوقف شده‌اند).
    flags = [v for v in a["red_flags"] if v != "none"]
    if flags:
        return urgent_for(flags)

    group, months = a["age_group"], a["age_months"]
    years = months // 12
    days = int(a["duration"])
    severe = a["severity"] == "severe"
    has_risk = any(r != "none" for r in a["risk"])
    n_symptoms = len(a["symptoms"])

    # دسته‌های توصیه‌ی علائم تیک‌خورده، بدون تکرار و به ترتیب فهرست.
    cats = []
    for v in a["symptoms"]:
        c = SYMPTOM_CATEGORY[v]
        if c not in cats:
            cats.append(c)
    fever = "fever" in cats

    # ---------------------------------------------------- نوزاد و کودک
    if group == "child":
        caution = "به کودک هرگز آسپیرین ندهید و بدون نظر پزشک یا داروساز دارویی به او ندهید."
        if months < 3:
            if fever:
                return urgent_baby_fever()
            return see_clinician("هر بیماری در نوزاد و شیرخوار زیر ۳ ماه باید همان روز توسط پزشک دیده شود.")
        if months < 12:
            return see_clinician(f"بیماری در شیرخوار زیر یک سال باید توسط پزشک بررسی شود. {caution}")

        threshold = 2 if fever else 3
        if has_risk:
            return see_clinician(
                f"بیماری یا شرایط زمینه‌ای کودک می‌تواند تعیین کند چه کاری برایش بی‌خطر است. {caution}"
            )
        if severe or days >= threshold or n_symptoms >= MANY_SYMPTOMS_CHILD:
            return see_clinician(f"علائم شدید، چندروزه یا متعدد در کودک باید توسط پزشک بررسی شود. {caution}")

        window = max(1, min(min(FOLLOW_UP_DAYS[c] for c in cats), threshold - days, 2))
        care = "\n".join(f"• {CATEGORY_LABEL[c]}: {SELF_CARE_CHILD.get(c, SELF_CARE[c])}" for c in cats)
        drug = (
            "دارویی را خودسرانه به کودک ندهید. اگر لازم شد، داروساز یا پزشک نوع و مقدار دارو را "
            "بر اساس سن و وزن کودک تعیین می‌کند. به کودک هرگز آسپیرین ندهید."
        )
        follow = (
            f"اگر تا {fa(window)} روز دیگر بهتر نشد، حتماً کودک را نزد پزشک ببرید. "
            "اگر در این مدت حالش بدتر شد، بی‌حال یا بدخواب شد، یا نشانه‌ی هشدار تازه‌ای پیدا کرد، "
            "بدون انتظار به پزشک یا اورژانس مراجعه کنید."
        )
        return self_care_result(
            [
                {"title": "مراقبت در منزل", "text": care},
                {"title": "نکته‌ی دارویی", "text": drug},
                {"title": "مدت پیگیری", "text": follow, "highlight": True},
            ]
        )

    # ---------------------------------------------------- نوجوان و بزرگسال
    if has_risk:
        return see_clinician(
            "بارداری، بیماری مزمن، مصرف داروهای دیگر و حساسیت دارویی می‌تواند "
            "تعیین کند کدام دارو برای شما بی‌خطر است."
        )
    threshold = clinician_threshold(cats)
    if severe or days >= threshold:
        return see_clinician("علائم شدید یا چندروزه باید بررسی شوند.")
    if n_symptoms >= MANY_SYMPTOMS:
        return see_clinician("داشتن هم‌زمان چند علامت بهتر است توسط پزشک بررسی شود.")

    teen = group == "teen"
    senior = years >= 65
    window = max(1, min(min(FOLLOW_UP_DAYS[c] for c in cats), threshold - days))
    if teen or senior:
        window = min(window, 2)  # برای نوجوان و سالمند محتاط‌تر

    care = "\n".join(f"• {CATEGORY_LABEL[c]}: {SELF_CARE[c]}" for c in cats)

    def idea_for(cat):
        idea = OTC_IDEAS.get(cat)
        if idea and senior:
            idea = idea.split("، یا ایبوپروفن")[0]  # سالمند: فقط پاراستامول
        return idea

    by_idea = {}
    for c in cats:
        idea = idea_for(c)
        if idea:
            by_idea.setdefault(idea, []).append(CATEGORY_LABEL[c])
    otc_lines = [f"• برای {'، '.join(labels)}: {idea}" for idea, labels in by_idea.items()]
    no_drug = [CATEGORY_LABEL[c] for c in cats if not idea_for(c)]
    if no_drug:
        otc_lines.append(f"• برای {'، '.join(no_drug)}: از داروساز بپرسید.")
    otc_lines.append(
        "مقدار و زمان مصرف را طبق دستور روی بسته‌بندی رعایت کنید و محصولاتی را که "
        "ماده‌ی مؤثر یکسان دارند با هم مصرف نکنید. پیش از خرید از داروساز بپرسید."
    )
    if teen:
        otc_lines.append("ویژه‌ی نوجوانان: آسپیرین مصرف نکنید و دارو را با اطلاع والدین و راهنمایی داروساز مصرف کنید.")
    if senior:
        otc_lines.append("ویژه‌ی سن بالای ۶۵ سال: ایبوپروفن و داروهای ضدالتهاب را بدون مشورت پزشک مصرف نکنید.")

    follow = (
        f"اگر تا {fa(window)} روز دیگر بهتر نشد، حتماً به پزشک مراجعه کنید. "
        "اگر در این مدت علائم بدتر شد یا نشانه‌ی هشدار تازه‌ای پیدا شد، "
        "بدون انتظار به پزشک یا اورژانس مراجعه کنید."
    )
    return self_care_result(
        [
            {"title": "مراقبت در منزل", "text": care},
            {"title": "داروهای بدون نسخه", "text": "\n".join(otc_lines)},
            {"title": "مدت پیگیری", "text": follow, "highlight": True},
        ]
    )


def review_payload(sid, a):
    """مرور همه‌ی پاسخ‌ها، پیش از دادن توصیه، برای تأیید فرد."""
    risks = [RISK_LABEL[r] for r in a["risk"] if r != "none"]
    rows = [
        {"label": "گروه سنی", "value": AGE_GROUP_LABEL[a["age_group"]]},
        {"label": "سن", "value": a["age_label"]},
        {"label": "نشانه‌های هشدار", "value": "هیچ‌کدام از موارد پرسیده‌شده را ندارم"},
        {"label": "علائم شما", "items": [SYMPTOM_LABEL[v] for v in a["symptoms"]]},
        {"label": "مدت", "value": f"{fa(int(a['duration']))} روز"},
        {"label": "شدت", "value": SEVERITY_LABEL[a["severity"]]},
        {"label": "شرایط پرخطر", "items": risks} if risks else {"label": "شرایط پرخطر", "value": "ندارم"},
    ]
    return {
        "session_id": sid,
        "done": False,
        "type": "single",
        "review": rows,
        "question": "آیا این اطلاعات درست است و تأیید می‌کنید؟",
        "options": [
            {"value": "confirm", "label": "بله، تأیید می‌کنم"},
            {"value": "restart", "label": "خیر، از اول شروع کنم"},
        ],
    }


# ---------------------------------------------------------------- جلسه


def new_session():
    sid = uuid.uuid4().hex[:12]
    SESSIONS[sid] = {"step": 0, "answers": {}}
    return question_payload(sid, SESSIONS[sid])


def parse_multi(raw):
    """پاسخ تیک‌دار را (فهرست یا رشته‌ی جداشده با ویرگول) به فهرست بدون تکرار تبدیل می‌کند."""
    items = raw if isinstance(raw, list) else str(raw or "").split(",")
    out = []
    for x in items:
        x = str(x).strip().lower()
        if x and x not in out:
            out.append(x)
    return out


def answer(sid, raw):
    s = SESSIONS.get(sid)
    if s is None:
        return 404, {"error": "جلسه پیدا نشد؛ دوباره شروع کنید."}

    # مرحله‌ی مرور و تأیید
    if s["step"] >= len(STEPS):
        value = str(raw or "").strip().lower()
        if value not in ("confirm", "restart"):
            return 400, {"error": "پاسخ نامعتبر است.", **review_payload(sid, s["answers"])}
        answers = s["answers"]
        del SESSIONS[sid]
        if value == "restart":
            return 200, new_session()
        return 200, conclude(answers)

    key = STEPS[s["step"]]
    a = s["answers"]
    _text, options, qtype, _extra = question_for(key, a)

    def bad(msg="پاسخ نامعتبر است."):
        return 400, {"error": msg, **question_payload(sid, s)}

    if qtype == "multi":
        values = parse_multi(raw)
        valid = {o["value"] for o in options}
        if not values or any(v not in valid for v in values) or ("none" in values and len(values) > 1):
            return bad()
        a[key] = values
        # با اولین نشانه‌ی هشدار، پرسش‌ها را ادامه نمی‌دهیم.
        if key == "red_flags" and values != ["none"]:
            del SESSIONS[sid]
            return 200, urgent_for(values)
    else:
        value = str(raw if raw is not None else "").strip().lower().translate(DIGITS).replace(" ", "")
        if qtype == "single":
            if value not in {o["value"] for o in options}:
                return bad()
            a[key] = value
        elif qtype == "number":
            if not re.fullmatch(r"\d{1,3}", value):
                return bad()
            a[key] = value
        elif qtype == "age":
            parsed = parse_age(value, a["age_group"])
            if parsed is None:
                return bad("سن واردشده با گروه سنی انتخاب‌شده نمی‌خواند.")
            a["age_months"], a["age_label"] = parsed

    s["step"] += 1
    if s["step"] >= len(STEPS):
        return 200, review_payload(sid, a)
    return 200, question_payload(sid, s)


INDEX_HTML = """<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>همیار سلامت</title>
<style>
  :root{
    --teal:#0e8a8a; --teal-dark:#0a6b6b; --teal-soft:#e3f4f4; --bg:#f3f9f9; --card:#fff;
    --text:#173a3a; --muted:#5d7a7a; --line:#cfe5e5;
    --red:#d64545; --amber:#e09f1f; --green:#2f9e6b;
  }
  *{box-sizing:border-box}
  /* فونت رسمی: اگر نصب باشد «بی‌نازنین»، وگرنه تاهوما */
  body{margin:0;background:var(--bg);color:var(--text);font-size:17px;
       font-family:"B Nazanin",Nazanin,"Sakkal Majalla",Vazirmatn,Tahoma,"Segoe UI",sans-serif;line-height:1.9}
  header{background:linear-gradient(135deg,var(--teal-dark),var(--teal));color:#fff;padding:18px 16px 0;
         text-align:center;position:relative;overflow:hidden}
  .brand{display:flex;align-items:center;justify-content:center;gap:12px;padding-bottom:6px}
  .logo{width:46px;height:46px;background:#fff;border-radius:12px;display:grid;place-items:center}
  h1{font-size:1.45rem;margin:0}
  .sub{font-size:.9rem;opacity:.9;margin:0 0 6px}
  .ecg{display:block;width:100%;height:46px}
  .ecg path{fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;
            stroke-dasharray:420;stroke-dashoffset:420;animation:beat 3.2s linear infinite;opacity:.85}
  @keyframes beat{to{stroke-dashoffset:-420}}
  main{max-width:640px;margin:0 auto;padding:18px 14px 40px;position:relative;z-index:1}
  .note{background:#fff7e0;border:1px solid #f0d58a;color:#6b5311;border-radius:12px;
        padding:10px 14px;font-size:.88rem;margin-bottom:14px}
  .msg{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:12px 0}
  .q{display:flex;gap:10px;align-items:flex-start;background:var(--card);border:1px solid var(--line);
     border-right:6px solid var(--teal);border-radius:8px;padding:12px 16px;margin:18px 0 6px}
  .num{color:var(--teal-dark);font-weight:700;white-space:nowrap}
  .a{background:var(--teal-soft);color:var(--teal-dark);border-right:6px solid var(--line);
     border-radius:8px;padding:6px 16px;margin:0 0 6px}
  .a b{margin-left:6px}
  .review{background:var(--card);border:2px solid var(--teal);border-radius:8px;padding:10px 16px;margin:18px 0 6px}
  .review h2{font-size:1.05rem;margin:0 0 6px;color:var(--teal-dark)}
  .row{padding:4px 0;border-bottom:1px dashed var(--line)}
  .row:last-child{border-bottom:0}
  .row b{margin-left:8px;color:var(--teal-dark)}
  .item{padding-right:18px}
  .result{border-width:2px;margin-top:18px}
  .urgent{border-color:var(--red);background:#fff3f3}
  .see_clinician{border-color:var(--amber);background:#fffaf0}
  .self_care{border-color:var(--green);background:#f1fbf6}
  .tag{display:inline-block;font-weight:700;font-size:.85rem;color:#fff;border-radius:999px;padding:0 12px;margin-bottom:6px}
  .urgent .tag{background:var(--red)} .see_clinician .tag{background:var(--amber)} .self_care .tag{background:var(--green)}
  .sec{padding:6px 0}
  .sec h3{font-size:1rem;margin:0;color:var(--teal-dark)}
  .sec p{margin:0;white-space:pre-line}
  .sec.hl{background:#fff3cf;border:1px solid #f0d58a;border-radius:8px;padding:8px 12px;margin-top:6px}
  .sec.hl h3{color:#8a5d00}
  .small{color:var(--muted);font-size:.8rem;margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}
  #controls{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
  button{font:inherit;background:var(--teal-soft);color:var(--teal-dark);border:1px solid var(--teal);
         border-radius:999px;padding:6px 18px;cursor:pointer;transition:.15s}
  button:hover:not(:disabled){background:var(--teal);color:#fff}
  button.primary{background:var(--teal);color:#fff}
  button:disabled{opacity:.45;cursor:not-allowed}
  input[type=text],select{font:inherit;border:1px solid var(--teal);border-radius:999px;padding:6px 14px;
        background:#fff;color:var(--text)}
  input[type=text]{width:110px;text-align:center}
  input:focus-visible,select:focus-visible,button:focus-visible{outline:3px solid rgba(14,138,138,.3)}

  /* فهرست تیک‌دار */
  .checklist{width:100%;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px 14px 10px}
  .grp{font-weight:700;color:var(--teal-dark);margin:10px 0 2px;padding-bottom:2px;border-bottom:2px solid var(--teal-soft)}
  .chk{display:flex;align-items:center;gap:10px;padding:3px 4px;border-radius:8px;cursor:pointer}
  .chk:hover{background:var(--teal-soft)}
  .chk input{width:20px;height:20px;accent-color:var(--teal);flex:none;margin:0}

  /* شکل‌های شناور پس‌زمینه (فقط در قالب نوجوان و کودک) */
  .bubbles{display:none}
  body.kid .bubbles,body.teen .bubbles{display:block;position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}
  .bubbles span{position:absolute;bottom:-90px;animation:rise linear infinite}

  /* ===== نوزاد و کودک: رنگارنگ، شاد و پرجنب‌وجوش ===== */
  body.kid{--teal:#ff6b9d;--teal-dark:#c2185b;--teal-soft:#ffe4ef;--bg:#fff8e1;--line:#ffd0e0;--text:#3b2a4a}
  body.kid .bubbles span{border-radius:50%;background:rgba(255,107,157,.28)}
  body.kid .bubbles span:nth-child(3n){background:rgba(255,190,0,.32)}
  body.kid .bubbles span:nth-child(3n+1){background:rgba(80,200,255,.3)}
  body.kid header{background:linear-gradient(120deg,#ff6b9d,#ffb347,#7ad7f0,#ff6b9d);background-size:300% 300%;
                  animation:shift 7s ease infinite}
  body.kid .logo{animation:bounce 1.2s ease-in-out infinite}
  body.kid h1{animation:wobble 2.4s ease-in-out infinite}
  body.kid .q,body.kid .a,body.kid .msg,body.kid .review{border-radius:22px;animation:pop .45s ease-out}
  body.kid button{border-width:2px;font-weight:700}
  body.kid button:hover:not(:disabled){animation:wiggle .4s}

  /* ===== نوجوان: متحرک ولی آرام و جدی‌تر ===== */
  body.teen{--teal:#5560e8;--teal-dark:#323a9c;--teal-soft:#eceeff;--bg:#f3f4fb;--line:#d5d9f3;--text:#1e2340}
  body.teen .bubbles span{border:2px solid rgba(85,96,232,.22);border-radius:28%;background:transparent}
  body.teen header{background:linear-gradient(120deg,#323a9c,#5560e8,#2f8fd8,#323a9c);background-size:300% 300%;
                   animation:shift 18s ease infinite}
  body.teen .q,body.teen .a,body.teen .msg,body.teen .review{animation:slide .4s ease-out}
  body.teen button{transition:transform .15s,box-shadow .15s,background .15s}
  body.teen button:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 4px 12px rgba(85,96,232,.28)}

  @keyframes rise{to{transform:translateY(-115vh) rotate(360deg)}}
  @keyframes shift{50%{background-position:100% 50%}}
  @keyframes bounce{50%{transform:translateY(-10px)}}
  @keyframes wobble{25%{transform:rotate(-2deg)}75%{transform:rotate(2deg)}}
  @keyframes wiggle{25%{transform:rotate(-4deg)}75%{transform:rotate(4deg)}}
  @keyframes pop{from{transform:scale(.85);opacity:0}to{transform:scale(1);opacity:1}}
  @keyframes slide{from{transform:translateY(10px);opacity:0}to{transform:none;opacity:1}}
  @media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body>
<div class="bubbles" id="bubbles" aria-hidden="true"></div>
<header>
  <div class="brand">
    <div class="logo" aria-hidden="true">
      <svg width="30" height="30" viewBox="0 0 24 24"><path style="fill:var(--teal)" d="M9 2h6v7h7v6h-7v7H9v-7H2V9h7z"/></svg>
    </div>
    <h1>همیار سلامت</h1>
  </div>
  <p class="sub">چند پرسش کوتاه درباره‌ی حال شما</p>
  <svg class="ecg" viewBox="0 0 400 46" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 28 H120 L134 28 L142 10 L152 40 L162 4 L172 34 L180 28 H260 L272 28 L280 14 L288 38 L296 28 H400"/>
  </svg>
</header>
<main>
  <div class="note">این ابزار فقط اطلاعات عمومی می‌دهد و جایگزین پزشک نیست. در شرایط اضطراری با اورژانس (۱۱۵) تماس بگیرید.</div>
  <div id="log"></div><div id="controls"></div>
</main>
<script>
const SHOW_NUMBERS = __SHOW_NUMBERS__;
const log = document.getElementById('log'), controls = document.getElementById('controls');
const TAGS = {urgent: 'اورژانسی', see_clinician: 'مراجعه به پزشک یا داروساز', self_care: 'مراقبت در منزل'};
let sid = null, curKey = null;

const toFa = n => String(n).replace(/[0-9]/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
};
const scrollTo = e => e.scrollIntoView({behavior: 'smooth', block: 'end'});

// قالب بر اساس گروه سنی: child = رنگارنگ و شاد، teen = متحرک و آرام، adult = پزشکی ساده
const bubbles = document.getElementById('bubbles');
function shapes(n, minSize, maxSize, minDur, maxDur) {
  bubbles.replaceChildren();
  for (let i = 0; i < n; i++) {
    const s = el('span');
    s.style.left = (i * (100 / n) + Math.random() * 4) + '%';
    s.style.width = s.style.height = (minSize + Math.random() * (maxSize - minSize)) + 'px';
    s.style.animationDuration = (minDur + Math.random() * (maxDur - minDur)) + 's';
    s.style.animationDelay = (-Math.random() * maxDur) + 's';
    bubbles.appendChild(s);
  }
}
function setTheme(group) {
  document.body.classList.toggle('kid', group === 'child');
  document.body.classList.toggle('teen', group === 'teen');
  if (group === 'child') shapes(12, 20, 60, 8, 16);
  else if (group === 'teen') shapes(7, 30, 70, 20, 32);
  else bubbles.replaceChildren();
}

function add(text, cls) {
  const d = el('div', 'msg ' + (cls || ''), text);
  log.appendChild(d); scrollTo(d);
}

// هر سؤال در یک کارت جدا
function addQuestion(r) {
  const d = el('div', 'q');
  if (SHOW_NUMBERS) d.appendChild(el('span', 'num', toFa(r.number) + ' :'));
  d.appendChild(el('span', '', r.question));
  log.appendChild(d); scrollTo(d);
}

// پاسخ زیر همان سؤال، در خط جدا
function addAnswer(label) {
  const d = el('div', 'a');
  d.append(el('b', '', 'پاسخ :'), document.createTextNode(label));
  log.appendChild(d);
}

// مرور پاسخ‌ها: هر مورد در یک خط (فهرست‌ها هم هر مورد در خط جدا)
function addReview(rows) {
  const d = el('div', 'review');
  d.appendChild(el('h2', '', 'مرور اطلاعات شما'));
  rows.forEach(x => {
    const row = el('div', 'row');
    row.appendChild(el('b', '', x.label + ' :'));
    if (x.items) x.items.forEach(t => row.appendChild(el('div', 'item', '✓ ' + t)));
    else row.appendChild(document.createTextNode(x.value));
    d.appendChild(row);
  });
  log.appendChild(d); scrollTo(d);
}

async function post(path, body) {
  const r = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'},
                               body: body ? JSON.stringify(body) : undefined});
  return r.json();
}

function button(label, onclick, cls) {
  const b = el('button', cls || '', label);
  b.onclick = onclick;
  return b;
}

// فهرست تیک‌دار: هر مورد یک کادر؛ «هیچ‌کدام» با بقیه هم‌زمان انتخاب نمی‌شود.
function renderChecklist(r) {
  const box = el('div', 'checklist');
  const boxes = [];
  let group = null;
  r.options.forEach(o => {
    if (o.group && o.group !== group) { group = o.group; box.appendChild(el('div', 'grp', group)); }
    const lab = el('label', 'chk');
    const cb = document.createElement('input');
    cb.type = 'checkbox'; cb.value = o.value; cb.dataset.label = o.label;
    cb.onchange = () => {
      if (cb.checked) boxes.forEach(b => { if (b !== cb && (cb.value === 'none' || b.value === 'none')) b.checked = false; });
      go.disabled = !boxes.some(b => b.checked);
    };
    lab.append(cb, el('span', '', o.label));
    box.appendChild(lab); boxes.push(cb);
  });
  const go = button('تأیید انتخاب‌ها', () => {
    const picked = boxes.filter(b => b.checked);
    send(picked.map(b => b.value), picked.map(b => b.dataset.label).join('، '));
  }, 'primary');
  go.disabled = true;
  controls.append(box, go);
}

// سن: عدد + (برای نوزاد و کودک) انتخاب سال یا ماه
function renderAge(r) {
  const i = el('input');
  i.type = 'text'; i.maxLength = 3; i.placeholder = 'عدد'; i.inputMode = 'numeric';
  let sel = null;
  if (r.units && r.units.length > 1) {
    sel = el('select');
    r.units.forEach(u => { const o = el('option', '', u === 'month' ? 'ماه' : 'سال'); o.value = u; sel.appendChild(o); });
  }
  const go = () => {
    if (i.value === '') return;
    const month = sel && sel.value === 'month';
    send(i.value + (month ? 'm' : 'y'), i.value + (month ? ' ماه' : ' سال'));
  };
  i.onkeydown = e => { if (e.key === 'Enter') go(); };
  controls.append(i);
  if (sel) controls.append(sel); else controls.append(el('span', '', 'سال'));
  controls.append(button('ارسال', go, 'primary'));
  i.focus();
}

function renderDays() {
  const i = el('input');
  i.type = 'text'; i.maxLength = 3; i.placeholder = 'تعداد روز'; i.inputMode = 'numeric';
  const go = () => { if (i.value !== '') send(i.value, i.value + ' روز'); };
  i.onkeydown = e => { if (e.key === 'Enter') go(); };
  controls.append(i, button('ارسال', go, 'primary'));
  i.focus();
}

function show(r) {
  controls.replaceChildren();
  if (r.done) {
    const d = el('div', 'msg result ' + r.level);
    d.appendChild(el('div', 'tag', TAGS[r.level]));
    if (r.sections) {
      r.sections.forEach(s => {
        const sec = el('div', 'sec' + (s.highlight ? ' hl' : ''));
        sec.append(el('h3', '', s.title), el('p', '', s.text));
        d.appendChild(sec);
      });
    } else {
      d.appendChild(el('div', '', r.message));
    }
    d.appendChild(el('div', 'small', r.disclaimer));
    log.appendChild(d); scrollTo(d);
    controls.appendChild(button('شروع دوباره', start, 'primary'));
    return;
  }
  if (r.session_id) sid = r.session_id;
  curKey = r.key || null;
  if (r.error) { add(r.error); if (!r.question) return; }
  if (r.review) addReview(r.review);
  addQuestion(r);
  if (r.type === 'multi') renderChecklist(r);
  else if (r.type === 'age') renderAge(r);
  else if (r.type === 'number') renderDays();
  else r.options.forEach(o => controls.appendChild(
    button(o.label, () => send(o.value, o.label), o.value === 'confirm' ? 'primary' : '')));
}

async function send(value, label) {
  if (value === 'restart') { log.replaceChildren(); setTheme(null); } else addAnswer(label);
  if (curKey === 'age_group') setTheme(value);
  controls.replaceChildren();
  show(await post('/sessions/' + sid + '/answer', {answer: Array.isArray(value) ? value : String(value)}));
}

async function start() { log.replaceChildren(); setTheme(null); show(await post('/sessions')); }
start();
</script></body></html>
""".replace("__SHOW_NUMBERS__", "true" if SHOW_NUMBERS else "false")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, INDEX_HTML.encode("utf-8"), "text/html; charset=utf-8")
        if self.path == "/health":
            return self._send(200, {"status": "ok"})
        self._send(404, {"error": "پیدا نشد"})

    def do_POST(self):
        if self.path == "/sessions":
            return self._send(201, new_session())
        m = re.fullmatch(r"/sessions/([0-9a-f]+)/answer", self.path)
        if m:
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
            except (ValueError, json.JSONDecodeError):
                return self._send(400, {"error": 'بدنه باید JSON باشد، مثل {"answer": "adult"}'})
            code, payload = answer(m.group(1), body.get("answer"))
            return self._send(code, payload)
        self._send(404, {"error": "پیدا نشد"})

    def log_message(self, *_):
        pass  # چیزی را که کاربران تایپ می‌کنند در لاگ ذخیره نمی‌کنیم


if __name__ == "__main__":
    print(f"Listening on http://{HOST}:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
