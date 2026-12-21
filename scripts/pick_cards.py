"""Today's Picks share images, drawn in the hourly GitHub job and deployed with the site as static files.

For each of the last 3 pick days it writes public/cards/<date>/:
  1a.png ... 3b.png      1080x1350  "I picked <side>" card for one question (Instagram portrait size)
  aab.png ... (8 combos)  1080x1350  all three picks
  og.png                  1200x630   link preview for the day's game page
  og-1a.png, og-aab.png   1200x630   link previews for shared single / combined picks
Fetching today's picks also freezes them at 6 a.m. ET if no visitor has done so yet. Never fails the build.
"""
import itertools, json, os, sys, urllib.request
from datetime import date
from PIL import Image, ImageDraw, ImageFont

SITE = os.environ.get("SITE_URL", "https://nowwhat.today").rstrip("/")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")
SERIF, SANS = os.path.join(ROOT, "fonts", "newsreader.woff2"), os.path.join(ROOT, "fonts", "franklin.woff2")
BG, TX, MUT, LINE, ACC = (18, 18, 18), (236, 236, 234), (155, 155, 151), (60, 60, 58), (255, 107, 94)
_fonts = {}


def font(kind, size, weight):
    k = (kind, size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(SERIF if kind == "serif" else SANS, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _fonts[k] = f
    return _fonts[k]


def wrap(d, text, f, width, max_lines):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and d.textlength(lines[-1] + "…", font=f) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def text_block(d, x, y, text, f, width, max_lines, fill=TX, gap=1.15):
    lh = int(f.size * gap)
    for ln in wrap(d, text, f, width, max_lines):
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def fit(d, text, kind, weight, width, max_lines, sizes):
    for s in sizes:  # largest size where the text fits in max_lines
        f = font(kind, s, weight)
        if len(wrap(d, text, f, width, 99)) <= max_lines:
            return f
    return font(kind, sizes[-1], weight)


def header(d, W, pad, day_label, scale=1.0):
    d.text((pad, pad), "NowWhat", font=font("serif", int(64 * scale), 700), fill=TX)
    lab = f"TODAY'S PICKS · {day_label}"
    f = font("sans", int(24 * scale), 600)
    d.text((W - pad - d.textlength(lab, font=f), pad + int(24 * scale)), lab, font=f, fill=MUT)
    y = pad + int(96 * scale)
    d.line([(pad, y), (W - pad, y)], fill=TX, width=2)
    d.line([(pad, y + 7), (W - pad, y + 7)], fill=TX, width=2)
    return y + int(48 * scale)


def footer(d, W, H, pad, scale=1.0):
    y = H - pad - int(84 * scale)
    d.line([(pad, y), (W - pad, y)], fill=LINE, width=2)
    d.text((pad, y + int(22 * scale)), "Make your pick at nowwhat.today", font=font("sans", int(32 * scale), 700), fill=TX)
    d.text((pad, y + int(64 * scale)), "For bragging rights only. No money, no prizes.", font=font("sans", int(22 * scale), 400), fill=MUT)


def side_pct(q, s):
    return None if q.get("pct") is None else (q["pct"] if s == "a" else 100 - q["pct"])


def agree_line(p):
    if p is None:
        return "No market on this one. My call."
    return f"Only {p}% of the market agrees" if p < 50 else f"{p}% of the market agrees"


def chip(d, x, y, label, f, padx=26, pady=16, max_w=None):
    w = d.textlength(label, font=f)
    if max_w and w + 2 * padx > max_w:
        label = wrap(d, label, f, max_w - 2 * padx, 1)[0]
        w = d.textlength(label, font=f)
    h = f.size + 2 * pady
    d.rectangle([x, y, x + w + 2 * padx, y + h], fill=TX)
    d.text((x + padx, y + pady - int(f.size * 0.12)), label, font=f, fill=BG)
    return y + h


def card_single(q, s, day_label, W=1080, H=1350):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    pad = 72
    top = header(d, W, pad, day_label)
    fq = fit(d, q["q"], "serif", 600, W - 2 * pad, 4, [92, 84, 76, 68, 60])
    fc = font("serif", 80, 700)
    nq = len(wrap(d, q["q"], fq, W - 2 * pad, 4))
    block = 64 + nq * int(fq.size * 1.15) + 56 + 58 + (fc.size + 32) + 40 + 40
    bottom = H - pad - 84
    y = top + max(0, (bottom - top - block) // 2) - 20  # centre the content between header and footer
    d.text((pad, y), q.get("topic", "").upper(), font=font("sans", 28, 700), fill=ACC)
    y = text_block(d, pad, y + 64, q["q"], fq, W - 2 * pad, 4) + 56
    d.text((pad, y), "I picked", font=font("sans", 32, 400), fill=MUT)
    y = chip(d, pad, y + 58, q[s], fc, max_w=W - 2 * pad) + 40
    d.text((pad, y), agree_line(side_pct(q, s)), font=font("sans", 36, 600), fill=TX)
    footer(d, W, H, pad)
    return im


def card_combo(qs, code, day_label, W=1080, H=1350):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    pad = 72
    y = header(d, W, pad, day_label)
    d.text((pad, y), "My picks today", font=font("serif", 64, 700), fill=TX)
    y += 104
    for i, (q, s) in enumerate(zip(qs, code)):
        if i:
            d.line([(pad, y - 26), (W - pad, y - 26)], fill=LINE, width=2)
        d.text((pad, y), q.get("topic", "").upper(), font=font("sans", 24, 700), fill=ACC)
        y = text_block(d, pad, y + 40, q["q"], font("serif", 40, 600), W - 2 * pad, 2) + 14
        p = side_pct(q, s)
        y = chip(d, pad, y, q[s] + (f"  ·  {p}%" if p is not None else ""), font("sans", 30, 700), 18, 10, W - 2 * pad) + 52
    footer(d, W, H, pad)
    return im


def og_base(day_label):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    pad = 56
    y = header(d, W, pad, day_label, 0.8)
    return im, d, W, H, pad, y


def og_day(qs, day_label):
    im, d, W, H, pad, y = og_base(day_label)
    d.text((pad, y - 6), "3 questions. Pick a side.", font=font("serif", 50, 700), fill=TX)
    y += 82
    for i, q in enumerate(qs):
        d.text((pad, y), f"{i + 1}", font=font("serif", 34, 600), fill=MUT)
        y = text_block(d, pad + 44, y, q["q"], font("serif", 34, 600), W - 2 * pad - 44, 1) + 22
    d.text((pad, H - pad - 26), "nowwhat.today · for bragging rights, no money", font=font("sans", 24, 600), fill=MUT)
    return im


def og_single(q, s, day_label):
    im, d, W, H, pad, y = og_base(day_label)
    fq = fit(d, q["q"], "serif", 600, W - 2 * pad, 2, [56, 50, 44, 40])
    y = text_block(d, pad, y + 4, q["q"], fq, W - 2 * pad, 2) + 34
    d.text((pad, y + 14), "I picked", font=font("sans", 28, 400), fill=MUT)
    y = chip(d, pad + 128, y, q[s], font("serif", 48, 700), 22, 12, W - 2 * pad - 128) + 30
    d.text((pad, y), agree_line(side_pct(q, s)), font=font("sans", 30, 600), fill=TX)
    d.text((pad, H - pad - 26), "Your call at nowwhat.today · for bragging rights, no money", font=font("sans", 24, 600), fill=MUT)
    return im


def og_combo(qs, code, day_label):
    im, d, W, H, pad, y = og_base(day_label)
    d.text((pad, y - 6), "My picks today", font=font("serif", 46, 700), fill=TX)
    y += 74
    for q, s in zip(qs, code):
        p = side_pct(q, s)
        lab = q[s] + (f" ({p}%)" if p is not None else "")
        f = font("sans", 26, 700)
        lw = d.textlength(lab, font=f)
        d.text((W - pad - lw, y + 4), lab, font=f, fill=TX)
        text_block(d, pad, y, q["q"], font("serif", 32, 600), W - 2 * pad - lw - 30, 1)
        y += 62
    d.text((pad, H - pad - 26), "Your call at nowwhat.today", font=font("sans", 24, 600), fill=MUT)
    return im


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nowwhat.today build (share cards)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def render_day(day):
    qs = [q for q in day.get("qs", []) if q.get("q") and q.get("a") and q.get("b")]
    if len(qs) != 3:
        return 0
    out = os.path.join(ROOT, "cards", day["date"])
    os.makedirs(out, exist_ok=True)
    lab = date.fromisoformat(day["date"]).strftime("%b %-d").upper()
    n = 0
    for i, q in enumerate(qs):
        for s in "ab":
            card_single(q, s, lab).save(os.path.join(out, f"{i + 1}{s}.png"))
            og_single(q, s, lab).save(os.path.join(out, f"og-{i + 1}{s}.png"))
            n += 2
    for combo in itertools.product("ab", repeat=3):
        code = "".join(combo)
        card_combo(qs, code, lab).save(os.path.join(out, f"{code}.png"))
        og_combo(qs, code, lab).save(os.path.join(out, f"og-{code}.png"))
        n += 2
    og_day(qs, lab).save(os.path.join(out, "og.png"))
    return n + 1


def main():
    if len(sys.argv) > 1:  # local preview: python pick_cards.py sample.json
        print("rendered", render_day(json.load(open(sys.argv[1]))))
        return
    try:
        today = get(SITE + "/api/picks")
    except Exception as e:
        print("picks unavailable, skipping share cards:", e)
        return
    days, d = [today], today.get("prev")
    for _ in range(2):
        if not d:
            break
        try:
            x = get(f"{SITE}/api/picks?d={d}")
            days.append(x)
            d = x.get("prev")
        except Exception as e:
            print("skip", d, e)
            break
    for day in days:
        try:
            print(day.get("date"), "cards:", render_day(day))
        except Exception as e:
            print("cards failed for", day.get("date"), e)


if __name__ == "__main__":
    main()
