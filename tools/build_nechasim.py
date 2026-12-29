#!/usr/bin/env python3
"""Builds a page for every property in nechasim/nechasim.json.

Each page has photos, details, ready WhatsApp text, and buttons that send
the photos and text to a client in WhatsApp.

New property: add its photos to img/, add an entry to nechasim/nechasim.json,
then run: python3 tools/build_nechasim.py

Video (optional): add "video", "video_date" (YYYY-MM-DD) and "video_seconds" to the entry.
Files for "video": "x" are vid/x.mp4 (Tal's details at the end, for the public page),
vid/x-m.mp4 (no details of Tal, for the agents' page) and img/x-video.jpg (cover picture).
"""
import datetime, html, json, re, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://talavisar.co.il"
PHONE = "050-2299882"
WA = "972502299882"
LICENSE = "3185016"

props = json.loads((ROOT / "nechasim/nechasim.json").read_text(encoding="utf-8"))
index_html = (ROOT / "index.html").read_text(encoding="utf-8")
# Same Google Analytics and Meta pixel tracking as the home page.
tracking = re.search(r'<script async src="https://www.googletagmanager.*?</noscript>', index_html, re.S).group(0)
esc = html.escape


def url_of(p):
    return f"{SITE}/nechasim/{p['slug']}/"


def price_line(p):
    return f"מחיר: {p['price']}" if p.get("price") and any(c.isdigit() for c in p["price"]) else p.get("price") or "מחיר שיווק אטרקטיבי"


def broker_text(p):
    """For other agents to forward to their clients: price and the licence number the broker rules require, no contact details of Tal and no link."""
    lines = ["בס״ד", "", f"🏡 *{p['title']} {p['status']}*", f"📍 {p['place']}", p["hook"], ""]
    lines += [f"✅ {s}" for s in p["specs"]]
    lines += ["", f"💰 {price_line(p)}", "", f"רישיון תיווך {LICENSE}"]
    return "\n".join(lines)


def wa_text(p):
    word = {"למכירה": "למכירה", "להשכרה": "להשכרה", "נמכר": "(נמכרה)"}.get(p["status"], p["status"])
    lines = ["בס״ד", "", f"🏡 *{p['title']} {word}*", f"📍 {p['place']}", p["hook"], ""]
    lines += [f"✅ {s}" for s in p["specs"]]
    lines += ["", f"💰 {price_line(p)}", "", "כל התמונות והפרטים:", url_of(p), "",
              f"לתיאום ביקור: טל אבישר {PHONE}", f"אבישר נכסים · רישיון תיווך {LICENSE}", "בעזרת השם נעשה ונצליח"]
    return "\n".join(lines)


def video_block(p, agents=False):
    """The property's film. The agents' page gets the copy without Tal's details."""
    if not p.get("video"):
        return ""
    v = p["video"]
    name = f"{p['title']}, {p['area']}"
    src = f"/vid/{v}-m.mp4" if agents else f"/vid/{v}.mp4"
    return (f'<section class="film"><h2>סיור בדירה בסרטון</h2>'
            f'<video controls playsinline preload="none" poster="/img/{v}-video.jpg" src="{src}" '
            f'data-name="{esc("סרטון נכס: " + name)}" aria-label="{esc("סרטון: " + name)}"></video></section>')


def video_schema(p):
    if not p.get("video"):
        return ""
    v = p["video"]
    d = {"@context": "https://schema.org", "@type": "VideoObject",
         "name": f"{p['title']} {p['status']}, {p['area']}",
         "description": f"סיור בסרטון: {p['title']} {p['status']} ב{p['place']}. " + ", ".join(p["specs"][:4]) + ".",
         "thumbnailUrl": f"{SITE}/img/{v}-video.jpg", "contentUrl": f"{SITE}/vid/{v}.mp4",
         "uploadDate": p["video_date"] + "T09:00:00+02:00", "duration": f"PT{p['video_seconds']}S"}
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'


CSS = """
:root{--bg:#F7F7F4;--paper:#FFFFFF;--ink:#1B3358;--mut:#4A5568;--gold:#B08A3E;--goldt:#80621F;--terra:#8A6A2A;--sand:#EEF0F4;--line:#E3E6EC}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Heebo,Arial,sans-serif}
h1,h2,h3{font-family:Bellefair,'Frank Ruhl Libre',serif;font-weight:400;letter-spacing:.01em;line-height:1.15;margin:0}
a{color:inherit}.in{max-width:980px;margin:0 auto;padding:0 max(4vw,16px)}
.bsd{padding:6px 0 0;font:500 13px Heebo,sans-serif;color:var(--goldt)}
.top{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--line)}
.top a{text-decoration:none;font:400 24px Bellefair,'Frank Ruhl Libre',serif;letter-spacing:.06em}.top small{color:var(--mut);font-size:14px}
.st{display:inline-block;background:var(--terra);color:var(--paper);font:500 14px Heebo,sans-serif;padding:3px 12px;margin-top:22px}
.st.sold{background:var(--ink)}
h1{font-size:clamp(32px,5vw,48px);margin-top:10px}.loc{color:var(--mut);margin-top:4px}
.gal{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;margin-top:22px;scrollbar-width:thin}
.gal img{flex:0 0 min(100%,640px);height:clamp(260px,52vw,460px);object-fit:cover;scroll-snap-align:start;background:var(--sand);display:block}
.hint{font-size:14px;color:var(--mut);margin-top:6px}
.film{margin-top:30px}.film h2{font-size:28px;margin-bottom:12px}
.film video{display:block;width:min(100%,380px);aspect-ratio:9/16;object-fit:cover;background:var(--ink);border:1px solid var(--gold)}
.specs{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0;padding:0;list-style:none}
.specs li{background:var(--paper);border:1px solid var(--line);padding:6px 14px}
.price{font:700 24px 'Frank Ruhl Libre',serif;margin-top:20px}.about{max-width:62ch;color:var(--mut)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 22px;border-radius:2px;font:500 16px Heebo,sans-serif;text-decoration:none;border:0;cursor:pointer}
.btn.r{background:var(--terra);color:var(--paper)}.btn.o{background:transparent;box-shadow:inset 0 0 0 1px currentColor;color:var(--ink)}
.btn.g{background:#25d366;color:#fff}
.row{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.share{margin:40px 0;padding:24px;background:var(--paper);border:1px solid var(--line);border-top:3px solid var(--gold)}
.share pre{white-space:pre-wrap;font:15px/1.6 Heebo,sans-serif;background:var(--bg);padding:16px;margin:14px 0 0;max-height:320px;overflow:auto}
#msg{min-height:1.5em;color:var(--goldt);font-weight:500;margin-top:10px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px;margin-top:26px}
.card{background:var(--paper);border:1px solid var(--line)}.card img{width:100%;height:220px;object-fit:cover;display:block}
.card .bd{padding:18px}.card h3{font-size:24px}
.deal{text-align:center;padding:40px 16px 20px}.deal p{margin:0;font:700 clamp(26px,4vw,38px)/1.1 'Frank Ruhl Libre',serif}
.ft{padding:20px 0 90px;font-size:14px;color:var(--mut);border-top:1px solid var(--line)}
"""

SHARE_JS = """
const T=document.getElementById('t').textContent, msg=document.getElementById('msg');
const say=s=>msg.textContent=s;
async function copy(){try{await navigator.clipboard.writeText(T);return true}catch(e){return false}}
document.getElementById('cp').onclick=async()=>say(await copy()?'הטקסט הועתק. אפשר להדביק אותו בכל צ׳אט.':'לא הצלחתי להעתיק. סמנו את הטקסט והעתיקו ידנית.');
document.getElementById('wl').onclick=()=>{location.href='https://wa.me/?text='+encodeURIComponent(T)};
document.getElementById('wp').onclick=async()=>{
  say('מכין את התמונות…');
  try{
    const files=await Promise.all(IMGS.map(async(u,i)=>{const b=await (await fetch(u)).blob();return new File([b],'nechas-'+(i+1)+'.jpg',{type:'image/jpeg'})}));
    if(navigator.canShare&&navigator.canShare({files})){
      await copy();
      say('בחרו וואטסאפ ואת הלקוח. הטקסט גם הועתק, אם הוא לא מופיע ליד התמונות פשוט הדביקו אותו.');
      await navigator.share({files,text:T});
    }else{say('הדפדפן הזה לא שולח תמונות. שולח קישור עם תצוגה מקדימה במקום.');location.href='https://wa.me/?text='+encodeURIComponent(T)}
  }catch(e){if(e.name!=='AbortError')say('משהו לא עבד. נסו "שלח קישור בוואטסאפ".');else say('')}
};
"""


def page(title, desc, og_img, canon, body, extra_js=""):
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
{tracking}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="אבישר נכסים">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_img}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bellefair&family=Frank+Ruhl+Libre:wght@500;700&family=Heebo:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
<link rel="icon" type="image/png" href="/img/favicon-64.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
</head>
<body>
<div class="in">
<div class="bsd">בס״ד</div>
<div class="top"><a href="/">אבישר נכסים</a><small>טל אבישר · רישיון תיווך {LICENSE}</small></div>
{body}
<section class="deal"><p>בעזרת השם נעשה ונצליח</p></section>
<footer class="ft">© אבישר נכסים · טל אבישר, מתווך נדל״ן · רישיון תיווך {LICENSE} · <a href="tel:{PHONE}" dir="ltr">{PHONE}</a> · <a href="/nechasim/">כל הנכסים</a> · <a href="/privacy.html">מדיניות פרטיות</a> · <a href="/accessibility.html">נגישות</a></footer>
</div>
{extra_js}
</body>
</html>
"""


def prop_page(p):
    imgs = [f"{SITE}/img/{f}.jpg" for f, _ in p["images"]]
    sold = p["status"] == "נמכר"
    ask = urllib.parse.quote(f"היי טל, אשמח לפרטים על {p['title']} ב{p['area']}")
    body = f"""
<span class="st{' sold' if sold else ''}">{esc(p['status'])}</span>
<h1>{esc(p['title'])}</h1>
<div class="loc">{esc(p['place'])}</div>
<div class="gal">{''.join(f'<img src="/img/{f}.jpg" alt="{esc(p["title"])}: {esc(a)}">' for f, a in p['images'])}</div>
<div class="hint">החליקו לתמונות נוספות ({len(p['images'])} תמונות)</div>
{video_block(p)}
<ul class="specs">{''.join(f'<li>{esc(s)}</li>' for s in p['specs'])}</ul>
<div class="price">{esc(price_line(p))}</div>
<p class="about">{esc(p['about'])}</p>
<div class="row"><a class="btn r" href="https://wa.me/{WA}?text={ask}">לתיאום ביקור בוואטסאפ</a><a class="btn o" href="tel:{PHONE}">התקשרו: {PHONE}</a></div>
<section class="share">
<h2 style="font-size:26px">שליחת הנכס בוואטסאפ</h2>
<div class="row" style="margin-top:14px">
<button class="btn g" id="wp" type="button">שלח בוואטסאפ עם התמונות</button>
<button class="btn o" id="wl" type="button">שלח קישור בוואטסאפ</button>
<button class="btn o" id="cp" type="button">העתק טקסט</button>
</div>
<div id="msg" aria-live="polite"></div>
<pre id="t">{esc(wa_text(p))}</pre>
</section>"""
    desc = f"{p['title']} {p['status']} ב{p['area']}. " + ", ".join(p["specs"][:4]) + "."
    js = f"<script>const IMGS={json.dumps(imgs)};{SHARE_JS}</script>" + video_schema(p)
    return page(f"{p['title']} {p['status']}, {p['area']} | אבישר נכסים", desc, imgs[0], url_of(p), body, js)


def broker_page(p):
    imgs = [f"{SITE}/img/{f}.jpg" for f, _ in p["images"]]
    t = broker_text(p)
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{esc(p['title'])} {esc(p['status'])}, {esc(p['area'])}</title>
<meta property="og:title" content="{esc(p['title'])} {esc(p['status'])}, {esc(p['area'])}">
<meta property="og:description" content="{esc(', '.join(p['specs'][:4]))}">
<meta property="og:image" content="{imgs[0]}">
<link href="https://fonts.googleapis.com/css2?family=Bellefair&family=Frank+Ruhl+Libre:wght@500;700&family=Heebo:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><div class="in">
<div class="bsd">בס״ד</div>
<div class="share" style="margin-top:14px;border-top-color:var(--terra)"><b>גרסה למתווכים:</b> מחיר, תמונות ופרטי הנכס, בלי פרטי קשר. אפשר להעביר ללקוחות כמו שזה.</div>
<span class="st">{esc(p['status'])}</span>
<h1>{esc(p['title'])}</h1>
<div class="loc">{esc(p['place'])}</div>
<div class="gal">{''.join(f'<img src="/img/{f}.jpg" alt="{esc(a)}">' for f, a in p['images'])}</div>
<div class="hint">החליקו לתמונות נוספות ({len(p['images'])} תמונות)</div>
{video_block(p, agents=True)}
<ul class="specs">{''.join(f'<li>{esc(x)}</li>' for x in p['specs'])}</ul>
<div class="price">{esc(price_line(p))}</div>
<section class="share">
<h2 style="font-size:26px">שליחה למתווך</h2>
<div class="row" style="margin-top:14px">
<button class="btn g" id="wp" type="button">שלח בוואטסאפ עם התמונות</button>
<button class="btn o" id="wl" type="button">שלח טקסט בלבד</button>
<button class="btn o" id="cp" type="button">העתק טקסט</button>
</div>
<div id="msg" aria-live="polite"></div>
<pre id="t">{esc(t)}</pre>
</section>
<section class="deal"><p>בעזרת השם נעשה ונצליח</p></section>
</div>
<script>const IMGS={json.dumps(imgs)};{SHARE_JS}</script>
</body></html>
"""


def index_page():
    cards = "".join(f"""<article class="card"><a href="{p['slug']}/"><img src="/img/{p['images'][0][0]}.jpg" alt="{esc(p['title'])}"></a>
<div class="bd"><span class="st" style="margin:0{';background:var(--ink)' if p['status']=='נמכר' else ''}">{esc(p['status'])}</span><h3 style="margin-top:8px">{esc(p['title'])}</h3><div class="loc">{esc(p['place'])}</div>
<div class="row" style="margin-top:14px"><a class="btn r" href="{p['slug']}/">לכל הפרטים</a></div></div></article>""" for p in props)
    body = f"""<h1 style="margin-top:26px">הנכסים שלי</h1><p class="about">נכסים נבחרים למכירה ולהשכרה, עם תמונות, מחיר וכל הפרטים.</p><div class="cards">{cards}</div>
<div style="margin-top:32px;padding:24px;border:1px solid var(--gold);display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between"><div><h2 style="font-size:24px;margin:0">לא מצאתם כאן את הנכס שלכם?</h2><p class="about" style="margin:6px 0 0">ספרו לי מה אתם מחפשים, באיזה אזור ובאיזה תקציב, ואחזור אליכם עם נכסים שמתאימים לכם, גם כאלה שעוד לא פורסמו.</p></div><a class="btn r" href="https://wa.me/972502299882?text=%D7%94%D7%99%D7%99%20%D7%98%D7%9C%2C%20%D7%90%D7%A0%D7%99%20%D7%9E%D7%97%D7%A4%D7%A9%20%D7%A0%D7%9B%D7%A1%20%D7%95%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A9%D7%9E%D7%95%D7%A2%20%D7%9E%D7%94%20%D7%99%D7%A9%20%D7%90%D7%A6%D7%9C%D7%9A">ספרו לי מה אתם מחפשים</a></div>"""
    return page("הנכסים של אבישר נכסים | טל אבישר", "נכסים למכירה ולהשכרה בראשון לציון ובבאר יעקב, אבישר נכסים.",
                f"{SITE}/img/{props[0]['images'][0][0]}.jpg", f"{SITE}/nechasim/", body)


for p in props:
    d = ROOT / "nechasim" / p["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(prop_page(p), encoding="utf-8")
    (d / "whatsapp.txt").write_text(wa_text(p), encoding="utf-8")
    (d / "m").mkdir(exist_ok=True)
    (d / "m" / "index.html").write_text(broker_page(p), encoding="utf-8")
    (d / "m" / "whatsapp.txt").write_text(broker_text(p), encoding="utf-8")
(ROOT / "nechasim/index.html").write_text(index_page(), encoding="utf-8")

# Keep the sitemap in step with the property pages.
sm = ROOT / "sitemap.xml"
s = re.sub(r"\s*<url><loc>https://talavisar.co.il/nechasim/[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>", "", sm.read_text(encoding="utf-8"))
add = "".join(f"\n  <url><loc>{u}</loc><lastmod>{datetime.date.today()}</lastmod></url>" for u in [f"{SITE}/nechasim/"] + [url_of(p) for p in props])
sm.write_text(s.replace("\n</urlset>", add + "\n</urlset>"), encoding="utf-8")
print("built", len(props), "property pages")
