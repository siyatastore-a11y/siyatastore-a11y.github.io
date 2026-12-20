"""Builds the public site into _site: home page, one page per pin, one RSS feed per Pinterest board.
Pins appear in the feeds only once their date arrives, so Pinterest publishes about two a day."""
import datetime, glob, html, json, os, shutil, zipfile
from email.utils import format_datetime
BASE = os.environ.get("BASE_URL", "http://localhost:8123").rstrip("/")
TODAY = os.environ.get("TODAY") or (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=5)).date().isoformat()  # Panama
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "_site")
for z in sorted(glob.glob(os.path.join(HERE, "img-*.zip"))):  # on GitHub the images are stored packed
    zipfile.ZipFile(z).extractall(HERE)
e = html.escape
pins = json.load(open(os.path.join(HERE, "pins.json")))
verify = open(os.path.join(HERE, "pinterest-verify.txt")).read().strip() if os.path.exists(os.path.join(HERE, "pinterest-verify.txt")) else ""
BOARDS = {"budget": "Budget Planner 2027", "saving": "Saving Money Tips & Challenges", "habits": "Habit Tracker & Goal Planning",
          "creator": "Content Creator Tips & Tools", "free": "Free Budget Templates & Printables"}
PRODUCTS = [("01-cover", "2027 Money Planner", "Budget spreadsheet with 12 monthly tabs, a yearly dashboard, savings goals and debt payoff.", "$12", "https://payhip.com/b/fBLMb"),
 ("h-01-cover", "2027 Habit Tracker & Goal Planner", "Tick a box a day. Monthly and yearly scores add up by themselves.", "$9", "https://payhip.com/b/QDwBa"),
 ("c-01-cover", "Creator Income & Growth Tracker", "Views, followers and income from every platform in one place.", "$12", "https://payhip.com/b/RPc5t"),
 ("g-01-cover", "The 30-Day Money Reset", "A printable guide with 30 daily steps and 10 worksheets.", "$7", "https://payhip.com/b/RU475"),
 ("b-01-cover", "2027 Plan Your Year Bundle", "All 4 templates together.", "$25", "https://payhip.com/b/oyfjS"),
 ("f-01-cover", "Free 2027 Mini Budget", "A simple one-month budget. Free download.", "Free", "https://payhip.com/b/r7i9B")]
CSS = """*{box-sizing:border-box;margin:0}body{font-family:Inter,system-ui,Arial,sans-serif;color:#1F2937;background:#F6F1E7;line-height:1.5}
a{color:inherit}header,main,footer{max-width:1080px;margin:auto;padding:24px 20px}header a{font-weight:800;font-size:24px;text-decoration:none}header em{color:#2E7D5B;font-style:normal}
h1,h2{font-family:Fraunces,Georgia,serif;font-weight:600;line-height:1.08;letter-spacing:-.02em;text-wrap:balance}h1{font-size:clamp(34px,5vw,56px)}h2{font-size:24px;margin:14px 0 6px}
.lead{font-size:19px;color:#4B5563;margin:16px 0 28px;max-width:56ch}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:24px}
.card{background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}.card img,.pin img{width:100%;height:auto;display:block}.card div{padding:4px 20px 22px}.card p{color:#4B5563}.card b{display:block;margin-top:12px;color:#2E7D5B}
.pin{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:48px;align-items:start}.pin img{border-radius:14px}
.btn{display:inline-block;background:#2E7D5B;color:#fff;font-weight:700;text-decoration:none;padding:15px 26px;border-radius:10px}.btn:hover{background:#25664A}a:focus-visible{outline:3px solid #1F2937;outline-offset:3px}
footer{color:#6B7280;font-size:14px;margin-top:32px}@media(max-width:760px){.pin{grid-template-columns:1fr;gap:24px}.pin>div{order:-1}}"""

def page(title, desc, body, path, img):
    tag = f'<meta name="p:domain_verify" content="{e(verify)}">' if verify else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">{tag}<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}/{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}/{img}"><meta property="og:type" content="website">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600&family=Inter:wght@400;700;800&display=swap"><style>{CSS}</style></head>
<body><header><a href="{BASE}/">siyata<em>.</em></a></header><main>{body}</main><footer>Simple planners for real life. Checkout and downloads are on Payhip.</footer></body></html>"""

def write(path, text):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text)

shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
shutil.copytree(os.path.join(HERE, "covers"), os.path.join(OUT, "covers"))
live = [p for p in pins if p["date"] <= TODAY]
os.makedirs(os.path.join(OUT, "img"))
cards = "".join(f'<a class="card" href="{l}"><img src="covers/{i}.jpg" alt="{e(n)}" width="1600" height="1200"><div><h2>{e(n)}</h2><p>{e(d)}</p><b>{c}</b></div></a>' for i, n, d, c, l in PRODUCTS)
write("index.html", page("Siyata: simple planners for money, habits and goals", "Budget, habit and creator templates for Google Sheets and Excel.",
    f'<h1>Simple planners for real life</h1><p class="lead">Templates for Google Sheets and Excel that do the math for you. Start with the free budget.</p><div class="grid">{cards}</div>', "", "covers/01-cover.jpg"))
for p in live:
    shutil.copy(os.path.join(HERE, "img", p["slug"] + ".jpg"), os.path.join(OUT, "img"))
    btn = "Download it free" if p["free"] else "See the " + p["product"].replace("The ", "")
    write(f"p/{p['slug']}/index.html", page(p["title"], p["sub"], f'<div class="pin"><img src="{BASE}/img/{p["slug"]}.jpg" alt="{e(p["head"])}" width="1000" height="1500"><div><h1>{e(p["head"])}</h1><p class="lead">{e(p["sub"])} {e(p["tail"])}</p><a class="btn" href="{p["buy"]}">{e(btn)}</a></div></div>', f"p/{p['slug']}/", f"img/{p['slug']}.jpg"))
for b, name in BOARDS.items():
    items = [p for p in live if p["board"] == b][-30:][::-1]
    xml = "".join(f"""<item><title>{e(p['title'])}</title><link>{BASE}/p/{p['slug']}/</link><guid isPermaLink="true">{BASE}/p/{p['slug']}/</guid>
<description>{e(p['text'])}</description><pubDate>{format_datetime(datetime.datetime.fromisoformat(p['date'] + 'T15:00:00+00:00'))}</pubDate>
<enclosure url="{BASE}/img/{p['slug']}.jpg" type="image/jpeg" length="{os.path.getsize(os.path.join(HERE, 'img', p['slug'] + '.jpg'))}"/></item>\n""" for p in items)
    write(f"feeds/{b}.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Siyata: {e(name)}</title><link>{BASE}/</link><description>{e(name)}</description>\n{xml}</channel></rss>\n')
write(".nojekyll", "")
write("status.json", json.dumps({"today": TODAY, "live": len(live), "total": len(pins), "last_date": pins[-1]["date"]}))
print(TODAY, "live", len(live), "of", len(pins))
