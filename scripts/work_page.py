"""NowWork (/work): free and discounted work tools, filtered by job. Data: data/tools.json (every limit checked on the maker's own page).
Rendered by render_deals.py so it shares the translation cache and the 5-language setup."""
import json
from datetime import datetime

UI = {
    "w_title": "NowWork — free and cheap work tools for your job",
    "w_desc": "{n} work tools you can use free or at a big discount, sorted by job: product, design, engineering, data, marketing, sales, operations, HR, teaching, nonprofits and small business. Real limits listed, checked on each maker’s site.",
    "w_lede": "What can you get free or cheap for your job right now? Pick what you do and see the tools, with the real limits.",
    "w_meta": "{n} tools · limits checked on each maker’s site {date}",
    "w_find": "What do you do?", "w_job": "My job", "w_show": "Show", "w_search": "Search (e.g. video, forms, email)", "w_all": "All jobs",
    "w_shown": "{n} shown", "w_none": "Nothing matches. Try another job or clear the search.", "w_limit": "The catch:", "w_who": "Who gets it:", "w_open": "Official page →",
    "j_product": "Product", "j_design": "Design", "j_eng": "Engineering", "j_data": "Data", "j_marketing": "Marketing", "j_sales": "Sales", "j_ops": "Operations",
    "j_hr": "HR & hiring", "j_founder": "Small business & founders", "j_creator": "Creator & video", "j_teacher": "Teacher", "j_student": "Student", "j_nonprofit": "Nonprofit",
    "k_all": "Everything", "k_free": "Free for anyone", "k_edu": "Free for students and teachers", "k_nonprofit": "Free or cheap for nonprofits", "k_startup": "Free for startups",
    "w_footer": "NowWhat isn’t affiliated with these companies and isn’t paid for these listings. Plans change often: confirm the limits on the official page before you rely on them.",
}
JOBS = ["product", "design", "eng", "data", "marketing", "sales", "ops", "hr", "founder", "creator", "teacher", "student", "nonprofit"]
KINDS = ["free", "edu", "nonprofit", "startup"]


def load(path):
    return json.load(open(path))


def strings(data):
    out = list(UI.values())
    for t in data["tools"]:
        out += [t["value"], t["what"], t["limit"]]
    return out


def render(lang, data, tr, h):
    e, pre, BASE = h["e"], h["pre"], h["BASE"]
    T = lambda k: tr(lang, UI[k])
    X = lambda s: tr(lang, s)
    P, tools = pre(lang), data["tools"]
    checked = datetime.strptime(data["updated"], "%Y-%m-%d").date()
    canon, desc = f"{BASE}{P}/work", T("w_desc").replace("{n}", str(len(tools)))

    def item(t):
        lab = T("w_limit") if t["kind"] == "free" else T("w_who")
        return (f'<li class="bf" data-j="{" ".join(t["jobs"])}"><div class="bfh"><span class="name" dir="auto">{e(t["name"])}</span><span class="val">{e(X(t["value"]))}</span></div>'
                f'<p class="bfw">{e(X(t["what"]))}</p><p class="bfm"><b>{e(lab)}</b> {e(X(t["limit"]))} <a href="{e(t["url"])}" target="_blank" rel="noopener">{e(T("w_open"))}</a></p>'
                f'<p class="jobs">{" ".join(f"<span class=chip>{e(T("j_" + j))}</span>" for j in t["jobs"])}</p></li>')

    secs = ""
    for k in KINDS:
        g = [t for t in tools if t["kind"] == k]
        if g:
            secs += f'<section class="bfsec" data-k="{k}"><h2><span>{e(T("k_" + k))}</span><span class="n">{len(g)}</span></h2><ol class="bfl">{"".join(item(t) for t in g)}</ol></section>'
    jobs = f'<button type="button" data-j="all" aria-pressed="true">{e(T("w_all"))}</button>' + "".join(f'<button type="button" data-j="{j}" aria-pressed="false">{e(T("j_" + j))}</button>' for j in JOBS)
    kinds = f'<option value="all">{e(T("k_all"))}</option>' + "".join(f'<option value="{k}">{e(T("k_" + k))}</option>' for k in KINDS)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": canon, "url": canon, "name": "NowWork", "description": desc, "inLanguage": lang, "dateModified": checked.isoformat(), "isPartOf": {"@id": BASE + "/#website"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(tools), "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f'{t["name"]}: {X(t["value"])}', "url": t["url"]} for i, t in enumerate(tools)]}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NowWhat", "item": f"{BASE}{P}/"}, {"@type": "ListItem", "position": 2, "name": "NowWork", "item": canon}]}]}
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(T("w_title"))}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">{h["alternates"]("/work")}<meta name="theme-color" content="#000080">
<meta property="og:title" content="{e(T("w_title"))}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<style>{h["DIR_CSS"]}.jobs{{margin-top:5px;display:flex;flex-wrap:wrap;gap:4px}}.jobs .chip{{font-size:10px;padding:0 5px}}</style><link rel="stylesheet" href="/retro.css?v=5">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
</head><body>
{h["nav"](lang, "work", tr)}
<main>
<h1>NowWork</h1>
<p class="lede">{e(T("w_lede"))}</p>
<p class="meta">{e(T("w_meta").replace("{n}", str(len(tools))).replace("{date}", h["fmt"](checked, lang, True)))}</p>
<form class="find" onsubmit="return false"><h2>{e(T("w_find"))}</h2><div class="fbody">
 <div class="frow"><b>{e(T("w_job"))}</b><div class="bfchips" id="wj">{jobs}</div></div>
 <div class="frow"><b><label for="wk">{e(T("w_show"))}</label></b><select id="wk">{kinds}</select><input id="bfq" type="search" placeholder="{e(T("w_search"))}" aria-label="{e(T("w_search"))}"><span class="mut" id="wn" aria-live="polite"></span></div>
</div></form>
{secs}
<p class="empty" id="w0" hidden>{e(T("w_none"))}</p>
</main>
<footer>{e(T("w_footer"))} · <a href="{P}/" dir="ltr">NowWhat</a> · <a href="/about">{e(tr(lang, h["about"]))}</a> · <a href="/privacy">{e(tr(lang, h["privacy"]))}</a></footer>
<script>
(()=>{{const $=i=>document.getElementById(i),SH={json.dumps(T("w_shown"), ensure_ascii=False)},J={json.dumps(JOBS)};
let j=new URLSearchParams(location.search).get('job')||'';if(!J.includes(j)){{try{{j=localStorage.getItem('nw-work')||'all'}}catch(e){{j='all'}}if(!J.includes(j))j='all'}}
function run(){{const q=$('bfq').value.trim().toLowerCase(),k=$('wk').value;let n=0;
 document.querySelectorAll('.bfsec').forEach(s=>{{let c=0;s.querySelectorAll('.bf').forEach(li=>{{const ok=(k==='all'||s.dataset.k===k)&&(j==='all'||li.dataset.j.split(' ').includes(j))&&(!q||li.textContent.toLowerCase().includes(q));li.hidden=!ok;c+=ok}});s.hidden=!c;s.querySelector('.n').textContent=c;n+=c}});
 $('w0').hidden=!!n;$('wn').textContent=SH.replace('{{n}}',n);document.querySelectorAll('#wj button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.j===j))}}
$('wj').onclick=e=>{{const b=e.target.closest('button');if(!b)return;j=b.dataset.j;try{{localStorage.setItem('nw-work',j)}}catch(e){{}}history.replaceState(null,'',j==='all'?location.pathname:'?job='+j);run()}};
$('wk').onchange=run;$('bfq').oninput=run;run()}})();
</script>
{h["beacon"]}
</body></html>
"""
