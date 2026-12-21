/**
 * core/soap.js — کلاینت SOAP 1.1 در مرورگر (ساخت پاکت XML، ارسال، خواندن پاسخ)
 * پاکت (Envelope) = «پاکت نامه»؛ Body = محتوای نامه (نام عملیات و پارامترها).
 */
import { HttpClient } from './http.js';

export const SOAP_NS = 'http://schemas.xmlsoap.org/soap/envelope/';

/** ساخت پاکت SOAP به‌صورت رشته‌ی XML */
export function buildEnvelope(ns, operation, fields) {
  const doc = document.implementation.createDocument(SOAP_NS, 'soap:Envelope', null);
  const body = doc.createElementNS(SOAP_NS, 'soap:Body');
  doc.documentElement.appendChild(body);
  const op = doc.createElementNS(ns, 'tns:' + operation);
  body.appendChild(op);
  for (const [name, value] of Object.entries(fields || {})) {
    const el = doc.createElementNS(ns, 'tns:' + name);
    el.textContent = String(value);
    op.appendChild(el);
  }
  return new XMLSerializer().serializeToString(doc);
}

/** خواندن پاکت پاسخ: {name, fields} یا {fault} */
export function parseEnvelope(xmlText) {
  const doc = new DOMParser().parseFromString(xmlText, 'text/xml');
  if (doc.getElementsByTagName('parsererror').length) return { error: 'پاسخ XML معتبر نیست' };
  const body = doc.getElementsByTagNameNS(SOAP_NS, 'Body')[0];
  const first = body && [...body.children][0];
  if (!first) return { error: 'بدنه‌ی SOAP پیدا نشد' };
  const fields = {};
  [...first.children].forEach((c) => { fields[c.localName] = c.textContent; });
  if (first.localName === 'Fault') return { fault: { code: fields.faultcode, message: fields.faultstring } };
  return { name: first.localName, fields };
}

/** چاپ زیبای XML (تورفتگی) برای نمایش به کاربر */
export function prettyXml(xml) {
  let depth = 0;
  return xml.replace(/>\s*</g, '>\n<').split('\n').map((line) => {
    if (/^<\/.+>$/.test(line)) depth--;
    const out = '  '.repeat(Math.max(depth, 0)) + line;
    if (/^<[^!?/][^>]*[^/]>$/.test(line) && !/<\/.+>/.test(line)) depth++;
    return out;
  }).join('\n');
}

export class SoapClient extends HttpClient {
  /** endpoint = آدرس سرویس (از WSDL) ، ns = فضای نام سرویس */
  constructor(endpoint, ns) { super(''); this.endpoint = endpoint; this.ns = ns; }

  async call(operation, fields) {
    const requestXml = buildEnvelope(this.ns, operation, fields);
    const r = await this.request('POST', this.endpoint, {
      body: requestXml,
      headers: { 'Content-Type': 'text/xml; charset=utf-8', SOAPAction: '"' + this.ns + '#' + operation + '"' },
    });
    const parsed = r.networkError ? { error: 'ارتباط با سرویس برقرار نشد' } : parseEnvelope(r.text);
    return { requestXml, responseXml: r.text, status: r.status, ms: r.ms, ...parsed };
  }
}
