
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


QUESTIONS = [
    ["سن بیمار چند سال است؟ (زیر یک سال: صفر)", "number", 120],  # برای عددی: بیشترین مقدار مجاز
    ["آیا همین الان یکی از اینها را دارید؟ درد قفسه‌ی سینه، مشکل نفس کشیدن، گیجی یا از حال رفتن، تورم صورت "
     "یا گلو، استفراغ یا مدفوع خونی، ضعف یا اختلال گفتار ناگهانی، گردن‌درد شدید با تب، یا فکر آسیب به خود", "yesno"],
    ["مشکل اصلی چیست؟", "choice", {"fever": "تب", "headache": "سردرد", "cold": "سرماخوردگی و سرفه",
                                   "throat": "گلودرد", "stomach": "تهوع، استفراغ یا اسهال", "pain": "درد عضلانی"}],
    ["چند روز است که این مشکل را دارید؟", "number", 999],
    ["آیا بارداری، بیماری مزمن (قلب، کلیه، کبد، دیابت، آسم، زخم معده)، مصرف داروی دیگر "
     "یا حساسیت دارویی دارید؟", "yesno"],
]

TIPS = {
    "fever": ("استراحت، مایعات فراوان و لباس سبک.", "پاراستامول (استامینوفن)", 2),
    "headache": ("استراحت در جای آرام و نوشیدن آب کافی.", "پاراستامول (استامینوفن)", 2),
    "cold": ("استراحت، نوشیدنی گرم و شست‌وشوی بینی با سالین.", "سالین بینی، قرص مکیدنی یا شربت ساده‌ی سرفه", 4),
    "throat": ("نوشیدنی گرم، عسل و غرغره با آب نمک ولرم.", "قرص مکیدنی گلو", 3),
    "stomach": ("جرعه‌جرعه مایعات و غذای سبک.", "پودر ORS برای جبران آب بدن", 2),
    "pain": ("استراحت و کیسه‌ی گرم یا سرد.", "پاراستامول (استامینوفن)", 3),
}


def advise(a):
    """پاسخ‌ها را می‌گیرد و (سطح، بخش‌های توضیح) را بر اساس سن برمی‌گرداند."""
    age, red = int(a[0]), a[1] == "yes"
    if red: 
        return "urgent", [["اورژانسی", "همین الان با اورژانس (در ایران ۱۱۵) تماس بگیرید یا به نزدیک‌ترین اورژانس بروید؛ "
                           "دارویی پیشنهاد نمی‌شود. اگر فکر آسیب به خود دارید با یک نفر مورد اعتماد صحبت کنید "
                           "و با اورژانس اجتماعی (۱۲۳) هم تماس بگیرید."]]
    sym, days, risk = a[2], int(a[3]), a[4] == "yes"
    if not (0 <= age <= 120 and 0 <= days <= 999 and sym in TIPS):
        raise ValueError
    limit = 3 if sym == "fever" else 5  
    if age < 12 or risk or days >= limit:
        why = ("برای نوزاد و کودک، نوع و مقدار دارو را فقط پزشک یا داروساز بر اساس سن و وزن تعیین می‌کند. "
               "به کودک هرگز آسپیرین ندهید." if age < 12 else "شرایط زمینه‌ای یا طولانی شدن علائم باید بررسی شود.")
        return "doctor", [["مراجعه به پزشک", why + " پیش از مصرف هر دارویی با پزشک یا داروساز صحبت کنید."]]
    care, drug, wait = TIPS[sym]
    wait = max(1, min(wait, limit - days, 2 if age < 18 or age >= 65 else 9))  
    note = ("آسپیرین مصرف نکنید و دارو را با اطلاع والدین و داروساز مصرف کنید." if age < 18 else
            "ایبوپروفن و ضدالتهاب‌ها را بدون مشورت پزشک مصرف نکنید." if age >= 65 else "")
    return "home", [["مراقبت در منزل", care],
                    ["داروی بدون نسخه", f"{drug}. مقدار را طبق بسته‌بندی یا داروساز رعایت کنید. {note}"],
                    ["مدت پیگیری", f"اگر تا {wait} روز بهتر نشد، حتماً به پزشک مراجعه کنید؛ اگر بدتر شد، فوراً."]]


class H(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # صفحه‌ی اصلی؛ آدرس /health برای بررسی زنده بودن سرویس
        self.reply(200, {"status": "ok"}) if self.path == "/health" else self.reply(200, PAGE.encode(), "text/html")

    def do_POST(self):  # دریافت پاسخ‌ها و برگرداندن توصیه
        try:
            level, sections = advise(json.loads(self.rfile.read(int(self.headers["Content-Length"])))["answers"])
            self.reply(200, {"level": level, "sections": sections})
        except Exception:
            self.reply(400, {"error": "ورودی نامعتبر است"})


PAGE = """<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>همیار سلامت</title><style>
:root{--c:#0e8a8a;--s:#e3f4f4}*{box-sizing:border-box}
body{margin:0;background:#f3f9f9;color:#173a3a;font:17px/1.9 "B Nazanin",Tahoma,sans-serif}
header{background:linear-gradient(135deg,#0a6b6b,var(--c));color:#fff;text-align:center;padding:14px;font-size:1.4rem}
main{max-width:620px;margin:auto;padding:14px}h3{margin:6px 0 0;color:#0a6b6b}p{margin:0}small{color:#5d7a7a}
.q,.a,.r{background:#fff;border:1px solid #cfe5e5;border-radius:8px;padding:10px 14px;margin:10px 0}
.q{border-right:6px solid var(--c);margin-top:18px}.a{background:var(--s);color:#0a6b6b}
.urgent{border:2px solid #d64545;background:#fff3f3}.doctor{border:2px solid #e09f1f;background:#fffaf0}.home{border:2px solid #2f9e6b;background:#f1fbf6}
button,input{font:inherit;border:1px solid var(--c);border-radius:99px;padding:5px 18px;margin:4px 0 0 8px;background:var(--s);color:#0a6b6b}
button{cursor:pointer}button:hover{background:var(--c);color:#fff}input{width:110px;text-align:center;background:#fff}
</style><header>✚ همیار سلامت</header><main><div id="log"></div><div id="ctl"></div></main>
<script>
const Q=__Q__, A=[], log=document.getElementById('log'), ctl=document.getElementById('ctl');
const el=(t,c,x)=>Object.assign(document.createElement(t),{className:c||'',textContent:x||''});
const btn=(x,f)=>Object.assign(el('button','',x),{onclick:f});
function ask(i){
  ctl.replaceChildren();
  if(i==Q.length) return finish();
  const [text,type,opts]=Q[i];
  log.append(el('div','q',text));
  const done=(v,label)=>{A.push(v);log.append(el('div','a','پاسخ : '+label));i==1&&v=='yes'?finish():ask(i+1)};
  if(type=='number'){
    const n=el('input'), go=()=>{const v=n.value.replace(/[۰-۹٠-٩]/g,d=>d.charCodeAt(0)&15);  // ارقام فارسی و عربی هم قبول است
      /^\d{1,3}$/.test(v)&&+v<=opts ? done(v,n.value) : (n.value='',n.style.borderColor='#d64545')};
    n.inputMode='numeric'; n.placeholder='عدد 0 تا '+opts; n.onkeydown=e=>{if(e.key=='Enter')go()};
    ctl.append(n,btn('ارسال',go)); n.focus();
  } else Object.entries(opts||{yes:'بله',no:'خیر'}).forEach(([v,l])=>ctl.append(btn(l,()=>done(v,l))));
}
async function finish(){
  const r=await (await fetch('/advise',{method:'POST',body:JSON.stringify({answers:A})})).json();
  const box=el('div','r '+(r.level||''));
  (r.sections||[['خطا',r.error]]).forEach(([t,x])=>box.append(el('h3','',t),el('p','',x)));
  box.append(el('small','','این اطلاعات عمومی است و جایگزین پزشک نیست.'));
  log.append(box); ctl.append(btn('شروع دوباره',()=>location.reload()));
}
ask(0);
</script>""".replace("__Q__", json.dumps(QUESTIONS, ensure_ascii=False))

if __name__ == "__main__":
    print("http://127.0.0.1:8000  (Ctrl+C برای توقف)")
    ThreadingHTTPServer(("127.0.0.1", 8000), H).serve_forever()
