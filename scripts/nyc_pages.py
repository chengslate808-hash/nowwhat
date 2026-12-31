"""NYC guides (/nyc and /nyc/<slug>): plain-English pages people search for, one topic each. Data: data/nyc.json (facts from official pages only).
English only. /nyc/food-deals is filled from data/deals.json, so it stays current with every hourly build. Rendered by render_deals.py."""
import json, os, re
from datetime import datetime, timedelta

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def weekdays(text):
    """Which days a weekly special runs (0 = Sunday, like JavaScript's getDay), read from its wording. [] = not a weekly special."""
    t = text.lower()
    if "daily" in t or "every day" in t or "any day" in t:
        return [0, 1, 2, 3, 4, 5, 6]
    if "weekday" in t or "monday to friday" in t:
        return [1, 2, 3, 4, 5]
    names = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    return [i for i, n in enumerate(names) if n in t]


def load(path):
    return json.load(open(path))


def render_all(data, deals, today, H, pub):
    e, BASE, fmt = H["e"], H["BASE"], H["fmt"]
    pages, by = data["pages"], {p["slug"]: p for p in data["pages"]}
    checked = datetime.strptime(data["checked"], "%Y-%m-%d").date()

    def md(s):  # **bold** and [text](url)
        s = e(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m[2]}"' + (' target="_blank" rel="noopener"' if m[2].startswith("http") else "") + f">{m[1]}</a>", s)

    def deal_li(d):
        end = f' <span class="mut">Ends {e(fmt(datetime.strptime(d["ends"], "%Y-%m-%d").date(), "en"))}</span>' if d.get("ends") else ""
        dd = weekdays(d["title"])
        return (f'<li data-d="{",".join(map(str, dd))}"><b>{e(d["card"])}</b>: {e(d["title"])} <span class="val">{e(H["honest_value"](d))}</span>{end}'
                f'<div class="how">{e(d["how"])} <a href="{e(d["source"])}" target="_blank" rel="noopener">Source</a></div></li>')

    def block(b):
        if "p" in b:
            return f"<p>{md(b['p'])}</p>"
        for k in ("ul", "ol"):
            if k in b:
                return f"<{k}>" + "".join(f"<li>{md(x)}</li>" for x in b[k]) + f"</{k}>"
        if "table" in b:
            t = b["table"]
            return ('<div class="tw"><table><thead><tr>' + "".join(f"<th>{e(x)}</th>" for x in t["head"]) + "</tr></thead><tbody>" +
                    "".join("<tr>" + "".join(f"<td>{md(c)}</td>" for c in r) + "</tr>" for r in t["rows"]) + "</tbody></table></div>")
        if "days" in b:
            return '<div class="days">' + "".join(f'<section data-d="{(i + 1) % 7}"><h3>{d}</h3><ul>' + "".join(f"<li>{md(x)}</li>" for x in xs) + "</ul></section>" for i, (d, xs) in enumerate(b["days"])) + "</div>"
        live = [d for d in deals if d["kind"] == "food" and (not d.get("ends") or d["ends"] >= today.isoformat())]
        if b["live"] == "local":
            g = [d for d in live if "nyc" in (d.get("cities") or [])]
        else:
            lim = (today + timedelta(days=10)).isoformat()
            g = sorted([d for d in live if not d.get("cities") and d.get("ends") and d["ends"] <= lim], key=lambda d: d["ends"])[:12]
        return '<ul class="dl">' + "".join(deal_li(d) for d in g) + "</ul>" if g else "<p>Nothing right now. Check back soon.</p>"

    def shell(title, desc, path, crumbs, body, ld, extra=""):
        canon = BASE + path
        graph = [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]}] + ld
        return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}"><meta name="theme-color" content="#000080">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="article"><meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<style>{H["DIR_CSS"]}main{{max-width:760px}}main p,main li,main td,main th{{font-size:15px;line-height:1.55}}main p{{margin:8px 0}}main ul,main ol{{margin:8px 0 8px 22px}}main li{{margin:4px 0}}
h1{{font-size:clamp(26px,4.4vw,38px)!important}}main h2{{font:700 20px Georgia,serif;color:#000080;margin:24px 0 4px;border-bottom:1px solid #b9b9b9;padding-bottom:3px}}main h3{{font:700 15px Verdana,sans-serif;margin:0 0 2px}}
.crumb{{font-size:12px;margin-top:8px}}.ans{{background:#ffffcc;border:1px solid #c9c27a;padding:10px 14px;margin:12px 0;font-weight:600}}
.tw{{overflow-x:auto}}table{{border-collapse:collapse;margin:8px 0;min-width:60%}}th,td{{border:1px solid #9a9a9a;padding:5px 10px;text-align:start;vertical-align:top}}th{{background:#000080;color:#fff;font-size:13px}}.facts th{{background:#eef0fa;color:#000;width:38%}}
.days section{{border:1px solid #b9b9b9;padding:8px 12px;margin:8px 0}}.now{{background:#ffffcc}}.now h3::after{{content:" · today";color:#cc0000}}
.dl{{list-style:none;margin-inline-start:0!important}}.dl li{{border-top:1px dotted #aaa;padding:8px 0;margin:0}}.dl .val{{color:#007a00;font-weight:700}}.dl .how{{font-size:13px;color:#444}}.dl li.now{{padding-inline:8px}}.dl li.now b:first-child::before{{content:"TODAY ";color:#cc0000;font-size:11px}}
.rel{{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}}.src{{font-size:12px}}.src li{{font-size:12px}}.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}}@media(max-width:600px){{.grid2{{grid-template-columns:1fr}}}}</style><link rel="stylesheet" href="/retro.css?v=5">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script></head><body>
<div class="top"><a class="logo" href="/" dir="ltr">NowWhat</a><nav class="nav"><a href="/">News</a>{"".join(f'<a href="/{k}">{n}</a>' for k, n in H["SECTIONS"])}</nav></div>
<main><nav class="crumb" aria-label="Breadcrumb">{" › ".join(f'<a href="{u}">{e(n)}</a>' for n, u in crumbs[:-1])} › {e(crumbs[-1][0])}</nav>
{body}</main>
<footer>NowWhat isn’t a government site and isn’t affiliated with any agency. Rules, amounts and dates change, so confirm on the official page before you act. Never pay anyone to apply for a public benefit. · <a href="/nyc">All NYC guides</a> · <a href="/about">About</a> · <a href="/privacy">Privacy</a></footer>
{extra}{H["beacon"]}
</body></html>
"""

    today_js = "<script>{const d=new Date().getDay();document.querySelectorAll('[data-d]').forEach(x=>{if(x.dataset.d.split(',').includes(String(d))&&x.dataset.d)x.classList.add('now')})}</script>\n"
    os.makedirs(os.path.join(pub, "nyc"), exist_ok=True)
    for p in pages:
        live = p["slug"] == "food-deals"
        day = today if live else checked
        facts = '<div class="tw"><table class="facts"><tbody>' + "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in p["facts"]) + "</tbody></table></div>" if p["facts"] else ""
        secs = "".join(f"<h2>{e(s['h'])}</h2>" + "".join(block(b) for b in s["body"]) for s in p["sections"])
        faq = "<h2>Questions people ask</h2>" + "".join(f"<h3 style='margin-top:12px'>{e(q)}</h3><p>{md(a)}</p>" for q, a in p["faq"])
        rel = '<h2>Related guides</h2><div class="rel">' + "".join(f'<a class="btn" href="/nyc/{r}">{e(by[r]["nav"])}</a>' for r in p["related"]) + '<a class="btn" href="/benefits">All benefits</a></div>'
        src = ('<h2>Where this comes from</h2><ul class="src">' + "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in p["sources"]) + "</ul>") if p["sources"] else ""
        body = f'<h1>{e(p["h1"])}</h1><p class="meta">{"Updated" if live else "Checked"} {e(fmt(day, "en", True))}</p><p class="ans">{md(p["answer"])}</p>{facts}{secs}{faq}{rel}{src}'
        plain = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s).replace("**", "")
        ld = [{"@type": "Article", "headline": p["h1"], "description": p["desc"], "dateModified": day.isoformat(), "mainEntityOfPage": f'{BASE}/nyc/{p["slug"]}', "inLanguage": "en", "author": {"@id": BASE + "/#org"}, "publisher": {"@type": "Organization", "@id": BASE + "/#org", "name": "NowWhat", "url": BASE}},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in p["faq"]]}]
        open(os.path.join(pub, "nyc", p["slug"] + ".html"), "w").write(shell(p["title"], p["desc"], "/nyc/" + p["slug"], [("NowWhat", "/"), ("New York City", "/nyc"), (p["nav"], "/nyc/" + p["slug"])], body, ld, today_js))
    cats = list(dict.fromkeys(p["cat"] for p in pages))
    title, desc = "Free and Cheap Things in NYC: Plain-English Guides", "Short, plain guides to what New Yorkers can get free or cheap: museums, transit, heating help, rent help, child care, gyms and food deals. Checked against official sources."
    body = (f'<h1>Your front page for New York</h1><p class="ans">Short guides to what New Yorkers can get free or cheap, checked against official sources {e(fmt(checked, "en", True))}.</p><div class="grid2">' +
            "".join(f"<section><h2>{e(c)}</h2><ul>" + "".join(f'<li><a href="/nyc/{p["slug"]}">{e(p["h1"])}</a></li>' for p in pages if p["cat"] == c) + "</ul></section>" for c in cats) +
            '</div><h2>More for New Yorkers</h2><div class="rel"><a class="btn" href="/deals?city=nyc">NYC deals</a><a class="btn" href="/benefits">All NYC benefits</a><a class="btn" href="/">Today’s news</a></div>')
    open(os.path.join(pub, "nyc.html"), "w").write(shell(title, desc, "/nyc", [("NowWhat", "/"), ("New York City", "/nyc")], body,
        [{"@type": "CollectionPage", "name": title, "description": desc, "url": BASE + "/nyc", "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["h1"], "url": f'{BASE}/nyc/{p["slug"]}'} for i, p in enumerate(pages)]}}]))
    return len(pages)
