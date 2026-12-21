"""Print nowwhat.today traffic: real visitors (Web Analytics) vs all requests (incl. bots). Read-only."""
import json, os, sys, urllib.request, datetime as dt
TOKEN, ACCT = os.environ["CLOUDFLARE_API_TOKEN"], os.environ["CLOUDFLARE_ACCOUNT_ID"]
SITE = "7219484ef6ef413cb84aaac68d4448e1"  # Web Analytics site tag
DAYS = int(os.environ.get("DAYS", "14"))
def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e: return {"errors": [e.read().decode()[:300]]}
gql = lambda q, v: call("https://api.cloudflare.com/client/v4/graphql", {"query": q, "variables": v})
end = dt.datetime.utcnow().replace(microsecond=0); start = end - dt.timedelta(days=DAYS)
v = {"a": ACCT, "s": SITE, "from": start.isoformat() + "Z", "to": end.isoformat() + "Z"}
f = "filter:{siteTag:$s, datetime_geq:$from, datetime_leq:$to, bot:0}"
r = gql(f"""query($a:String!,$s:String!,$from:Time!,$to:Time!){{viewer{{accounts(filter:{{accountTag:$a}}){{
 days: rumPageloadEventsAdaptiveGroups({f}, limit:100, orderBy:[date_ASC]){{count sum{{visits}} dimensions{{date}}}}
 paths: rumPageloadEventsAdaptiveGroups({f}, limit:10, orderBy:[count_DESC]){{count dimensions{{requestPath}}}}
 refs: rumPageloadEventsAdaptiveGroups({f}, limit:10, orderBy:[count_DESC]){{count dimensions{{refererHost}}}}
 geo: rumPageloadEventsAdaptiveGroups({f}, limit:10, orderBy:[count_DESC]){{count dimensions{{countryName}}}}
 dev: rumPageloadEventsAdaptiveGroups({f}, limit:5, orderBy:[count_DESC]){{count dimensions{{deviceType}}}}
}}}}}}""", v)
if r.get("errors"): print("WEB ANALYTICS ERROR:", r["errors"]); 
else:
    a = r["data"]["viewer"]["accounts"][0]
    print(f"=== REAL VISITORS (Web Analytics, last {DAYS} days) ===")
    tp = tv = 0
    for d in a["days"]:
        tp += d["count"]; tv += d["sum"]["visits"]; print(f'{d["dimensions"]["date"]}  pageviews {d["count"]:>5}  visits {d["sum"]["visits"]:>5}')
    print(f"TOTAL pageviews {tp}  visits {tv}")
    for k in ("paths", "refs", "geo", "dev"):
        print(f"--- top {k} ---"); [print(f'{x["count"]:>5}  {list(x["dimensions"].values())[0] or "(direct/none)"}') for x in a[k]]
z = call("https://api.cloudflare.com/client/v4/zones?name=nowwhat.today")
zid = (z.get("result") or [{}])[0].get("id")
if zid:
    r = gql("""query($z:String!,$from:Date!,$to:Date!){viewer{zones(filter:{zoneTag:$z}){
      httpRequests1dGroups(filter:{date_geq:$from,date_leq:$to},limit:100,orderBy:[date_ASC]){dimensions{date} sum{requests pageViews} uniq{uniques}}}}}""",
      {"z": zid, "from": start.date().isoformat(), "to": end.date().isoformat()})
    if r.get("errors"): print("ZONE ERROR:", r["errors"])
    else:
        print("=== ALL TRAFFIC incl. bots (zone) ===")
        for d in r["data"]["viewer"]["zones"][0]["httpRequests1dGroups"]:
            print(f'{d["dimensions"]["date"]}  requests {d["sum"]["requests"]:>6}  pageviews {d["sum"]["pageViews"]:>5}  uniques {d["uniq"]["uniques"]:>5}')
else: print("ZONE LOOKUP:", z.get("errors"))

try:  # Today's Picks: pickers, picks, shares, next-day return (aggregate counts only)
    req = urllib.request.Request("https://nowwhat.today/api/picks/stats", headers={"User-Agent": "nowwhat traffic report"})
    st = json.load(urllib.request.urlopen(req, timeout=30))
    print("=== TODAY'S PICKS (last 14 pick days) ===")
    for d in st["days"]:
        if any(d.get(k) for k in ("pickers", "home_view", "pick_view")):
            print(f'{d["d"]}  home views {d.get("home_view", 0):>4}  saw picks {d.get("pick_view", 0):>4}  pickers {d["pickers"]:>4}  picks {d["picks"]:>4}  '
                  f'shares {d.get("share_complete", 0):>3}  returned next day {d.get("return_next_day", 0):>3}  D1 {d.get("d1_return", "-")}')
    if st.get("utm"):
        print("--- campaign links (utm) ---")
        for u in st["utm"]:
            print(f'{u["n"]:>5}  {u["k"]}')
except Exception as e:
    print("PICKS STATS:", e)
