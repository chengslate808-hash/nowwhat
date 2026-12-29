// Calendar reminders (.ics) for NowPerks and NowDeals. Shared by worker.js (live calendar links that update on their own)
// and by the pages themselves (the "Download" button builds the file in the browser, so nothing is sent anywhere).
const DAY = 864e5;
const utc = (y, m, d) => new Date(Date.UTC(y, m, d));
const iso = (d) => d.toISOString().slice(0, 10);
const parse = (s) => { const [y, m, d] = s.split("-").map(Number); return utc(y, m - 1, d); };
const money = (n) => "$" + (Number.isInteger(n) ? n : n.toFixed(2));
const nice = (s, lang) => new Intl.DateTimeFormat({ en: "en-US", zh: "zh-CN", es: "es-US", hi: "hi-IN", ar: "ar-EG" }[lang] || "en-US", { month: "short", day: "numeric", timeZone: "UTC" }).format(parse(s));
const fill = (s, o) => String(s || "").replace(/\{(\w+)\}/g, (_, k) => o[k] ?? "");
export const etToday = (now = new Date()) => parse(new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(now));

const escText = (s) => String(s ?? "").replace(/\\/g, "\\\\").replace(/\r?\n/g, "\\n").replace(/([,;])/g, "\\$1");
function fold(line) { // RFC 5545: at most 75 bytes per line, never splitting a character
  const enc = new TextEncoder(); let out = "", n = 0;
  for (const ch of line) { const b = enc.encode(ch).length; if (n + b > 74) { out += "\r\n "; n = 1; } out += ch; n += b; }
  return out;
}
function build(name, events, stamp) {
  const L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//NowWhat//nowwhat.today//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "X-WR-CALNAME:" + escText(name), "NAME:" + escText(name), "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"];
  const ds = (d) => iso(d).replace(/-/g, "");
  for (const e of events) L.push("BEGIN:VEVENT", "UID:" + e.uid + "@nowwhat.today", "DTSTAMP:" + stamp, "DTSTART;VALUE=DATE:" + ds(e.day),
    "DTEND;VALUE=DATE:" + ds(new Date(+e.day + DAY)), "SUMMARY:" + escText(e.title), "DESCRIPTION:" + escText(e.text), "URL:" + e.url, "TRANSP:TRANSPARENT",
    "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + escText(e.title), "TRIGGER:PT9H", "END:VALARM", "END:VEVENT");
  L.push("END:VCALENDAR");
  return L.map(fold).join("\r\n") + "\r\n";
}
const stampNow = () => new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+/, "");

// every deadline of one credit between today and a year from now
function deadlines(c, today, anniv) {
  const y = today.getUTCFullYear(), m = today.getUTCMonth(), out = [], end = +today + 366 * DAY;
  const add = (d) => { if (d >= today && +d <= end) out.push(d); };
  if (c.cycle === "month") for (let i = 0; i < 13; i++) add(utc(y, m + i + 1, 0));
  else if (c.cycle === "quarter") for (let q = 0; q < 8; q++) add(utc(y, q * 3 + 3, 0));
  else if (c.cycle === "half") for (let h = 0; h < 4; h++) add(utc(y, h * 6 + 6, 0));
  else if (c.cycle === "year") { add(utc(y, 11, 31)); add(utc(y + 1, 11, 31)); }
  else if (c.cycle === "qact") for (let q = 0; q < 8; q++) add(utc(y, q * 3 + 2, 14));
  else if (c.cycle === "anniv" && /^\d{4}$/.test(anniv || "")) for (const yy of [y, y + 1, y + 2]) add(new Date(+utc(yy, +anniv.slice(0, 2) - 1, +anniv.slice(2)) - DAY));
  else if (c.cycle === "once" && c.deadline) add(parse(c.deadline));
  return out;
}
/** One reminder a week before each deadline, listing every credit that runs out that day. anniv: {cardId: "MMDD"} */
export function perksICS({ data, cards, anniv = {}, today = etToday(), page = "https://nowwhat.today/perks" }) {
  const by = new Map(), L = data.L;
  for (const c of data.credits) {
    if (!cards.includes(c.card)) continue;
    for (const d of deadlines(c, today, anniv[c.card])) { const k = iso(d); if (!by.has(k)) by.set(k, []); by.get(k).push(c); }
  }
  const events = [...by].sort().map(([k, list]) => {
    const end = parse(k), early = new Date(+end - 7 * DAY), amt = (c) => (c.decAmt && end.getUTCMonth() === 11 ? c.decAmt : c.amt) || 0;
    const total = Math.round(list.reduce((s, c) => s + amt(c), 0));
    list.sort((a, b) => amt(b) - amt(a));
    return { uid: "perks-" + k, day: early < today ? end : early, url: page,
      title: fill(L.perks_title, { n: list.length, date: nice(k, data.lang) }) + (total ? " (" + money(total) + ")" : ""),
      text: list.map((c) => "• " + c.name + " (" + data.cards[c.card] + ")" + (amt(c) ? ": " + money(amt(c)) : "")).join("\n") + "\n\n" + L.perks_foot + "\n" + page };
  });
  return build(L.perks_name, events, stampNow());
}
/** One reminder every Monday for this week and next: deals that end that week, then the chosen city's regulars. */
export function dealsICS({ data, state = "", city = "", today = etToday(), page = "https://nowwhat.today/deals" }) {
  const L = data.L, mon = new Date(+today - ((today.getUTCDay() + 6) % 7) * DAY), events = [];
  const here = (d) => !d.cities || (city ? d.cities.includes(city) : state ? d.cities.some((c) => data.cities[c] === state) : false);
  const line = (d) => "• " + d.title + " (" + d.card + ")" + (d.ends ? " — " + fill(L.ends, { date: nice(d.ends, data.lang) }) : "");
  for (const w of [0, 1]) {
    const start = new Date(+mon + w * 7 * DAY), s = iso(start), e = iso(new Date(+start + 6 * DAY)), t = iso(today);
    const live = data.deals.filter((d) => here(d) && (!d.ends || d.ends >= (w ? s : t)));
    const ending = live.filter((d) => d.ends && d.ends <= e).sort((a, b) => a.ends.localeCompare(b.ends));
    const local = live.filter((d) => d.cities && !ending.includes(d));
    const rest = live.filter((d) => !d.cities && !ending.includes(d)).slice(0, 8);
    if (!live.length) continue;
    const parts = [[L.ending, ending], [L.local, local], [L.more, rest]].filter((x) => x[1].length).map(([h, l]) => h + "\n" + l.map(line).join("\n"));
    events.push({ uid: "deals-" + s + (city || state ? "-" + (city || state).toLowerCase() : ""), day: start, url: page,
      title: ending.length ? fill(L.deals_title, { n: ending.length }) : L.deals_title0, text: parts.join("\n\n") + "\n\n" + page });
  }
  return build(L.deals_name, events, stampNow());
}
/** Shared query-string handling for the live links: ?c=csr,amexplat&a=csr:0305 · ?state=NY&city=nyc */
export function perksFromQuery(q, data) {
  const cards = [...new Set((q.get("c") || "").split(","))].filter((c) => Object.hasOwn(data.cards, c)), anniv = {};
  for (const p of (q.get("a") || "").split(",")) { const m = p.match(/^(\w+):((?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01]))$/); if (m && cards.includes(m[1])) anniv[m[1]] = m[2]; }
  return { cards, anniv };
}
/** Browser only: hand the finished file to the visitor. */
export function save(name, text) {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "text/calendar;charset=utf-8" })); a.download = name;
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4);
}
