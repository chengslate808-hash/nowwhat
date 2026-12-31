"""NowBenefits (/benefits): free perks, money and help from the federal government, your state and your city.
Data: data/benefits.json (federal + New York State + New York City at launch; the weekly task adds more places).
Rendered by render_deals.py so it shares the translation cache and the 5-language setup."""
import json
from datetime import datetime

UI = {
    "b_title": "NowBenefits — free perks, money and help you qualify for, by state and city",
    "b_desc": "{n} public benefits in one place: free museum memberships, park passes, tax credits, health coverage, food, transit and child care help from the federal government, New York State and New York City. Filter by where you live and who you are.",
    "b_lede": "Free stuff and money you’re entitled to, from the federal government, your state and your city. Pick where you live and who you are.",
    "b_meta": "{n} benefits · official sources only · checked {date}",
    "b_find": "Find your benefits", "b_where": "Where do you live?", "b_state": "State", "b_city": "City",
    "b_city_none": "Somewhere else in the state", "b_iam": "I am… (pick any)", "b_want": "Looking for",
    "b_search": "Search (e.g. museum, rent, taxes)", "b_reset": "Reset",
    "w_family": "Family with kids", "w_parent": "New or expecting parent", "w_senior": "Senior (60+)", "w_student": "Student",
    "w_veteran": "Veteran or military", "w_disability": "Person with a disability", "w_lowinc": "Lower income", "w_youth": "Under 25",
    "c_all": "Everything", "c_fun": "Free fun & passes", "c_money": "Money & taxes", "c_health": "Health", "c_food": "Food",
    "c_home": "Home & bills", "c_school": "School & child care", "c_transit": "Getting around", "c_help": "Check what you qualify for",
    "b_who": "Who:", "b_how": "How:", "b_official": "Official site →", "b_shown": "{n} shown", "b_sort": "Order", "b_byplace": "By place", "b_top": "Most valuable for you",
    "b_top_sub": "Ranked by our estimate of what each one is typically worth in a year to someone who qualifies. It’s a guide, not a promise.",
    "b_top_pick": "Tap who you are above for picks that fit you. Right now this shows only benefits open to everyone.",
    "b_none": "Nothing matches those filters. Try fewer choices.",
    "b_soon": "We haven’t added {state}’s own benefits yet. Federal benefits below apply to you; for state programs, start at USA.gov’s list of state agencies.",
    "b_soon_link": "Find your state’s benefits →",
    "b_callout_b": "Got a rewards credit card?", "b_callout": "NowPerks tracks every statement credit on your cards so you don’t leave money on the table.",
    "b_footer": "NowWhat isn’t a government site and isn’t affiliated with any agency. Rules, amounts and deadlines change: always confirm on the official site before you apply. Never pay anyone to apply for a public benefit.",
}
STATES = [("AL", "Alabama"), ("AK", "Alaska"), ("AZ", "Arizona"), ("AR", "Arkansas"), ("CA", "California"), ("CO", "Colorado"), ("CT", "Connecticut"),
          ("DE", "Delaware"), ("DC", "District of Columbia"), ("FL", "Florida"), ("GA", "Georgia"), ("HI", "Hawaii"), ("ID", "Idaho"), ("IL", "Illinois"),
          ("IN", "Indiana"), ("IA", "Iowa"), ("KS", "Kansas"), ("KY", "Kentucky"), ("LA", "Louisiana"), ("ME", "Maine"), ("MD", "Maryland"),
          ("MA", "Massachusetts"), ("MI", "Michigan"), ("MN", "Minnesota"), ("MS", "Mississippi"), ("MO", "Missouri"), ("MT", "Montana"), ("NE", "Nebraska"),
          ("NV", "Nevada"), ("NH", "New Hampshire"), ("NJ", "New Jersey"), ("NM", "New Mexico"), ("NY", "New York"), ("NC", "North Carolina"),
          ("ND", "North Dakota"), ("OH", "Ohio"), ("OK", "Oklahoma"), ("OR", "Oregon"), ("PA", "Pennsylvania"), ("RI", "Rhode Island"),
          ("SC", "South Carolina"), ("SD", "South Dakota"), ("TN", "Tennessee"), ("TX", "Texas"), ("UT", "Utah"), ("VT", "Vermont"), ("VA", "Virginia"),
          ("WA", "Washington"), ("WV", "West Virginia"), ("WI", "Wisconsin"), ("WY", "Wyoming")]
# which data levels belong to which state / city (grows as the weekly task adds places)
PLACES = {"NY": {"state": "ny", "cities": [("nyc", "New York City")]}, "CA": {"state": "ca", "cities": [("la", "Los Angeles")]}}
WHO = ["family", "parent", "senior", "student", "veteran", "disability", "lowinc", "youth"]
CATS = ["fun", "money", "health", "food", "home", "school", "transit", "help"]

CSS = """*{box-sizing:border-box;margin:0;padding:0}
body{max-width:1000px;margin:auto;padding:0 16px 40px;font:13px/1.5 Verdana,Geneva,Tahoma,sans-serif}
.top{display:flex;align-items:baseline;gap:18px;flex-wrap:wrap;padding:12px 0 8px}
.logo{font-size:30px;line-height:1}.nav{display:flex;gap:14px;font-size:12px;margin-inline-start:auto;flex-wrap:wrap}
.langs{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;margin:8px 0}
h1{font-size:clamp(30px,5vw,44px);line-height:1.05;margin:18px 0 6px}.lede{font-size:18px;max-width:62ch}.meta{font-size:11px;margin:8px 0 14px}
.find{border:1px solid #7f7f7f;margin-bottom:12px}.find>h2{background:#000080;color:#fff;font:700 13px Verdana,sans-serif;padding:3px 10px}
.fbody{padding:10px;display:grid;gap:10px;background:#eef0fa}
.frow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.frow>b{min-width:120px;font-size:12px}
.bfchips{display:flex;flex-wrap:wrap;gap:6px}
.frow select,.frow input{padding:3px 6px;min-height:30px}#bfq{flex:1;min-width:200px}
.soon{margin-bottom:12px;padding:8px 10px;font-size:13px}
.bfsec{margin-bottom:12px}.bfsec h2 .n{font-weight:400}
.bfl{list-style:none}.bf{padding:10px 0}.bf+.bf{border-top:1px dotted #aaa}
.bfh{display:flex;justify-content:space-between;align-items:baseline;gap:12px}.bfh .name{font-size:17px}.bfh .val{font-weight:700;white-space:nowrap;font-size:15px}
.bfw{margin-top:3px}.bfm{font-size:12px;color:#333;margin-top:3px}
.empty{padding:16px;color:#555}
.callout{padding:10px 12px;margin-top:12px}
footer{margin-top:24px;padding-top:10px;line-height:1.6}
[hidden]{display:none!important}
@media(max-width:600px){.bfh{flex-direction:column;gap:2px}.frow>b{min-width:100%}}
"""


def load(path="data/benefits.json"):
    return json.load(open(path))


def strings(data):
    out = list(UI.values()) + list(data["levels"].values())
    for b in data["benefits"]:
        out += [b["title"], b["value"], b["what"], b["who_text"], b["how"], b.get("note")]
    return out


def render(lang, data, tr, h):
    """h: helpers from render_deals (e, pre, fmt, alternates, langs_nav, BASE)."""
    e, pre, BASE = h["e"], h["pre"], h["BASE"]
    T = lambda k: tr(lang, UI[k])
    X = lambda s: tr(lang, s)
    P = pre(lang)
    B = data["benefits"]
    checked = datetime.strptime(data["updated"], "%Y-%m-%d").date()
    # most local first: every city, then every state, then federal (new places come from PLACES + data["levels"])
    order = [c for p in PLACES.values() for c, _ in p["cities"]] + [p["state"] for p in PLACES.values()] + ["us"]

    guide = lambda b: f' <a href="/nyc/{b["guide"]}">Full guide →</a>' if lang == "en" and b.get("guide") else ""

    def item(b):
        who = " ".join(b["who"])
        return (f'<li class="bf" data-l="{b["level"]}" data-c="{b["cat"]}" data-w="{who}" data-v="{b.get("worth", 2)}" id="{b["id"]}">'
                f'<div class="bfh"><span class="name">{e(X(b["title"]))}</span><span class="val">{e(X(b["value"]))}</span></div>'
                f'<p class="bfw">{e(X(b["what"]))}</p>'
                f'<p class="bfm"><b>{e(T("b_who"))}</b> {e(X(b["who_text"]))}</p>'
                f'<p class="bfm"><b>{e(T("b_how"))}</b> {e(X(b["how"]))} <a href="{e(b["url"])}" target="_blank" rel="noopener">{e(T("b_official"))}</a>{guide(b)}</p></li>')

    secs = []
    for lv in order:
        items = [b for b in B if b["level"] == lv]
        if not items:
            continue
        items.sort(key=lambda b: (CATS.index(b["cat"]) if b["cat"] != "help" else -1))  # screeners first
        secs.append(f'<section class="bfsec" data-l="{lv}"><h2><span>{e(X(data["levels"][lv]))}</span><span class="n" data-n="{lv}">{len(items)}</span></h2>'
                    f'<ol class="bfl">{"".join(item(b) for b in items)}</ol></section>')
    states = "".join(f'<option value="{c}"{" selected" if c == "NY" else ""}>{e(n)}</option>' for c, n in STATES)
    who_chips = "".join(f'<button type="button" data-w="{w}" aria-pressed="false">{e(T("w_" + w))}</button>' for w in WHO)
    cat_chips = '<button type="button" data-c="all" aria-pressed="true">' + e(T("c_all")) + "</button>" + "".join(
        f'<button type="button" data-c="{c}" aria-pressed="false">{e(T("c_" + c))}</button>' for c in CATS if c != "help")
    desc = T("b_desc").replace("{n}", str(len(B)))
    canon = f"{BASE}{P}/benefits"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": canon, "url": canon, "name": "NowBenefits", "description": desc, "inLanguage": lang,
         "dateModified": checked.isoformat(), "isPartOf": {"@id": BASE + "/#website"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(B), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": f'{X(b["title"])} ({data["levels"][b["level"]]}): {X(b["value"])}', "url": b["url"]}
             for i, b in enumerate(B)]}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NowWhat", "item": f"{BASE}{P}/"},
                                                        {"@type": "ListItem", "position": 2, "name": "NowBenefits", "item": canon}]}]}
    cfg = {"places": PLACES, "states": dict(STATES), "soon": T("b_soon"), "shown": T("b_shown"), "cityNone": T("b_city_none")}
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(T("b_title"))}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">{h["alternates"]("/benefits")}<meta name="theme-color" content="#000080">
<meta property="og:title" content="{e(T("b_title"))}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<style>{CSS}</style><link rel="stylesheet" href="/retro.css?v=5">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
</head><body>
{h["nav"](lang, "benefits", tr)}
<main>
<h1>NowBenefits</h1>
<p class="lede">{e(T("b_lede"))}</p>
<p class="meta">{e(T("b_meta").replace("{n}", str(len(B))).replace("{date}", h["fmt"](checked, lang, True)))}</p>
<form class="find" id="find" onsubmit="return false"><h2>{e(T("b_find"))}</h2><div class="fbody">
 <div class="frow"><b>{e(T("b_where"))}</b><label>{e(T("b_state"))} <select id="bfstate">{states}</select></label><label id="bfcityl">{e(T("b_city"))} <select id="bfcity"></select></label></div>
 <div class="frow"><b>{e(T("b_iam"))}</b><div class="bfchips" id="bfwho">{who_chips}</div></div>
 <div class="frow"><b>{e(T("b_want"))}</b><div class="bfchips" id="bfcat">{cat_chips}</div></div>
 <div class="frow"><b>{e(T("b_sort"))}</b><div class="bfchips" id="bfsort"><button type="button" data-o="place" aria-pressed="true">{e(T("b_byplace"))}</button><button type="button" data-o="top" aria-pressed="false">{e(T("b_top"))}</button></div></div>
 <div class="frow"><input id="bfq" type="search" placeholder="{e(T("b_search"))}" aria-label="{e(T("b_search"))}"><button type="button" class="bfgo" id="bfreset">{e(T("b_reset"))}</button><span class="mut" id="bfshown"></span></div>
</div></form>
<div class="soon callout" id="bfsoon" hidden><span id="bfsoont"></span> <a href="https://www.usa.gov/state-social-services" target="_blank" rel="noopener">{e(T("b_soon_link"))}</a></div>
<section class="bfsec" id="bftop" hidden><h2><span>{e(T("b_top"))}</span><span class="n"></span></h2><p class="sub" id="bftops">{e(T("b_top_sub"))}</p><p class="sub" id="bftopp">{e(T("b_top_pick"))}</p><ol class="bfl"></ol></section>
{"".join(secs)}
<p class="empty" id="bfnone" hidden>{e(T("b_none"))}</p>
<div class="callout"><b>{e(T("b_callout_b"))}</b> {e(T("b_callout"))} <a href="{P}/perks">NowPerks →</a></div>
</main>
<footer>{e(T("b_footer"))} · <a href="{P}/" dir="ltr">NowWhat</a> · <a href="/about">{e(tr(lang, h["about"]))}</a> · <a href="/privacy">{e(tr(lang, h["privacy"]))}</a></footer>
<script type="application/json" id="bfcfg">{json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")}</script>
<script>
(()=>{{const C=JSON.parse(document.getElementById('bfcfg').textContent),$=id=>document.getElementById(id),KEY='nw-bf.v1';
let S={{state:'NY',city:'nyc',who:[],cat:'all',q:'',sort:'place'}};try{{Object.assign(S,JSON.parse(localStorage.getItem(KEY)||'{{}}'))}}catch(e){{}}
const save=()=>{{try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}}}};
function cities(){{const p=C.places[S.state],sel=$('bfcity');sel.innerHTML='';
  if(!p||!p.cities.length){{$('bfcityl').hidden=true;S.city='';return}}$('bfcityl').hidden=false;
  for(const[v,n]of p.cities){{const o=new Option(n,v);sel.add(o)}}sel.add(new Option(C.cityNone,''));
  if(![...sel.options].some(o=>o.value===S.city))S.city=p.cities[0][0];sel.value=S.city}}
function apply(){{const p=C.places[S.state],levels=new Set(['us']);if(p){{levels.add(p.state);if(S.city)levels.add(S.city)}}
  const q=S.q.trim().toLowerCase();let total=0;
  const fit=[];document.querySelectorAll('.bfsec:not(#bftop)').forEach(sec=>{{let n=0;sec.querySelectorAll('.bf').forEach(li=>{{
    const w=li.dataset.w.split(' ');const ok=levels.has(li.dataset.l)&&(S.cat==='all'||li.dataset.c===S.cat||li.dataset.c==='help')
      &&(!S.who.length||w.includes('all')||S.who.some(x=>w.includes(x)))&&(!q||li.textContent.toLowerCase().includes(q));
    li.hidden=!ok;n+=ok;const only=w.length===1&&w[0]==='all',mine=S.who.some(x=>w.includes(x));
    if(ok&&(only||mine)&&li.dataset.c!=='help')fit.push([+li.dataset.v*10+(mine?4:0)+(li.dataset.l==='us'?0:1),li])}});sec.hidden=!n;sec.querySelector('[data-n]').textContent=n;total+=n}});
  const top=S.sort==='top',ol=$('bftop').querySelector('ol');ol.innerHTML='';if(top){{fit.sort((a,b)=>b[0]-a[0]);total=Math.min(fit.length,12);
    for(const[,li]of fit.slice(0,12)){{const c=li.cloneNode(true);c.removeAttribute('id');c.hidden=false;ol.append(c)}}document.querySelectorAll('.bfsec:not(#bftop)').forEach(s=>s.hidden=true)}}
  $('bftop').hidden=!top||!total;$('bftop').querySelector('.n').textContent=total;$('bftopp').hidden=!!S.who.length;
  document.querySelectorAll('#bfsort button').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.o==='top')===top));
  $('bfnone').hidden=!!total;$('bfshown').textContent=C.shown.replace('{{n}}',total);
  $('bfsoon').hidden=!!p;$('bfsoont').textContent=C.soon.replace('{{state}}',C.states[S.state]||S.state);
  document.querySelectorAll('#bfwho button').forEach(b=>b.setAttribute('aria-pressed',S.who.includes(b.dataset.w)));
  document.querySelectorAll('#bfcat button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===S.cat));save()}}
$('bfstate').value=S.state;cities();$('bfq').value=S.q;
$('bfstate').onchange=e=>{{S.state=e.target.value;cities();apply()}};$('bfcity').onchange=e=>{{S.city=e.target.value;apply()}};
$('bfwho').onclick=e=>{{const w=e.target.closest('button')?.dataset.w;if(!w)return;S.who=S.who.includes(w)?S.who.filter(x=>x!==w):[...S.who,w];apply()}};
$('bfcat').onclick=e=>{{const c=e.target.closest('button')?.dataset.c;if(!c)return;S.cat=c;apply()}};
$('bfsort').onclick=e=>{{const o=e.target.closest('button')?.dataset.o;if(o){{S.sort=o;apply()}}}};
$('bfq').oninput=e=>{{S.q=e.target.value;apply()}};
$('bfreset').onclick=()=>{{S={{state:'NY',city:'nyc',who:[],cat:'all',q:'',sort:'place'}};$('bfstate').value='NY';$('bfq').value='';cities();apply()}};
apply()}})();
</script>
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "e1a3477b0d094818bdf91bd6df95ac94"}}'></script>
</body></html>
"""
