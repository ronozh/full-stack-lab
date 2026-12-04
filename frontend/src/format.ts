// Display formatters shared by grid columns. Intl.* are built into every modern browser.

const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const dateTime = new Intl.DateTimeFormat('en-CA', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
});

export const formatMoney = (value: string | number) => money.format(Number(value));
export const formatDateTime = (iso: string) => dateTime.format(new Date(iso)).replace(',', '');
