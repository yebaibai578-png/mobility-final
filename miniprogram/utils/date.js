/** 日期小工具。注意不要用 toISOString：那是 UTC，东八区会差一天。 */

function toDateStr(date) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

function todayStr() {
  return toDateStr(new Date());
}

function tomorrowStr() {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return toDateStr(d);
}

function daysUntil(dateStr) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const target = new Date(String(dateStr).replace(/-/g, '/'));
  target.setHours(0, 0, 0, 0);
  return Math.round((target - today) / 86400000);
}

module.exports = { toDateStr, todayStr, tomorrowStr, daysUntil };
