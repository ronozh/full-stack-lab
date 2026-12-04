// Display formatters shared by grid columns. Intl.* are built into every modern browser.
// Dates are shown in UTC: the API's date filters compare whole UTC days, so what you see
// in the grid must use the same time zone (otherwise a filter for one day would seem to
// include rows from the next day for users east of Greenwich).

const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const dateTime = new Intl.DateTimeFormat('en-CA', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
  timeZone: 'UTC',
});

export const formatMoney = (value: string | number) => money.format(Number(value));
export const formatDateTime = (iso: string) => dateTime.format(new Date(iso)).replace(',', '');
