const STORAGE_KEY = 'hamdaneshjoo-requests-v1';

export const requestCategories = [
  { id: 'education', label: 'آموزشی', icon: '▤', tone: 'blue' },
  { id: 'finance', label: 'مالی', icon: '◈', tone: 'amber' },
  { id: 'it', label: 'فناوری اطلاعات', icon: '⌘', tone: 'violet' },
  { id: 'welfare', label: 'رفاهی', icon: '♡', tone: 'rose' },
];

export const requestStatuses = {
  pending: { label: 'در انتظار بررسی', tone: 'pending' },
  reviewing: { label: 'در حال بررسی', tone: 'reviewing' },
  answered: { label: 'پاسخ داده‌شده', tone: 'answered' },
  cancelled: { label: 'لغوشده', tone: 'cancelled' },
};

export const demoRequests = [
  { id: 'RQ-1405', title: 'درخواست گواهی اشتغال به تحصیل', category: 'education', description: 'برای ارائه به محل کار نیاز به گواهی دارم.', response: 'گواهی آماده است. برای دریافت نسخه‌ی مهرشده به آموزش دانشکده مراجعه کن.', status: 'answered', date: '2026-11-28', student: 'مجید ابوطالبی' },
  { id: 'RQ-1404', title: 'پیگیری وام دانشجویی', category: 'finance', description: 'وضعیت درخواست وام نیم‌سال جاری را می‌خواستم پیگیری کنم.', status: 'reviewing', date: '2026-11-29', student: 'مجید ابوطالبی' },
  { id: 'RQ-1403', title: 'مشکل ورود به سامانه آموزشی', category: 'it', description: 'هنگام ورود به سامانه پیام خطا دریافت می‌کنم.', status: 'pending', date: '2026-11-30', student: 'مجید ابوطالبی' },
];

export function getRequests() {
  if (typeof window === 'undefined') return demoRequests;
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (!saved) return demoRequests;
    const requests = JSON.parse(saved).map(request => request.student === 'سارا احمدی'
      ? { ...request, student: 'مجید ابوطالبی' }
      : request);
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(requests));
    return requests;
  } catch {
    return demoRequests;
  }
}

function store(requests) {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(requests));
}

export function createRequest(input) {
  const requests = getRequests();
  const nextId = `RQ-${String(Date.now()).slice(-6)}`;
  const now = new Date();
  const localDate = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
  const request = {
    ...input,
    id: nextId,
    status: 'pending',
    date: localDate,
    student: 'مجید ابوطالبی',
  };
  const updated = [request, ...requests];
  store(updated);
  return updated;
}

export function cancelRequest(id) {
  const updated = getRequests().map(request => request.id === id && request.status === 'pending'
    ? { ...request, status: 'cancelled' }
    : request);
  store(updated);
  return updated;
}
