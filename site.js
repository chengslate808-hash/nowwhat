// Server-rendered pages for search engines and AI answer engines (they mostly don't run JavaScript).
// Home pages: /, /zh/, /es/, /hi/, /ar/  ·  Archive: /day/, /day/YYYY-MM-DD (+ language prefixes)
// Also: /sitemap.xml and /feed.xml (RSS of daily summaries).

export const LANGS = ["en", "zh", "es", "hi", "ar"];
export const BASE = "https://nowwhat.today";
const LOCALE = { en: "en-US", zh: "zh-CN", es: "es", hi: "hi-IN", ar: "ar" };
const OG_LOCALE = { en: "en_US", zh: "zh_CN", es: "es_ES", hi: "hi_IN", ar: "ar_AR" };
const LANG_NAME = { en: "English", zh: "中文", es: "Español", hi: "हिन्दी", ar: "العربية" };

export const pre = (l) => (l === "en" ? "" : "/" + l);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pick = (lang, tr, en) => (lang !== "en" && tr && tr[lang]) || en;
const ld = (o) => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, "\\u003c")}</script>`;
const alternates = (path) =>
  LANGS.map((l) => `<link rel="alternate" hreflang="${l}" href="${BASE}${pre(l)}${path}">`).join("") +
  `<link rel="alternate" hreflang="x-default" href="${BASE}${path}">`;
const fmtDate = (lang, d) => new Intl.DateTimeFormat(LOCALE[lang], { dateStyle: "long", timeZone: "UTC" }).format(new Date(d + "T12:00:00Z"));
const fmtTime = (lang, iso) => new Intl.DateTimeFormat(LOCALE[lang], { hour: "numeric", minute: "2-digit", timeZone: "UTC" }).format(new Date(iso)) + " UTC";

const ORG = { "@type": "Organization", "@id": BASE + "/#org", name: "nowwhat", url: BASE + "/",
  logo: { "@type": "ImageObject", url: BASE + "/icon-512.png", width: 512, height: 512 }, email: "hello@nowwhat.today" };
const SITE = { "@type": "WebSite", "@id": BASE + "/#website", name: "nowwhat", alternateName: "nowwhat.today", url: BASE + "/",
  inLanguage: LANGS, publisher: { "@id": BASE + "/#org" } };

// ---------- shared: translations live in index.html (one source for browser + server) ----------
let I18N = null;
export async function getTemplate(env) {
  const html = await (await env.ASSETS.fetch(new Request(BASE + "/"))).text();
  if (!I18N) I18N = JSON.parse(html.match(/<script type="application\/json" id="i18n">([\s\S]*?)<\/script>/)[1].replace(/<\\\//g, "</"));
  return html;
}
const tt = (lang) => (k) => (I18N?.[k] && (I18N[k][lang] || I18N[k].en)) || k;

// ---------- good news + world briefing (shared by home and day pages) ----------
function goodHtml(lang, g, tag = "a") {
  return (g?.items || []).map((x) => {
    const tx = (lang !== "en" && x.tr?.[lang]) || { t: x.title, w: x.why };
    return `<li><a href="${esc(x.url)}" target="_blank" rel="noopener" dir="auto">${esc(tx.t)}</a><p dir="auto">${esc(tx.w)}</p><small>${esc(x.source)}</small></li>`;
  }).join("");
}
function briefHtml(lang, b, t) {
  return (b?.items || []).map((x) => `<li><b>${esc(t(x.area))}</b><span dir="auto">${esc(pick(lang, x.tr, x.text))}</span> <span class="src">${(x.links || [])
    .map((l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.source)}</a>`).join(" · ")}</span></li>`).join("");
}

// ---------- home page ----------
export async function renderHome(env, lang, live, data, opts = {}) {
  const html = await getTemplate(env);
  const t = tt(lang);
  const pk = opts.pick; // shareable Today's Picks page: /pick/YYYY-MM-DD
  const path = pk ? `/pick/${pk.date}` : "/";
  const url = BASE + pre(lang) + path;
  const pkQ = (q) => (lang !== "en" && q.tr?.[lang]?.q) || q.q;
  const pageTitle = pk ? `${t("picks")} · ${fmtDate(lang, pk.date)} — NowWhat` : t("title");
  const ogImg = pk?.img || BASE + "/og.png";
  const heads = live.headlines || data.headlines || [];
  const sum = [live.summary, data.summary].filter((x) => x?.text).sort((a, b) => new Date(b.at) - new Date(a.at))[0];
  const sumText = sum ? pick(lang, sum.tr, sum.text) : "";
  const updated = live.updated || data.updated || new Date().toISOString();
  const a = (u, txt, st = "") => `<a href="${esc(u)}" target="_blank" rel="noopener" dir="auto"${st}>${esc(txt)}</a>`;

  const good = live.good, brief = null;
  const news = heads.map((h) => `<li><div>${a(h.url, pick(lang, h.tr, h.title))}<div class="mut">${esc(h.source)}${h.also?.length ? " · " + esc(t("also")) + " " + h.also.map(esc).join(", ") : ""}</div></div></li>`).join("");
  const bets = (live.bets || data.bets || []).map((b) => `<li>${a(b.url, b.q, ' style="flex:1"')}<span class="r"><b style="color:var(--tx)">${b.yes}%</b> ${esc(b.outcome === "Yes" ? t("Yes") : b.outcome)}</span></li>`).join("");
  const tr = data.trending || [], mx = Math.max(1, ...tr.map((w) => w.views));
  const wiki = tr.map((w) => `<li><div style="flex:1;min-width:0">${a(w.url, w.title, ' style="display:block"')}<div class="bar"><i style="width:${(w.views / mx) * 100}%"></i></div></div><span class="r">${Math.round(w.views / 1e3)}k</span></li>`).join("");
  const gsearch = (data.searches || []).map((x, i) => `<li><span class="n">${i + 1}</span><div style="flex:1;min-width:0">${a(x.url, x.term, ' style="display:block"')}${x.story ? `<a class="st" href="${esc(x.story.url)}" target="_blank" rel="noopener" dir="auto">${esc(x.story.title)}${x.story.source ? " · " + esc(x.story.source) : ""}</a>` : ""}</div><span class="r">${esc(x.traffic)}</span></li>`).join("");
  const xtrend = (data.xtrends || []).map((x, i) => `<li><span class="n">${i + 1}</span><div style="flex:1;min-width:0">${a(x.url, x.term, ' style="display:block"')}${x.story ? `<a class="st" href="${esc(x.story.url)}" target="_blank" rel="noopener" dir="auto">${esc(x.story.title)}${x.story.source ? " · " + esc(x.story.source) : ""}</a>` : ""}</div><span class="r">${esc(x.posts || "")}</span></li>`).join("");
  const apps = ((data.apps || {}).grossing || []).slice(0, 10).map((x, i) => `<li><span class="mut">${i + 1}</span><img src="${esc(x.icon)}" alt="" loading="lazy" width="28" height="28">${a(x.on?.ios || x.on?.android, x.name)}<span class="r"></span></li>`).join("");

  const graph = { "@context": "https://schema.org", "@graph": [ORG, SITE, {
    "@type": "WebPage", "@id": url, url, name: t("title"), description: t("desc"), inLanguage: lang,
    isPartOf: { "@id": BASE + "/#website" }, dateModified: updated, ...(sumText ? { abstract: sumText } : {}),
    primaryImageOfPage: { "@type": "ImageObject", url: BASE + "/og.png" },
    speakable: { "@type": "SpeakableSpecification", cssSelector: ["#sum", "#news"] },
    mainEntity: { "@type": "ItemList", name: t("top5"), itemListOrder: "https://schema.org/ItemListOrderDescending",
      numberOfItems: heads.length,
      itemListElement: heads.map((h, i) => ({ "@type": "ListItem", position: i + 1, name: pick(lang, h.tr, h.title), url: h.url })) },
    ...(good?.items?.length ? { hasPart: [{ "@type": "ItemList", name: t("good"), itemListElement: good.items.map((x, i) => ({
      "@type": "ListItem", position: i + 1, name: ((lang !== "en" && x.tr?.[lang]) || { t: x.title }).t, url: x.url })) }] } : {}),
  }] };

  const pkDesc = pk ? (pk.qs.length ? pk.qs.map(pkQ).join(" · ") + " — " : "") + t("brag") : "";
  const head = `<link rel="canonical" href="${url}">${alternates(path)}
<meta property="og:url" content="${url}"><meta property="og:type" content="website"><meta property="og:site_name" content="nowwhat">
<meta property="og:locale" content="${OG_LOCALE[lang]}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:title" content="${esc(pageTitle)}"><meta name="twitter:description" content="${esc(pkDesc || sumText || t("desc"))}"><meta name="twitter:image" content="${ogImg}">
<link rel="alternate" type="application/rss+xml" title="nowwhat" href="${BASE}${pre(lang)}/feed.xml">
${ld(graph)}<script>window.__LANG__=${JSON.stringify(lang)}${pk ? ";window.__PICK__=" + JSON.stringify({ date: pk.date }).replace(/</g, "\\u003c") : ""}</script>`;

  const rw = new HTMLRewriter()
    .on("html", { element: (e) => { e.setAttribute("lang", lang); e.setAttribute("dir", lang === "ar" ? "rtl" : "ltr"); } })
    .on("title", { element: (e) => e.setInnerContent(pageTitle) })
    .on('meta[name="description"]', { element: (e) => e.setAttribute("content", t("desc")) })
    .on('meta[property="og:title"]', { element: (e) => e.setAttribute("content", pageTitle) })
    .on('meta[property="og:description"]', { element: (e) => e.setAttribute("content", pkDesc || sumText || t("desc")) })
    .on('meta[property="og:image"]', { element: (e) => e.setAttribute("content", ogImg) })
    .on("head", { element: (e) => e.append(head, { html: true }) })
    .on("[data-t]", { element: (e) => { const k = e.getAttribute("data-t"); if (I18N?.[k]) e.setInnerContent(t(k)); } })
    .on("#hero", { element: (e) => { if (sumText || brief?.items?.length) e.removeAttribute("hidden"); } })
    .on("#goodcard", { element: (e) => { if (good?.items?.length) e.removeAttribute("hidden"); } })
    .on("#good", { element: (e) => e.setInnerContent(goodHtml(lang, good), { html: true }) })
    .on("#sum", { element: (e) => e.setInnerContent(sumText) })
    .on("#sumat", { element: (e) => sum && e.setInnerContent(t("updated") + " " + fmtTime(lang, sum.at)) })
    .on("#upd", { element: (e) => e.setInnerContent(fmtTime(lang, updated)) })
    .on("#news", { element: (e) => e.setInnerContent(news, { html: true }) })
    .on("#bets", { element: (e) => e.setInnerContent(bets, { html: true }) })
    .on("#gsearch", { element: (e) => e.setInnerContent(gsearch, { html: true }) })
    .on("#xtrend", { element: (e) => e.setInnerContent(xtrend, { html: true }) })
    .on("#trtabs", { element: (e) => { if (!xtrend) e.setAttribute("hidden", ""); } })
    .on("#wiki", { element: (e) => e.setInnerContent(wiki, { html: true }) })
    .on("#apps", { element: (e) => e.setInnerContent(apps, { html: true }) })
    .on("#archlink", { element: (e) => e.setAttribute("href", pre(lang) + "/day/") })
    .on("#langs", { element: (e) => e.setInnerContent(LANGS.map((l) => `<a class="${l === lang ? "on" : ""}" lang="${l}" hreflang="${l}" href="${pre(l)}/">${LANG_NAME[l]}</a>`).join(""), { html: true }) });
  return rw.transform(new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=30" } }));
}

// ---------- archive pages ----------
const PAGE_CSS = `@font-face{font-family:"Newsreader";src:url(/fonts/newsreader.woff2) format("woff2");font-weight:200 800;font-display:swap}@font-face{font-family:"Franklin";src:url(/fonts/franklin.woff2) format("woff2");font-weight:100 900;font-display:swap}:root{--bg:#121212;--card:#1c1c1b;--line:#2e2e2c;--tx:#ececea;--mut:#9b9b97;--acc:#ff6b5e;--rule:#ececea;--serif:"Newsreader","Noto Serif SC","Songti SC",Georgia,serif;--sans:"Franklin","Helvetica Neue",Arial,"PingFang SC",sans-serif;color-scheme:dark}*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--tx);font:17px/1.6 var(--serif);max-width:760px;margin:auto;padding:0 20px 32px}
a{color:inherit;text-underline-offset:2px}header{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap;padding:14px 0 10px;border-bottom:3px double var(--rule);margin-bottom:28px;font-family:var(--sans)}
.logo{font:700 30px/1 var(--serif);letter-spacing:-.02em;text-decoration:none}.logo b{font-weight:inherit;color:inherit}
.langs{margin-inline-start:auto;display:flex;gap:12px;flex-wrap:wrap;font-size:13px}.langs a{color:var(--mut);text-decoration:none}.langs a.on{color:var(--tx);font-weight:600}
h1{font:700 clamp(28px,4.5vw,40px)/1.15 var(--serif);letter-spacing:-.02em;margin-bottom:18px}
h2{font:700 15px var(--sans);border-top:2px solid var(--rule);padding-top:8px;margin:32px 0 10px}
.lead{font-size:21px;line-height:1.45;font-weight:500;padding-bottom:18px;border-bottom:1px solid var(--line)}
ol,ul{list-style:none}li{padding:12px 0;border-top:1px solid var(--line)}li:first-child{border:0}.mut{color:var(--mut);font:13px/1.5 var(--sans)}
.st a{font-weight:600;text-decoration:none;font-size:19px;line-height:1.3}.st a:hover{text-decoration:underline}
.good li,.brief li{padding:12px 0;border-top:1px solid var(--line)}.good li:first-child,.brief li:first-child{border:0}
.good a{font-weight:600;text-decoration:none}.good p{color:var(--mut);font:14px/1.5 var(--sans);margin-top:4px}.good small,.brief .src{font:italic 12px var(--sans);color:var(--mut)}
.pk li{padding:12px 0;border-top:1px solid var(--line)}.pk li:first-child{border:0}.pk span{font-weight:600}.pk b{font-weight:700}
.brief b{display:block;font:700 11px var(--sans);text-transform:uppercase;letter-spacing:.06em;color:var(--acc)}.brief .src a{color:var(--mut)}
nav.pn{display:flex;justify-content:space-between;gap:12px;margin-top:32px;font:14px var(--sans)}footer{margin-top:40px;padding-top:12px;border-top:1px solid var(--rule);color:var(--mut);font:13px var(--sans)}`;

function shell(lang, { title, desc, path, body, graph }) {
  const t = tt(lang);
  return `<!doctype html><html lang="${lang}" dir="${lang === "ar" ? "rtl" : "ltr"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title)}</title><meta name="description" content="${esc(desc)}"><link rel="canonical" href="${BASE}${pre(lang)}${path}">${alternates(path)}
<meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${BASE}${pre(lang)}${path}">
<meta property="og:type" content="article"><meta property="og:site_name" content="nowwhat"><meta property="og:locale" content="${OG_LOCALE[lang]}"><meta property="og:image" content="${BASE}/og.png">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#000080"><link rel="apple-touch-icon" href="/icon-180.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="alternate" type="application/rss+xml" title="nowwhat" href="${BASE}${pre(lang)}/feed.xml">
<style>${PAGE_CSS}</style><link rel="stylesheet" href="/retro.css?v=4">${ld(graph)}</head><body>
<header><a class="logo" dir="ltr" href="${pre(lang)}/">NowWhat</a><span class="mut"><a href="${pre(lang)}/">${esc(t("live"))} →</a></span>
<nav class="langs">${LANGS.map((l) => `<a class="${l === lang ? "on" : ""}" lang="${l}" hreflang="${l}" href="${pre(l)}${path}">${LANG_NAME[l]}</a>`).join("")}</nav></header>
${body}
<footer><a href="${pre(lang)}/day/">${esc(t("archive"))}</a> · <a href="/about">${esc(t("about"))}</a> · <a href="/privacy">${esc(t("privacy"))}</a></footer><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "e1a3477b0d094818bdf91bd6df95ac94"}'></script>
</body></html>`;
}

function picksHtml(lang, pk, t) {
  if (!pk?.qs?.length) return "";
  const L = (q, k) => (lang !== "en" && q.tr?.[lang]?.[k]) || q[k];
  return `<h2>${esc(t("picks"))}</h2><ol class="pk">${pk.qs.map((q) => {
    const n = pk.n?.[q.id] || [0, 0], tot = n[0] + n[1], pa = tot ? Math.round((n[0] / tot) * 100) : null;
    const res = q.res === "void" ? esc(t("void")) : q.res ? `${esc(t("result"))}: <b dir="auto">${esc(L(q, q.res))}</b>` : esc(t("pending"));
    return `<li><span dir="auto">${esc(L(q, "q"))}</span><div class="mut">${q.pct != null ? `${esc(t("market"))}: ${esc(L(q, "a"))} ${q.pct}% · ${esc(L(q, "b"))} ${100 - q.pct}%` : esc(t("noMarket"))}` +
      `${pa != null ? ` · ${esc(t("crowd"))}: ${pa}% ${esc(L(q, "a"))} (${tot})` : ""} · ${res}</div></li>`;
  }).join("")}</ol><p class="mut"><a href="${pre(lang)}/#picks">${esc(t("todayLink"))}</a></p>`;
}

export function renderDay(lang, rec, days, picks) {
  const t = tt(lang);
  const date = fmtDate(lang, rec.date);
  const title = t("dayTitle").replace("{date}", date);
  const path = `/day/${rec.date}`;
  const last = rec.summaries[rec.summaries.length - 1];
  const lead = rec.brief ? pick(lang, rec.brief.tr, rec.brief.text) : last ? pick(lang, last.tr, last.text) : "";
  const stories = Object.entries(rec.stories || {}).map(([url, s]) => ({ url, ...s }))
    .sort((a, b) => b.cov - a.cov || a.first.localeCompare(b.first)).slice(0, 25);
  const idx = days.findIndex((d) => d.d === rec.date);
  const prev = idx > 0 ? days[idx - 1].d : null, next = idx >= 0 && idx < days.length - 1 ? days[idx + 1].d : null;
  const body = `<main><h1>${esc(title)}</h1>
${lead ? `<h2>${esc(t("dayLead"))}</h2><p class="lead" id="lead" dir="auto">${esc(lead)}</p>` : ""}
<h2>${esc(t("dayStories"))}</h2><ol class="st">${stories.map((s) => `<li><a href="${esc(s.url)}" rel="noopener" dir="auto">${esc(pick(lang, s.tr, s.t))}</a><div class="mut">${esc(s.src)} · ${s.cov} ${esc(t("outlets"))} · ${esc(fmtTime(lang, s.first))}</div></li>`).join("")}</ol>
${picksHtml(lang, picks, t)}
${rec.good?.items?.length ? `<h2>${esc(t("good"))}</h2><ol class="good">${goodHtml(lang, rec.good)}</ol>` : ""}
${rec.summaries.length > 1 ? `<h2>${esc(t("dayThrough"))}</h2><ul>${rec.summaries.slice(0, -1).map((x) => `<li><div class="mut">${esc(fmtTime(lang, x.at))}</div>${esc(pick(lang, x.tr, x.text))}</li>`).join("")}</ul>` : ""}
<nav class="pn"><span>${prev ? `<a href="${pre(lang)}/day/${prev}">← ${esc(t("prev"))}</a>` : ""}</span><span>${next ? `<a href="${pre(lang)}/day/${next}">${esc(t("next"))} →</a>` : ""}</span></nav></main>`;
  const graph = { "@context": "https://schema.org", "@graph": [ORG, SITE, {
    "@type": "Article", "@id": BASE + pre(lang) + path, headline: title, description: lead || t("archiveDesc"), inLanguage: lang,
    datePublished: rec.summaries[0]?.at || rec.date + "T00:00:00Z", dateModified: [rec.brief?.at, last?.at].filter(Boolean).sort().pop() || rec.date + "T23:59:59Z",
    articleBody: lead || undefined, wordCount: lead ? lead.split(/\s+/).length : undefined,
    author: { "@id": BASE + "/#org" }, publisher: { "@id": BASE + "/#org" }, image: BASE + "/og.png",
    mainEntityOfPage: BASE + pre(lang) + path, isPartOf: { "@id": BASE + "/#website" },
    speakable: { "@type": "SpeakableSpecification", cssSelector: ["h1", "#lead"] },
    citation: stories.slice(0, 10).map((s) => ({ "@type": "NewsArticle", headline: s.t, url: s.url, publisher: { "@type": "Organization", name: s.src } })),
  }, { "@type": "BreadcrumbList", itemListElement: [
    { "@type": "ListItem", position: 1, name: "nowwhat", item: BASE + pre(lang) + "/" },
    { "@type": "ListItem", position: 2, name: t("archive"), item: BASE + pre(lang) + "/day/" },
    { "@type": "ListItem", position: 3, name: date, item: BASE + pre(lang) + path }] }] };
  return shell(lang, { title: `${title} · nowwhat`, desc: lead || t("archiveDesc"), path, body, graph });
}

export function renderDayIndex(lang, days) {
  const t = tt(lang);
  const list = [...days].reverse();
  const body = `<main><h1>${esc(t("archive"))}</h1><p class="mut" style="margin-bottom:12px">${esc(t("archiveDesc"))}</p>
<ul class="st">${list.map((d) => `<li><a href="${pre(lang)}/day/${d.d}">${esc(t("dayTitle").replace("{date}", fmtDate(lang, d.d)))}</a>${d.s ? `<div class="mut" dir="auto">${esc(pick(lang, d.s.tr, d.s.text))}</div>` : ""}</li>`).join("")}</ul></main>`;
  const graph = { "@context": "https://schema.org", "@graph": [ORG, SITE, { "@type": "CollectionPage", "@id": BASE + pre(lang) + "/day/",
    name: t("archive"), description: t("archiveDesc"), inLanguage: lang, isPartOf: { "@id": BASE + "/#website" },
    mainEntity: { "@type": "ItemList", itemListElement: list.slice(0, 100).map((d, i) => ({ "@type": "ListItem", position: i + 1, url: BASE + pre(lang) + "/day/" + d.d })) } }] };
  return shell(lang, { title: `${t("archive")} · nowwhat`, desc: t("archiveDesc"), path: "/day/", body, graph });
}

export function renderNotFound(lang) {
  const t = tt(lang);
  return shell(lang, { title: "nowwhat", desc: t("desc"), path: "/day/", body: `<main><h1>${esc(t("notFound"))}</h1><p><a href="${pre(lang)}/day/">${esc(t("archive"))}</a></p></main>`,
    graph: { "@context": "https://schema.org", "@graph": [ORG, SITE] } });
}

// ---------- sitemap + RSS ----------
export function renderSitemap(days, pickDates = []) {
  const urls = [];
  const add = (path, lastmod, freq, prio) => urls.push(`<url><loc>${BASE}${path}</loc>${lastmod ? `<lastmod>${lastmod}</lastmod>` : ""}<changefreq>${freq}</changefreq><priority>${prio}</priority>` +
    LANGS.map((l) => `<xhtml:link rel="alternate" hreflang="${l}" href="${BASE}${pre(l)}${path.replace(/^\/(zh|es|hi|ar)(?=\/)/, "")}"/>`).join("") + `</url>`);
  const now = new Date().toISOString();
  for (const l of LANGS) add(pre(l) + "/", now, "always", "1.0");
  for (const l of LANGS) add(pre(l) + "/day/", now, "hourly", "0.7");
  for (const d of [...days].reverse()) for (const l of LANGS) add(`${pre(l)}/day/${d.d}`, d.at || d.d, "daily", "0.6");
  // shareable Today's Picks pages (one per game day, newest first)
  for (const d of [...pickDates].sort().reverse()) for (const l of LANGS) add(`${pre(l)}/pick/${d}`, d, "daily", "0.5");
  urls.push(`<url><loc>${BASE}/about</loc><changefreq>monthly</changefreq><priority>0.4</priority></url>`);
  for (const l of LANGS) add(pre(l) + "/deals", now.slice(0, 10), "daily", "0.8");
  for (const l of LANGS) add(pre(l) + "/perks", null, "weekly", "0.6");
  for (const l of LANGS) add(pre(l) + "/benefits", null, "weekly", "0.8");
  for (const l of LANGS) add(pre(l) + "/work", null, "weekly", "0.8");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">${urls.join("")}</urlset>`;
}

export function renderFeed(lang, days) {
  const t = tt(lang);
  const items = [...days].reverse().slice(0, 30).filter((d) => d.s).map((d) => {
    const link = `${BASE}${pre(lang)}/day/${d.d}`;
    return `<item><title>${esc(t("dayTitle").replace("{date}", fmtDate(lang, d.d)))}</title><link>${link}</link><guid isPermaLink="true">${link}</guid>` +
      `<pubDate>${new Date(d.at || d.d + "T23:59:00Z").toUTCString()}</pubDate><description>${esc(pick(lang, d.s.tr, d.s.text))}</description></item>`;
  }).join("");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>nowwhat — ${esc(t("archive"))}</title><link>${BASE}${pre(lang)}/</link>` +
    `<description>${esc(t("archiveDesc"))}</description><language>${lang}</language>${items}</channel></rss>`;
}
