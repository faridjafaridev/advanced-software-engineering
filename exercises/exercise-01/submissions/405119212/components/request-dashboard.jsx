'use client';

import { useEffect, useMemo, useState } from 'react';
import { cancelRequest, createRequest, demoRequests, getRequests, requestCategories, requestStatuses } from '../lib/request-service.js';

const numberFa = value => new Intl.NumberFormat('fa-IR').format(value);
const formatDate = value => new Intl.DateTimeFormat('fa-IR', { day: 'numeric', month: 'short' }).format(new Date(`${value}T12:00:00`));

function Icon({ name, size = 20, className = '' }) {
  const common = { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round', strokeLinejoin: 'round', className, 'aria-hidden': true };
  const paths = {
    grid: <><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/></>,
    inbox: <><path d="M4 4h16l1 11h-5l-2 3h-4l-2-3H3L4 4Z"/><path d="M3 15h5l2 3h4l2-3h5"/></>,
    chart: <><path d="M4 19V5M4 19h17"/><path d="m7 15 4-4 3 2 6-7"/></>,
    search: <><circle cx="10.8" cy="10.8" r="6.8"/><path d="m16 16 4.5 4.5"/></>,
    bell: <><path d="M18 9a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
    plus: <><path d="M12 5v14M5 12h14"/></>,
    chevron: <path d="m9 18 6-6-6-6"/>,
    close: <><path d="m18 6-12 12M6 6l12 12"/></>,
    file: <><path d="M13 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10Z"/><path d="M13 3v7h7M8 14h8M8 17h6"/></>,
    clock: <><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>,
  };
  return <svg {...common}>{paths[name]}</svg>;
}

function CategoryIcon({ category, small = false }) {
  const item = requestCategories.find(value => value.id === category) || requestCategories[0];
  return <span className={`category-icon ${item.tone} ${small ? 'small' : ''}`}>{item.icon}</span>;
}

export default function RequestDashboard() {
  const [requests, setRequests] = useState(demoRequests);
  const [filter, setFilter] = useState('all');
  const [query, setQuery] = useState('');
  const [dialogOpen, setDialogOpen] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [cancelConfirm, setCancelConfirm] = useState(false);
  const [notice, setNotice] = useState('');
  const [form, setForm] = useState({ title: '', category: 'education', description: '' });

  useEffect(() => setRequests(getRequests()), []);

  const counts = useMemo(() => ({
    all: requests.length,
    pending: requests.filter(item => item.status === 'pending').length,
    reviewing: requests.filter(item => item.status === 'reviewing').length,
    answered: requests.filter(item => item.status === 'answered').length,
    cancelled: requests.filter(item => item.status === 'cancelled').length,
  }), [requests]);

  const visibleRequests = useMemo(() => requests.filter(item => {
    const matchesFilter = filter === 'all' || item.status === filter;
    const text = `${item.title} ${item.id} ${requestCategories.find(cat => cat.id === item.category)?.label || ''}`.toLowerCase();
    return matchesFilter && text.includes(query.trim().toLowerCase());
  }), [requests, filter, query]);

  function submitRequest(event) {
    event.preventDefault();
    if (!form.title.trim() || !form.description.trim()) return;
    const updated = createRequest({ ...form, title: form.title.trim(), description: form.description.trim() });
    setRequests(updated);
    setForm({ title: '', category: 'education', description: '' });
    setDialogOpen(false);
    setFilter('all');
    setNotice('درخواستت ثبت شد و برای بررسی ارسال شد.');
    window.setTimeout(() => setNotice(''), 3500);
  }

  function cancel(id) {
    setRequests(cancelRequest(id));
    setSelectedRequest(null);
    setCancelConfirm(false);
    setNotice('درخواست لغو شد؛ سابقه‌اش در فهرست باقی ماند.');
    window.setTimeout(() => setNotice(''), 3000);
  }

  return (
    <div className="min-h-screen bg-[#f7f8fc] text-slate-800">
      <aside className="fixed inset-y-0 right-0 z-20 hidden w-[250px] flex-col border-l border-slate-100 bg-white px-5 py-6 lg:flex">
        <a href="#dashboard" className="mb-10 flex items-center gap-3 px-2 no-underline">
          <span className="grid size-10 place-items-center rounded-[14px] bg-indigo-600 text-xl font-black text-white shadow-lg shadow-indigo-200">ه</span>
          <span className="text-[15px] font-extrabold text-slate-800">هم‌دانشجو <small className="mt-1 block text-[10px] font-medium text-slate-400">خدمات دانشجویی</small></span>
        </a>
        <span className="mb-3 px-3 text-[10px] font-bold text-slate-400">منوی اصلی</span>
        <nav className="space-y-1">
          <a className="nav-link active" href="#dashboard"><Icon name="grid" size={18}/> داشبورد</a>
          <a className="nav-link" href="#requests"><Icon name="inbox" size={18}/> درخواست‌های من <span className="mr-auto rounded-md bg-indigo-50 px-2 py-0.5 text-[10px] text-indigo-600">{numberFa(requests.length)}</span></a>
          <a className="nav-link" href="#guide"><Icon name="file" size={18}/> راهنمای ثبت درخواست</a>
        </nav>
        <div className="mt-auto rounded-2xl bg-indigo-50 p-4" id="guide">
          <span className="grid size-8 place-items-center rounded-xl bg-white text-indigo-600"><Icon name="bell" size={16}/></span>
          <b className="mt-3 block text-xs">همیشه در جریان باش</b>
          <p className="mt-1 text-[10px] leading-6 text-slate-500">وضعیت درخواست‌هایت را همین‌جا پیگیری کن.</p>
          <button onClick={() => setFilter('all')} className="mt-2 text-[10px] font-bold text-indigo-600">مشاهده درخواست‌ها ←</button>
        </div>
        <div className="mt-5 flex items-center gap-3 border-t border-slate-100 pt-5">
          <span className="grid size-9 place-items-center rounded-full bg-amber-100 text-xs font-bold text-amber-700">م‌ا</span>
          <span><b className="block text-[11px]">مجید ابوطالبی</b><small className="text-[9px] text-slate-400">دانشجوی کارشناسی</small></span>
          <span className="mr-auto text-slate-300">•••</span>
        </div>
      </aside>

      <main className="min-h-screen lg:mr-[250px]">
        <header className="sticky top-0 z-10 flex h-[70px] items-center justify-between border-b border-slate-100 bg-white/90 px-5 backdrop-blur-md sm:px-8">
          <div><p className="text-[10px] text-slate-400">پنل دانشجو <span className="mx-1">/</span> داشبورد</p><h1 className="mt-1 text-sm font-bold">درخواست‌های دانشجویی</h1></div>
          <div className="flex items-center gap-3">
            <button className="relative grid size-9 place-items-center rounded-xl border border-slate-100 text-slate-500 hover:bg-slate-50" aria-label="اعلان‌ها"><Icon name="bell" size={17}/><i className="absolute right-2 top-2 size-1.5 rounded-full bg-rose-500"/></button>
            <div className="hidden h-8 w-px bg-slate-100 sm:block" />
            <div className="hidden text-left sm:block"><b className="block text-[10px]">مجید ابوطالبی</b><small className="text-[9px] text-slate-400">شماره دانشجویی: ۴۰۲۱۲۳۴۵۶</small></div>
            <span className="grid size-9 place-items-center rounded-full bg-amber-100 text-[11px] font-bold text-amber-700 sm:hidden">م‌ا</span>
            <span className="hidden size-9 place-items-center rounded-full bg-amber-100 text-[11px] font-bold text-amber-700 sm:grid">م‌ا</span>
          </div>
        </header>

        <div className="mx-auto max-w-[1200px] px-5 py-7 sm:px-8 sm:py-9">
          <section className="mb-7 flex flex-col justify-between gap-5 md:flex-row md:items-end">
            <div><span className="text-[10px] font-bold text-indigo-600">خدمات دانشگاه</span><h2 className="mt-2 text-2xl font-extrabold tracking-tight text-slate-800">سلام مجید <span className="inline-block">👋</span></h2><p className="mt-2 text-xs text-slate-400">درخواستت را ثبت کن و هر زمان خواستی وضعیتش را ببین.</p></div>
            <button onClick={() => setDialogOpen(true)} className="flex h-11 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 text-xs font-bold text-white shadow-lg shadow-indigo-200 transition hover:-translate-y-0.5 hover:bg-indigo-700"><Icon name="plus" size={17}/> ثبت درخواست جدید</button>
          </section>

          <section className="mb-7 grid grid-cols-2 gap-3 xl:grid-cols-4">
            <StatCard label="همه درخواست‌ها" value={counts.all} color="indigo" icon="inbox" caption="ثبت‌شده در سامانه"/>
            <StatCard label="در انتظار بررسی" value={counts.pending} color="amber" icon="chart" caption="به‌زودی بررسی می‌شود"/>
            <StatCard label="در حال بررسی" value={counts.reviewing} color="blue" icon="file" caption="در دست کارشناسان"/>
            <StatCard label="پاسخ داده‌شده" value={counts.answered} color="green" icon="chart" caption="آماده‌ی مشاهده"/>
          </section>

          <section className="mb-7 grid gap-4 md:grid-cols-2">
            <CategoryCard icon="▤" color="blue" title="امور آموزشی" text="گواهی، انتخاب واحد، برنامه و امور آموزشی" onClick={() => { setForm(current => ({ ...current, category: 'education' })); setDialogOpen(true); }}/>
            <CategoryCard icon="◈" color="amber" title="وام و امور مالی" text="وام دانشجویی، شهریه و پیگیری پرداخت‌ها" onClick={() => { setForm(current => ({ ...current, category: 'finance' })); setDialogOpen(true); }}/>
          </section>

          <section id="requests" className="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm shadow-slate-200/40">
            <div className="flex flex-col justify-between gap-4 border-b border-slate-100 px-5 py-5 sm:flex-row sm:items-center sm:px-6">
              <div><h3 className="text-sm font-bold">پیگیری درخواست‌ها</h3><p className="mt-1 text-[10px] text-slate-400">فهرست درخواست‌های ثبت‌شده‌ی شما</p></div>
              <label className="flex h-9 w-full items-center gap-2 rounded-lg border border-slate-100 px-3 text-slate-400 sm:w-56"><Icon name="search" size={15}/><input value={query} onChange={event => setQuery(event.target.value)} className="w-full bg-transparent text-[10px] text-slate-700 outline-none placeholder:text-slate-400" placeholder="جست‌وجو در درخواست‌ها..."/></label>
            </div>
            <div className="flex gap-1 overflow-x-auto border-b border-slate-100 px-5 sm:px-6">
              {[['all', 'همه'], ['pending', 'در انتظار'], ['reviewing', 'در حال بررسی'], ['answered', 'پاسخ داده‌شده'], ['cancelled', 'لغوشده']].map(([key, label]) => <button key={key} onClick={() => setFilter(key)} className={`shrink-0 border-b-2 px-3 py-3 text-[10px] transition ${filter === key ? 'border-indigo-600 font-bold text-indigo-600' : 'border-transparent text-slate-400 hover:text-slate-700'}`}>{label}<span className="mr-1 text-[9px] opacity-70">{numberFa(counts[key])}</span></button>)}
            </div>
            <div className="hidden grid-cols-[minmax(0,1.5fr)_1fr_1fr_1fr_36px] gap-4 bg-slate-50/70 px-6 py-3 text-[9px] font-bold text-slate-400 md:grid"><span>عنوان درخواست</span><span>دسته‌بندی</span><span>تاریخ ثبت</span><span>وضعیت</span><span/></div>
            {visibleRequests.length ? <div className="divide-y divide-slate-100">{visibleRequests.map(request => <RequestRow key={request.id} request={request} onOpen={item => { setSelectedRequest(item); setCancelConfirm(false); }}/>)}</div> : <div className="grid justify-items-center px-6 py-14 text-center"><span className="grid size-12 place-items-center rounded-2xl bg-slate-50 text-slate-400"><Icon name="inbox" size={21}/></span><b className="mt-3 text-xs">درخواستی پیدا نشد</b><p className="mt-1 text-[10px] text-slate-400">عبارت جست‌وجو یا فیلتر را تغییر بده.</p></div>}
            <div className="flex items-center justify-between border-t border-slate-100 px-5 py-3 text-[9px] text-slate-400 sm:px-6"><span>نمایش {numberFa(visibleRequests.length)} از {numberFa(requests.length)} درخواست</span><span>نسخه‌ی نمایشی</span></div>
          </section>
          <p className="mt-6 text-center text-[9px] text-slate-400">هم‌دانشجو · سامانه‌ی ساده‌ی خدمات دانشجویی</p>
        </div>
      </main>

      {notice && <div role="status" className="fixed bottom-5 left-5 z-50 flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-3 text-[11px] text-white shadow-xl"><span className="grid size-5 place-items-center rounded-full bg-emerald-500">✓</span>{notice}</div>}
      {selectedRequest && <RequestDetails request={selectedRequest} cancelConfirm={cancelConfirm} setCancelConfirm={setCancelConfirm} onCancel={() => cancel(selectedRequest.id)} onClose={() => { setSelectedRequest(null); setCancelConfirm(false); }} />}
      {dialogOpen && <div className="fixed inset-0 z-40 grid place-items-center overflow-y-auto bg-slate-900/40 p-4 backdrop-blur-sm" onMouseDown={event => { if (event.target === event.currentTarget) setDialogOpen(false); }}>
        <form onSubmit={submitRequest} className="my-auto w-full max-w-[520px] rounded-2xl bg-white p-5 shadow-2xl sm:p-7">
          <div className="mb-6 flex items-start justify-between"><div><span className="text-[10px] font-bold text-indigo-600">فرم خدمات دانشجویی</span><h3 className="mt-2 text-lg font-extrabold">ثبت درخواست جدید</h3><p className="mt-1 text-[10px] text-slate-400">موضوعت را بنویس تا به واحد مربوطه ارجاع شود.</p></div><button type="button" onClick={() => setDialogOpen(false)} className="grid size-9 place-items-center rounded-lg bg-slate-50 text-slate-500 hover:bg-slate-100" aria-label="بستن"><Icon name="close" size={17}/></button></div>
          <label className="mb-4 block"><span className="mb-2 block text-[10px] font-bold text-slate-600">عنوان درخواست</span><input required maxLength={70} value={form.title} onChange={event => setForm({ ...form, title: event.target.value })} placeholder="مثلاً درخواست گواهی اشتغال به تحصیل" className="h-11 w-full rounded-xl border border-slate-200 px-3 text-xs outline-none transition placeholder:text-slate-300 focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"/></label>
          <label className="mb-4 block"><span className="mb-2 block text-[10px] font-bold text-slate-600">دسته‌بندی</span><select value={form.category} onChange={event => setForm({ ...form, category: event.target.value })} className="h-11 w-full rounded-xl border border-slate-200 bg-white px-3 text-xs outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50">{requestCategories.map(category => <option value={category.id} key={category.id}>{category.label}</option>)}</select></label>
          <label className="mb-5 block"><span className="mb-2 block text-[10px] font-bold text-slate-600">توضیحات</span><textarea required maxLength={500} rows={4} value={form.description} onChange={event => setForm({ ...form, description: event.target.value })} placeholder="جزئیات درخواستت را بنویس..." className="w-full resize-y rounded-xl border border-slate-200 p-3 text-xs leading-6 outline-none transition placeholder:text-slate-300 focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"/></label>
          <div className="flex gap-2"><button type="button" onClick={() => setDialogOpen(false)} className="h-11 flex-1 rounded-xl border border-slate-200 text-xs font-bold text-slate-500 hover:bg-slate-50">انصراف</button><button type="submit" className="h-11 flex-[1.5] rounded-xl bg-indigo-600 text-xs font-bold text-white shadow-lg shadow-indigo-200 hover:bg-indigo-700">ثبت درخواست</button></div>
        </form>
      </div>}
    </div>
  );
}

function StatCard({ label, value, color, icon, caption }) {
  const colorMap = { indigo: 'bg-indigo-50 text-indigo-600', amber: 'bg-amber-50 text-amber-600', blue: 'bg-sky-50 text-sky-600', green: 'bg-emerald-50 text-emerald-600' };
  return <article className="rounded-2xl border border-slate-100 bg-white p-4 shadow-sm shadow-slate-200/30 sm:p-5"><div className="flex items-center justify-between"><span className="text-[10px] font-medium text-slate-500">{label}</span><span className={`grid size-8 place-items-center rounded-xl ${colorMap[color]}`}><Icon name={icon} size={16}/></span></div><div className="mt-3 flex items-end justify-between"><b className="text-2xl font-extrabold">{numberFa(value)}</b><small className="text-[9px] text-slate-400">{caption}</small></div></article>;
}

function CategoryCard({ icon, color, title, text, onClick }) {
  const tones = { blue: 'bg-sky-50 text-sky-600', amber: 'bg-amber-50 text-amber-600' };
  return <button onClick={onClick} className="group flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-4 text-right shadow-sm shadow-slate-200/30 transition hover:-translate-y-0.5 hover:border-indigo-100 hover:shadow-md"><span className={`grid size-11 shrink-0 place-items-center rounded-[14px] text-xl ${tones[color]}`}>{icon}</span><span className="min-w-0 flex-1"><b className="block text-xs">{title}</b><small className="mt-1 block truncate text-[9px] text-slate-400">{text}</small></span><span className="grid size-8 shrink-0 place-items-center rounded-full bg-slate-50 text-slate-400 transition group-hover:bg-indigo-50 group-hover:text-indigo-600"><Icon name="chevron" size={16}/></span></button>;
}

function RequestRow({ request, onOpen }) {
  const category = requestCategories.find(item => item.id === request.category) || requestCategories[0];
  const status = requestStatuses[request.status] || requestStatuses.pending;
  const toneClass = { pending: 'bg-amber-50 text-amber-700 ring-amber-100', reviewing: 'bg-sky-50 text-sky-700 ring-sky-100', answered: 'bg-emerald-50 text-emerald-700 ring-emerald-100', cancelled: 'bg-slate-100 text-slate-600 ring-slate-200' }[status.tone];
  return <article className="grid gap-3 px-5 py-4 transition hover:bg-slate-50/60 md:grid-cols-[minmax(0,1.5fr)_1fr_1fr_1fr_36px] md:items-center md:gap-4 md:px-6">
    <div className="flex min-w-0 items-center gap-3"><CategoryIcon category={request.category}/><div className="min-w-0"><b className="block truncate text-[11px] font-bold text-slate-700">{request.title}</b><span className="mt-1 block text-[9px] text-slate-400">کد پیگیری: {request.id}</span></div></div>
    <div className="flex items-center justify-between md:block"><span className="text-[9px] text-slate-400 md:hidden">دسته‌بندی</span><span className="text-[10px] text-slate-600">{category.label}</span></div>
    <div className="flex items-center justify-between md:block"><span className="text-[9px] text-slate-400 md:hidden">تاریخ ثبت</span><span className="text-[10px] text-slate-600">{formatDate(request.date)}</span></div>
    <div className="flex items-center justify-between md:block"><span className="text-[9px] text-slate-400 md:hidden">وضعیت</span><span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[9px] ring-1 ring-inset ${toneClass}`}><i className="size-1.5 rounded-full bg-current"/>{status.label}</span></div>
    <button onClick={() => onOpen(request)} title="مشاهده جزئیات" aria-label={`جزئیات ${request.title}`} className="grid size-8 justify-self-end place-items-center rounded-lg text-slate-400 hover:bg-indigo-50 hover:text-indigo-600 md:justify-self-center"><Icon name="chevron" size={16}/></button>
  </article>;
}

function RequestDetails({ request, cancelConfirm, setCancelConfirm, onCancel, onClose }) {
  const status = requestStatuses[request.status] || requestStatuses.pending;
  const category = requestCategories.find(item => item.id === request.category) || requestCategories[0];
  const progress = { pending: 0, reviewing: 1, answered: 2 }[request.status];
  const steps = ['ثبت درخواست', 'بررسی توسط کارشناس', 'پاسخ نهایی'];

  return <div className="fixed inset-0 z-40 grid place-items-center overflow-y-auto bg-slate-900/40 p-4 backdrop-blur-sm" onMouseDown={event => { if (event.target === event.currentTarget) onClose(); }}>
    <section role="dialog" aria-modal="true" aria-labelledby="request-detail-title" className="my-auto w-full max-w-[560px] rounded-2xl bg-white p-5 shadow-2xl sm:p-7">
      <header className="flex items-start justify-between gap-4 border-b border-slate-100 pb-5">
        <div className="flex items-center gap-3"><CategoryIcon category={request.category}/><div><span className="text-[9px] font-bold text-indigo-600">کد پیگیری {request.id}</span><h2 id="request-detail-title" className="mt-1 text-sm font-extrabold">{request.title}</h2></div></div>
        <button type="button" onClick={onClose} className="grid size-9 shrink-0 place-items-center rounded-lg bg-slate-50 text-slate-500 hover:bg-slate-100" aria-label="بستن جزئیات"><Icon name="close" size={17}/></button>
      </header>
      <div className="grid grid-cols-2 gap-3 py-5 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-3"><span className="block text-[9px] text-slate-400">دسته‌بندی</span><b className="mt-1 block text-[10px]">{category.label}</b></div>
        <div className="rounded-xl bg-slate-50 p-3"><span className="block text-[9px] text-slate-400">تاریخ ثبت</span><b className="mt-1 block text-[10px]">{formatDate(request.date)}</b></div>
        <div className="rounded-xl bg-slate-50 p-3"><span className="block text-[9px] text-slate-400">وضعیت فعلی</span><b className="mt-1 block text-[10px]">{status.label}</b></div>
      </div>
      <div className="rounded-xl border border-slate-100 p-4"><h3 className="text-[10px] font-bold text-slate-600">توضیحات درخواست</h3><p className="mt-2 whitespace-pre-wrap text-[11px] leading-7 text-slate-500">{request.description}</p></div>
      {request.status === 'cancelled' ? <div className="mt-5 rounded-xl bg-slate-50 p-4 text-[10px] leading-6 text-slate-500">این درخواست توسط شما لغو شده و برای حفظ سابقه در فهرست باقی مانده است.</div> : <div className="mt-6">
        <h3 className="mb-4 text-[11px] font-bold">روند پیگیری</h3>
        <ol className="space-y-0">{steps.map((step, index) => {
          const complete = request.status === 'answered' || index < progress;
          const current = request.status !== 'answered' && index === progress;
          return <li key={step} className="relative flex gap-3 pb-4 last:pb-0">
            {index < steps.length - 1 && <span className={`absolute right-[9px] top-5 h-full w-px ${complete ? 'bg-indigo-300' : 'bg-slate-200'}`}/>}
            <span className={`relative z-10 grid size-5 shrink-0 place-items-center rounded-full text-[9px] ${complete ? 'bg-indigo-600 text-white' : current ? 'border-2 border-indigo-500 bg-white text-indigo-600' : 'border border-slate-200 bg-white text-slate-300'}`}>{complete ? '✓' : numberFa(index + 1)}</span>
            <div className="flex-1"><b className={`text-[10px] ${current || complete ? 'text-slate-700' : 'text-slate-400'}`}>{step}</b>{current && request.status === 'pending' && <p className="mt-1 text-[9px] text-slate-400">درخواست ثبت شده و در صف بررسی است.</p>}{current && request.status === 'reviewing' && <p className="mt-1 text-[9px] text-slate-400">کارشناس مربوطه در حال بررسی درخواست است.</p>}{index === 2 && request.status === 'answered' && request.response && <p className="mt-1 rounded-lg bg-emerald-50 p-3 text-[10px] leading-6 text-emerald-800">{request.response}</p>}</div>
          </li>;
        })}</ol>
      </div>}
      {request.status === 'pending' && <div className="mt-6 border-t border-slate-100 pt-4">{cancelConfirm ? <div className="rounded-xl border border-rose-100 bg-rose-50 p-4"><b className="text-[10px] text-rose-700">از لغو این درخواست مطمئنی؟</b><p className="mt-1 text-[9px] text-rose-600">سابقه‌ی درخواست باقی می‌ماند، اما دیگر برای بررسی ارسال نمی‌شود.</p><div className="mt-3 flex gap-2"><button onClick={onCancel} className="h-9 rounded-lg bg-rose-600 px-4 text-[10px] font-bold text-white hover:bg-rose-700">بله، لغو شود</button><button onClick={() => setCancelConfirm(false)} className="h-9 rounded-lg border border-rose-200 bg-white px-4 text-[10px] font-bold text-rose-600">بازگشت</button></div></div> : <button onClick={() => setCancelConfirm(true)} className="text-[10px] font-bold text-rose-600 hover:text-rose-700">لغو این درخواست</button>}</div>}
      {request.status === 'answered' && !request.response && <div className="mt-5 rounded-xl bg-emerald-50 p-4 text-[10px] leading-6 text-emerald-800">پاسخ این درخواست ثبت شده است. برای دریافت جزئیات بیشتر با واحد مربوطه تماس بگیر.</div>}
    </section>
  </div>;
}
