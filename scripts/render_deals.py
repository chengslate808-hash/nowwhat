"""NowDeals: renders public/deals.html from data/deals.json (run in the hourly job, so expired deals drop off on their own).

data/deals.json is refreshed twice a week by the "NowDeals refresh" scheduled task. Static HTML on purpose:
search engines and AI answers can read every deal without running JavaScript.
"""
import html, json, os
from datetime import datetime, timedelta, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC, OUT = os.path.join(ROOT, "data", "deals.json"), os.path.join(ROOT, "public", "deals.html")
BASE = "https://nowwhat.today"
e = lambda s: html.escape(str(s or ""), quote=True)


def et_today():  # good enough for a date cut-off: US Eastern without the DST edge hour
    now = datetime.now(timezone.utc)
    off = 4 if 3 <= now.month <= 10 else 5
    return (now - timedelta(hours=off)).date()


def fmt(d):
    return d.strftime("%b %-d")


def ends_pill(s, today):
    if not s:
        return '<span class="pill">Ongoing</span>'
    d = datetime.strptime(s, "%Y-%m-%d").date()
    left = (d - today).days
    cls = "red" if left <= 2 else "amber" if left <= 7 else ""
    txt = "Ends today" if left == 0 else "Ends tomorrow" if left == 1 else "Ends " + fmt(d)
    return f'<span class="pill {cls}">{txt}</span>'


def link(u, label="Details"):
    return f' <a class="src" href="{e(u)}" target="_blank" rel="noopener nofollow">{label} →</a>' if str(u or "").startswith("https://") else ""


GROUPS = [
    ("food", "Free food & restaurant deals", "National chains. Most need the chain's app or a promo code."),
    ("anyone", "Anyone can use", "Payment promos (PayPal, Paze, Apple Pay and more) that don't need a specific card."),
]


def main():
    data = json.load(open(SRC))
    today = et_today()
    live = lambda x: not x.get("ends") or x["ends"] >= today.isoformat()
    # NowDeals is for everyone: card-specific offers and points bonuses live in NowPerks, matched to the visitor's cards
    deals = sorted([d for d in data.get("deals", []) if live(d) and d.get("kind") in ("food", "anyone")], key=lambda d: d.get("ends") or "9999")
    n_card = sum(1 for d in data.get("deals", []) if live(d) and d.get("kind") == "card")
    bonuses = sorted([b for b in data.get("bonuses", []) if live(b)], key=lambda b: b.get("ends") or "9999")
    updated = datetime.strptime(data.get("updated", today.isoformat()), "%Y-%m-%d").date()

    def row(d):
        chips = (f'<span class="chip">{e(d.get("card"))}</span>' if d.get("card") else "") + ('<span class="chip warn">Targeted</span>' if d.get("targeted") else "")
        return (f'<li class="deal" data-k="{e(d.get("kind"))}"><div class="dmain"><div class="dt"><span class="name">{e(d.get("title"))}</span>{chips}</div>'
                f'<div class="how">{e(d.get("how"))}{link(d.get("source"))}</div></div>'
                f'<div class="dright"><span class="val">{e(d.get("value"))}</span>{ends_pill(d.get("ends"), today)}</div></li>')

    secs = []
    for k, title, sub in GROUPS:
        g = [d for d in deals if d.get("kind") == k]
        if g:
            secs.append(f'<section class="grp" data-k="{k}"><h2>{e(title)} <span class="n">{len(g)}</span></h2><p class="sub">{e(sub)}</p><ol class="deals">{"".join(row(d) for d in g)}</ol></section>')
    if False:
        rows = "".join(
            f'<li class="deal"><div class="dmain"><div class="dt"><span class="name">{e(b.get("partner"))}</span><span class="chip">{e(b.get("program"))}</span></div>'
            f'<div class="how">{e(b.get("note"))}{" · " + e(b.get("ratio")) if b.get("ratio") else ""}{link(b.get("source"))}</div></div>'
            f'<div class="dright"><span class="val">+{e(b.get("bonus"))}%</span>{ends_pill(b.get("ends"), today)}</div></li>' for b in bonuses)
        secs.append(f'<section class="grp" data-k="points"><h2>Points transfer bonuses <span class="n">{len(bonuses)}</span></h2><p class="sub">Extra airline miles or hotel points when you move credit card points to a partner. Transfers can\'t be undone, so only move points for a booking you can actually make.</p><ol class="deals">{rows}</ol></section>')
    if not secs:
        secs.append('<p class="empty">No live deals right now. The list refreshes twice a week.</p>')

    n_food = sum(d.get("kind") == "food" for d in deals)
    soon = [d for d in deals if d.get("ends") and (datetime.strptime(d["ends"], "%Y-%m-%d").date() - today).days <= 2]
    title = "NowDeals — free food and promos anyone can use today"
    desc = f"{len(deals)} live US deals as of {fmt(today)}: {n_food} free-food and restaurant deals at national chains, plus payment promos anyone can use. No special card needed. Updated twice a week."
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + "/deals", "url": BASE + "/deals", "name": "NowDeals", "description": desc, "inLanguage": "en", "dateModified": updated.isoformat(),
         "isPartOf": {"@id": BASE + "/#website"}, "about": "Restaurant deals, free food and payment promotions in the United States",
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(deals), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": f'{d.get("title")} ({d.get("card") or ""}, {d.get("value") or ""})', **({"url": d["source"]} if str(d.get("source", "")).startswith("https://") else {})}
             for i, d in enumerate(deals[:40])]}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NowWhat", "item": BASE + "/"},
                                                        {"@type": "ListItem", "position": 2, "name": "NowDeals", "item": BASE + "/deals"}]}]}
    chips = "".join(f'<button data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{lab}</button>' for k, lab in
                    [("all", "All"), ("food", "Free food"), ("anyone", "Anyone can use")])
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}/deals"><meta name="theme-color" content="#121212">
<meta property="og:title" content="NowDeals — deals you can use today"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}/deals"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon-180.png"><link rel="preload" href="/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{{font-family:"Newsreader";src:url(/fonts/newsreader.woff2) format("woff2");font-weight:200 800;font-display:swap}}
@font-face{{font-family:"Franklin";src:url(/fonts/franklin.woff2) format("woff2");font-weight:100 900;font-display:swap}}
:root{{--bg:#121212;--tx:#ececea;--mut:#9b9b97;--line:#2e2e2c;--rule:#ececea;--acc:#ff6b5e;--up:#46c27a;--amb:#e8b44a;--serif:"Newsreader",Georgia,serif;--sans:"Franklin","Helvetica Neue",Arial,sans-serif;color-scheme:dark}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{background:var(--bg);color:var(--tx);font:15px/1.5 var(--sans);max-width:900px;margin:auto;padding:0 20px 40px;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}.top{{display:flex;align-items:baseline;gap:18px;flex-wrap:wrap;padding:14px 0 10px;border-bottom:3px double var(--rule)}}
.logo{{font:700 28px/1 var(--serif);letter-spacing:-.02em;text-decoration:none}}.nav{{display:flex;gap:16px;font-size:14px;margin-inline-start:auto}}.nav a{{color:var(--mut);text-decoration:none}}.nav a.on{{color:var(--tx);font-weight:600}}
h1{{font:700 clamp(34px,6vw,52px)/1.05 var(--serif);letter-spacing:-.02em;margin:26px 0 8px}}.lede{{font:400 19px/1.4 var(--serif);color:var(--tx);max-width:60ch}}.meta{{font-size:13px;color:var(--mut);margin:10px 0 18px}}
.filters{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px;position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:2}}
.filters button{{font:600 13px var(--sans);color:var(--mut);background:none;border:1px solid var(--line);padding:7px 12px;cursor:pointer}}.filters button[aria-pressed="true"]{{background:var(--tx);color:var(--bg);border-color:var(--tx)}}
.grp{{border-top:2px solid var(--rule);padding-top:10px;margin-top:26px}}.grp h2{{font:700 16px var(--sans)}}.grp h2 .n{{font-weight:400;color:var(--mut);font-size:13px}}.sub{{font-size:13px;color:var(--mut);margin:2px 0 6px}}
.deals{{list-style:none}}.deal{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:16px;padding:14px 0;border-top:1px solid var(--line)}}.deal:first-child{{border-top:0}}
.dt{{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}}.name{{font:600 18px/1.3 var(--serif)}}
.chip{{font-size:11px;font-weight:600;color:var(--mut);border:1px solid var(--line);padding:1px 7px;white-space:nowrap}}.chip.warn{{color:var(--amb);border-color:var(--amb)}}
.how{{font-size:13.5px;color:var(--mut);margin-top:4px}}.src{{color:var(--tx);font-weight:600;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}}
.dright{{display:flex;flex-direction:column;align-items:flex-end;gap:6px;text-align:right}}.val{{font:700 20px var(--serif);white-space:nowrap}}
.pill{{font-size:12px;color:var(--mut);white-space:nowrap}}.pill.red{{color:var(--acc);font-weight:600}}.pill.amber{{color:var(--amb)}}
.callout{{border:1px solid var(--line);padding:14px 16px;margin-top:30px;font-size:14px}}.callout b{{font-family:var(--serif);font-size:17px}}
.empty{{color:var(--mut);padding:20px 0}}footer{{margin-top:36px;padding-top:12px;border-top:1px solid var(--rule);font-size:12px;color:var(--mut);line-height:1.6}}
@media(max-width:600px){{body{{padding:0 16px 32px}}.deal{{gap:10px}}.name{{font-size:17px}}.val{{font-size:18px}}}}
</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
</head><body>
<div class="top"><a class="logo" href="/">NowWhat</a><nav class="nav"><a href="/">News</a><a href="/deals" class="on">NowDeals</a><a href="/perks">NowPerks</a></nav></div>
<main>
<h1>NowDeals</h1>
<p class="lede">The best deals you can use today: free food at national chains and promos anyone can use. No special credit card needed.</p>
<p class="meta">{len(deals)} live deals{f" · {len(soon)} ending in the next 2 days" if soon else ""} · United States · updated {fmt(updated)}, expired deals removed hourly</p>
<div class="filters" role="group" aria-label="Filter deals">{chips}</div>
{"".join(secs)}
<div class="callout"><b>Have a rewards credit card?</b> NowPerks shows {n_card} card offers and {len(bonuses)} points bonuses running now, matched to the cards you carry, plus every statement credit and its deadline. <a class="src" href="/perks">Open NowPerks →</a></div>
</main>
<footer>NowWhat isn't affiliated with any brand or card issuer listed here and isn't paid for these listings. Deals change fast: check the app, the offer terms or the linked source before you buy. Card offers usually have to be added in your card's app first. Not financial advice. · <a href="/">NowWhat</a> · <a href="/about">About</a> · <a href="/privacy">Privacy</a></footer>
<script>
const bs=[...document.querySelectorAll('.filters button')];
bs.forEach(b=>b.onclick=()=>{{const f=b.dataset.f;bs.forEach(x=>x.setAttribute('aria-pressed',x===b));
  document.querySelectorAll('.grp').forEach(g=>g.hidden=f!=='all'&&g.dataset.k!==f);try{{localStorage.setItem('nw-deals-f',f)}}catch(e){{}}}});
try{{const f=localStorage.getItem('nw-deals-f');const b=bs.find(x=>x.dataset.f===f);if(b&&f!=='all')b.click()}}catch(e){{}}
</script>
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "e1a3477b0d094818bdf91bd6df95ac94"}}'></script>
</body></html>
"""
    open(OUT, "w").write(page)
    print(f"deals page: {len(deals)} deals, {len(bonuses)} bonuses")


def perks():
    """NowPerks: public/perks.html from scripts/perks_template.html + data/perks.json (+ a plain list of every credit for crawlers)."""
    p = json.load(open(os.path.join(ROOT, "data", "perks.json")))
    cyc = {"month": "every month", "quarter": "every quarter", "half": "every 6 months", "year": "every calendar year",
           "anniv": "every card year", "once": "one-time", "qact": "every quarter (activation)"}
    blocks = []
    for cid, c in p["CARDS"].items():
        items = [x for x in p["CREDITS"] if x["card"] == cid]
        lis = "".join(f'<li><b>{e(x["name"])}</b>{" — $" + str(x["amt"]) if x.get("amt") else ""}, {e(x.get("every") or cyc.get(x["cycle"], ""))}. {e(x.get("how"))}</li>' for x in items)
        note = f'<li>{e(p.get("CARD_NOTES", {}).get(cid))}</li>' if p.get("CARD_NOTES", {}).get(cid) else ""
        blocks.append(f'<h3>{e(c["name"])} ({e(c["fee"])}/yr)</h3><ul>{lis}{note}</ul>')
    upd = datetime.strptime(p.get("updated", "2026-12-24"), "%Y-%m-%d").date()
    t = open(os.path.join(ROOT, "scripts", "perks_template.html")).read()
    t = t.replace("__STATIC__", "".join(blocks)).replace("__UPDATED__", upd.strftime("%b %-d, %Y"))
    d = json.load(open(SRC))
    today = et_today().isoformat()
    live = lambda x: not x.get("ends") or x["ends"] >= today
    p = dict(p, OFFERS=[x for x in d.get("deals", []) if x.get("kind") == "card" and live(x)],
             BONUSES=[x for x in d.get("bonuses", []) if live(x)], OFFERS_UPDATED=d.get("updated"))
    t = t.replace("__DATA__", json.dumps(p, ensure_ascii=False).replace("</", "<\\/"))
    open(os.path.join(ROOT, "public", "perks.html"), "w").write(t)
    print(f"perks page: {len(p['CARDS'])} cards, {len(p['CREDITS'])} credits")


if __name__ == "__main__":
    main()
    perks()
