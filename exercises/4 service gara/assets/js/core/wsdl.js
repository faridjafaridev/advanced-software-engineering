/**
 * core/wsdl.js — خواندن سند WSDL و ساخت «مدل سرویس» از آن
 * -----------------------------------------------------------------
 * صفحه‌ی «کاوشگر WSDL» با همین مدل، فرم هر عملیات را خودکار می‌سازد؛ یعنی هیچ‌چیز درباره‌ی سرویس
 * قیمت‌گذاری در کد صفحه ثابت نیست و همه‌چیز از قرارداد (WSDL) خوانده می‌شود.
 *
 * مسیر خواندن:  service/port → آدرس سرویس
 *              portType/operation → نام عملیات و توضیح
 *              operation/input@message → message/part@element → types/schema/element → فیلدهای ورودی/خروجی
 */
const NS_WSDL = 'http://schemas.xmlsoap.org/wsdl/';
const NS_XSD = 'http://www.w3.org/2001/XMLSchema';

/** حذف پیشوند فضای نام: "tns:CalculateTotals" → "CalculateTotals" */
const local = (qname) => (qname || '').split(':').pop();

export function parseWsdl(xmlText) {
  const doc = new DOMParser().parseFromString(xmlText, 'text/xml');
  if (doc.getElementsByTagName('parsererror').length) throw new Error('سند WSDL معتبر نیست');
  const defs = doc.documentElement;

  // ۱) عنصرهای سطح بالای schema ← فهرست فیلدهای هرکدام
  const elements = {};
  [...doc.getElementsByTagNameNS(NS_XSD, 'element')]
    .filter((el) => el.parentNode.localName === 'schema')
    .forEach((el) => {
      elements[el.getAttribute('name')] = [...el.getElementsByTagNameNS(NS_XSD, 'element')].map((f) => ({
        name: f.getAttribute('name'),
        type: local(f.getAttribute('type')),
        required: f.getAttribute('minOccurs') !== '0',
      }));
    });

  // ۲) پیام‌ها ← عنصر هر پیام
  const messages = {};
  [...doc.getElementsByTagNameNS(NS_WSDL, 'message')].forEach((m) => {
    const part = m.getElementsByTagNameNS(NS_WSDL, 'part')[0];
    messages[m.getAttribute('name')] = part ? local(part.getAttribute('element')) : null;
  });

  // ۳) SOAPAction هر عملیات از binding
  const actions = {};
  [...doc.getElementsByTagNameNS(NS_WSDL, 'binding')[0].getElementsByTagNameNS('*', 'operation')].forEach((op) => {
    if (op.getAttribute('soapAction') !== null) actions[op.parentNode.getAttribute('name')] = op.getAttribute('soapAction');
  });

  // ۴) عملیات portType
  const operations = [...doc.getElementsByTagNameNS(NS_WSDL, 'portType')[0].getElementsByTagNameNS(NS_WSDL, 'operation')].map((op) => {
    const name = op.getAttribute('name');
    const doc1 = op.getElementsByTagNameNS(NS_WSDL, 'documentation')[0];
    const inMsg = op.getElementsByTagNameNS(NS_WSDL, 'input')[0].getAttribute('message');
    const outMsg = op.getElementsByTagNameNS(NS_WSDL, 'output')[0].getAttribute('message');
    return {
      name,
      documentation: doc1 ? doc1.textContent.trim() : '',
      soapAction: actions[name] || '',
      input: elements[messages[local(inMsg)]] || [],
      output: elements[messages[local(outMsg)]] || [],
    };
  });

  const address = doc.getElementsByTagNameNS('*', 'address')[0];
  const service = doc.getElementsByTagNameNS(NS_WSDL, 'service')[0];
  return {
    name: service ? service.getAttribute('name') : defs.getAttribute('name'),
    namespace: defs.getAttribute('targetNamespace'),
    endpoint: address ? address.getAttribute('location') : '',
    operations,
  };
}
