# تولید api/v1/openapi.json (قرارداد API). اجرا: python3 tools/make_openapi.py
import json
err = lambda d: {'description': d, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Error'}}}}
sec = [{'bearerAuth': []}, {'apiKeyAuth': []}]
code_param = {'name': 'code', 'in': 'path', 'required': True, 'description': 'کد لینک کوتاه', 'schema': {'type': 'string'}, 'example': 'k7Fa9x'}
std = {'401': err('کلید API ارسال نشده یا نامعتبر است (missing_api_key / invalid_api_key)'),
       '429': err('سقف درخواست در دقیقه پر شده است (rate_limited). هدر Retry-After زمان انتظار را می‌گوید')}
spec = {
 'openapi': '3.0.3',
 'info': {'title': 'ShortLink API', 'version': '1.0.0',
          'description': 'سرویس کوتاه‌کننده‌ی نشانی (URL Shortener) به‌همراه آمار کلیک.\n\nاین API از معماری REST پیروی می‌کند: منبع‌ها با اسم نام‌گذاری شده‌اند، روش‌های HTTP معنای استاندارد دارند، پاسخ‌ها JSON‌اند و هر درخواست مستقل است (بدون نشست).\n\nاحراز هویت: کلید API را از POST /keys بگیرید و در هر درخواست با هدر `Authorization: Bearer <key>` (یا `X-API-Key: <key>`) بفرستید.'},
 'servers': [{'url': '/api/v1'}],
 'tags': [{'name': 'عمومی', 'description': 'بدون نیاز به کلید'}, {'name': 'لینک‌ها', 'description': 'ساخت و مدیریت لینک‌های کوتاه'}, {'name': 'حساب', 'description': 'اطلاعات کلید API'}],
 'security': sec,
 'paths': {
  '/health': {'get': {'tags': ['عمومی'], 'summary': 'سلامت سرویس', 'security': [],
     'responses': {'200': {'description': 'سرویس سالم است', 'content': {'application/json': {'example': {'status': 'ok', 'version': '1.0.0', 'time': '2026-12-21T10:30:00Z'}}}}}}},
  '/keys': {'post': {'tags': ['عمومی'], 'summary': 'دریافت کلید API', 'security': [],
     'description': 'کلید فقط همین یک‌بار نمایش داده می‌شود (روی سرور فقط هش آن ذخیره می‌شود). هر IP در هر ساعت حداکثر ۱۰ کلید می‌تواند بگیرد.',
     'requestBody': {'required': True, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/NewKey'}, 'example': {'name': 'برنامه‌ی تست من', 'email': 'me@example.com'}}}},
     'responses': {'201': {'description': 'کلید ساخته شد', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/KeyCreated'}}}},
                   '422': err('ورودی نامعتبر (validation_error)'), '429': err('سقف ساخت کلید برای این شبکه پر شده است')}}},
  '/me': {'get': {'tags': ['حساب'], 'summary': 'اطلاعات و مصرف کلید', 'responses': dict({'200': {'description': 'اطلاعات کلید', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/KeyInfo'}}}}}, **std)}},
  '/links': {
   'post': {'tags': ['لینک‌ها'], 'summary': 'ساخت لینک کوتاه',
     'description': 'اگر alias ندهید، یک کد تصادفی ۶ نویسه‌ای ساخته می‌شود. در موفقیت، کد 201 و هدر Location برگردانده می‌شود.',
     'requestBody': {'required': True, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/NewLink'}, 'example': {'url': 'https://example.com/a/very/long/page', 'alias': 'my-page', 'expires_in_days': 30}}}},
     'responses': dict({'201': {'description': 'لینک ساخته شد', 'headers': {'Location': {'description': 'نشانی منبع جدید', 'schema': {'type': 'string'}}}, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Link'}}}},
                        '403': err('سقف تعداد لینک برای این کلید پر شده است (quota_exceeded)'), '409': err('alias قبلاً استفاده شده است (alias_taken)'), '422': err('ورودی نامعتبر (validation_error) — جزئیات هر فیلد در details')}, **std)},
   'get': {'tags': ['لینک‌ها'], 'summary': 'فهرست لینک‌های من', 'description': 'جدیدترین‌ها اول. صفحه‌بندی با limit و offset.',
     'parameters': [{'name': 'limit', 'in': 'query', 'description': 'تعداد در هر صفحه (۱ تا ۱۰۰)', 'schema': {'type': 'integer', 'default': 20, 'minimum': 1, 'maximum': 100}},
                    {'name': 'offset', 'in': 'query', 'description': 'از چندمین مورد شروع شود', 'schema': {'type': 'integer', 'default': 0, 'minimum': 0}}],
     'responses': dict({'200': {'description': 'فهرست لینک‌ها', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/LinkList'}}}}, '422': err('پارامتر نامعتبر')}, **std)}},
  '/links/{code}': {
   'get': {'tags': ['لینک‌ها'], 'summary': 'جزئیات یک لینک', 'parameters': [code_param],
     'responses': dict({'200': {'description': 'جزئیات لینک', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Link'}}}}, '404': err('لینک وجود ندارد یا مال شما نیست (link_not_found)')}, **std)},
   'delete': {'tags': ['لینک‌ها'], 'summary': 'حذف لینک', 'parameters': [code_param],
     'responses': dict({'204': {'description': 'حذف شد (بدون بدنه)'}, '404': err('لینک وجود ندارد یا مال شما نیست')}, **std)}},
  '/links/{code}/stats': {'get': {'tags': ['لینک‌ها'], 'summary': 'آمار کلیک یک لینک', 'description': 'جمع کلیک، سری ۳۰ روز اخیر و ارجاع‌دهنده‌های برتر. IP و User-Agent بازدیدکننده ذخیره نمی‌شود.', 'parameters': [code_param],
     'responses': dict({'200': {'description': 'آمار', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Stats'}}}}, '404': err('لینک وجود ندارد یا مال شما نیست')}, **std)}},
 },
 'components': {
  'securitySchemes': {'bearerAuth': {'type': 'http', 'scheme': 'bearer', 'description': 'Authorization: Bearer sk_…'},
                      'apiKeyAuth': {'type': 'apiKey', 'in': 'header', 'name': 'X-API-Key', 'description': 'جایگزین Authorization برای هاست‌هایی که آن را حذف می‌کنند'}},
  'schemas': {
   'NewKey': {'type': 'object', 'required': ['name'], 'properties': {'name': {'type': 'string', 'minLength': 3, 'maxLength': 60}, 'email': {'type': 'string', 'format': 'email'}}},
   'KeyCreated': {'type': 'object', 'properties': {'id': {'type': 'string'}, 'name': {'type': 'string'}, 'api_key': {'type': 'string', 'example': 'sk_9f2c1a7b…'}, 'created_at': {'type': 'string', 'format': 'date-time'},
                  'limits': {'type': 'object', 'properties': {'requests_per_minute': {'type': 'integer'}, 'max_links': {'type': 'integer'}}}, 'note': {'type': 'string'}}},
   'KeyInfo': {'type': 'object', 'properties': {'id': {'type': 'string'}, 'name': {'type': 'string'}, 'key_prefix': {'type': 'string'}, 'created_at': {'type': 'string', 'format': 'date-time'},
                'usage': {'type': 'object', 'properties': {'links': {'type': 'integer'}}}, 'limits': {'type': 'object', 'properties': {'requests_per_minute': {'type': 'integer'}, 'max_links': {'type': 'integer'}}}}},
   'NewLink': {'type': 'object', 'required': ['url'], 'properties': {'url': {'type': 'string', 'format': 'uri', 'maxLength': 2048, 'description': 'فقط http و https'},
                'alias': {'type': 'string', 'pattern': '^[A-Za-z0-9_-]{3,30}$', 'description': 'نام دلخواه برای کد کوتاه (اختیاری)'}, 'expires_in_days': {'type': 'integer', 'minimum': 1, 'maximum': 365, 'description': 'مدت اعتبار (اختیاری)'}}},
   'Link': {'type': 'object', 'properties': {'code': {'type': 'string', 'example': 'k7Fa9x'}, 'short_url': {'type': 'string', 'example': 'https://link.example.ir/s/k7Fa9x'}, 'url': {'type': 'string'},
            'created_at': {'type': 'string', 'format': 'date-time'}, 'expires_at': {'type': 'string', 'format': 'date-time', 'nullable': True}, 'clicks': {'type': 'integer'},
            '_links': {'type': 'object', 'description': 'پیوند به منابع مرتبط (HATEOAS)'}}},
   'LinkList': {'type': 'object', 'properties': {'total': {'type': 'integer'}, 'limit': {'type': 'integer'}, 'offset': {'type': 'integer'}, 'items': {'type': 'array', 'items': {'$ref': '#/components/schemas/Link'}}}},
   'Stats': {'type': 'object', 'properties': {'code': {'type': 'string'}, 'total_clicks': {'type': 'integer'}, 'last_click_at': {'type': 'string', 'format': 'date-time', 'nullable': True},
              'daily': {'type': 'array', 'items': {'type': 'object', 'properties': {'date': {'type': 'string', 'format': 'date'}, 'clicks': {'type': 'integer'}}}},
              'referrers': {'type': 'array', 'items': {'type': 'object', 'properties': {'host': {'type': 'string'}, 'clicks': {'type': 'integer'}}}}}},
   'Error': {'type': 'object', 'properties': {'error': {'type': 'object', 'properties': {'status': {'type': 'integer', 'example': 422}, 'code': {'type': 'string', 'example': 'validation_error'},
              'message': {'type': 'string'}, 'details': {'type': 'object', 'description': 'جزئیات خطا، مثلاً پیام هر فیلد'}}}}},
  }}}
json.dump(spec, open('api/v1/openapi.json', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
print('openapi ok', len(spec['paths']), 'paths')
