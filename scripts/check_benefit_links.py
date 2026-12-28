"""Checks every official link in data/benefits.json still answers (run by the weekly benefits task and on demand)."""
import json, sys, urllib.request, concurrent.futures as cf
B = json.load(open("data/benefits.json"))["benefits"]
UA = {"User-Agent": "Mozilla/5.0 (compatible; nowwhat.today link check)", "Accept": "text/html,*/*"}
def check(b):
    for method in ("HEAD", "GET"):
        try:
            r = urllib.request.urlopen(urllib.request.Request(b["url"], headers=UA, method=method), timeout=25)
            return b["id"], r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == "GET": return b["id"], e.code, b["url"]
        except Exception as e:
            if method == "GET": return b["id"], "ERR " + type(e).__name__, b["url"]
bad = 0
with cf.ThreadPoolExecutor(12) as ex:
    for id_, st, final in ex.map(check, B):
        ok = st == 200 or (isinstance(st, int) and st in (401, 403, 429))  # bot walls still mean the page exists
        bad += not ok
        print(("OK  " if ok else "BAD ") + f"{st} {id_} {final}")
print("bad:", bad)
