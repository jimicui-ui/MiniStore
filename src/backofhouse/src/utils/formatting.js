export const formatMoney = (n, currency = 'USD') => {
  const num = typeof n === 'string' ? parseFloat(n) : Number(n);
  if (Number.isNaN(num)) return '—';
  return new Intl.NumberFormat(undefined, { style: 'currency', currency }).format(num);
};

export const formatDate = (d) => {
  if (!d) return '—';
  const date = typeof d === 'string' ? new Date(d) : d;
  return new Intl.DateTimeFormat(undefined, { dateStyle: 'short', timeStyle: 'short' }).format(date);
};

export const formatTime = (d) => {
  if (!d) return '—';
  const date = typeof d === 'string' ? new Date(d) : d;
  return new Intl.DateTimeFormat(undefined, { timeStyle: 'short' }).format(date);
};
