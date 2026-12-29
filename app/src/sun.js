// Solar position for the site. Same formula as model/compile.py, checked against it by tools/test_app.js.
const R = Math.PI / 180, DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
export const doy = (m, d) => DAYS.slice(0, m - 1).reduce((a, b) => a + b, 0) + d;
export const monthDay = n => { let m = 0; while (n > DAYS[m]) n -= DAYS[m++]; return [m + 1, n]; };
export const isDST = n => n >= doy(3, 14) && n < doy(11, 7);                      // 2027 rules
export function sunAt(H, day, clock) {                                             // clock: local wall time in hours
  const std = clock - (isDST(day) ? 1 : 0), [m, d] = monthDay(day);
  const n = (Date.UTC(2027, m - 1, d) / 864e5 + (std - H.tz) / 24) - Date.UTC(2000, 0, 1, 12) / 864e5;
  const mod = (a, b) => ((a % b) + b) % b, L = R * mod(280.46 + .9856474 * n, 360), g = R * mod(357.528 + .9856003 * n, 360);
  const lam = L + R * (1.915 * Math.sin(g) + .02 * Math.sin(2 * g)), e = R * 23.439, ra = Math.atan2(Math.cos(e) * Math.sin(lam), Math.cos(lam)), dec = Math.asin(Math.sin(e) * Math.sin(lam));
  const ha = R * (mod(18.697374558 + 24.06570982441908 * n, 24) * 15 + H.lon) - ra, la = R * H.lat;
  const alt = Math.asin(Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha)), az = Math.atan2(-Math.sin(ha), Math.tan(dec) * Math.cos(la) - Math.sin(la) * Math.cos(ha));
  return { alt: alt / R, az: mod(az / R, 360) };
}
export function riseSet(H, day) {
  const f = t => sunAt(H, day, t).alt + .833, cross = (a, b) => { for (let i = 0; i < 30; i++) { const c = (a + b) / 2; (f(a) > 0) === (f(c) > 0) ? a = c : b = c; } return (a + b) / 2; };
  const noon = isDST(day) ? 13.5 : 12.5; return { rise: cross(noon - 11, noon), set: cross(noon, noon + 10.4), noon };
}
export const hhmm = t => { t = Math.round(t * 60); const h = Math.floor(t / 60) % 24; return `${((h + 11) % 12) + 1}:${String(t % 60).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`; };
export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const dayName = n => { const [m, d] = monthDay(n); return `${d} ${MONTHS[m - 1]}`; };
