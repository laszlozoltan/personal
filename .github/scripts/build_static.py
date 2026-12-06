"""Build static copies of the SPA for search engines.
   /personal/            Hungarian home (index.html itself, prerendered)
   /personal/<lang>/<route>/index.html   one copy per page and language
   sitemap.xml
Runs automatically (GitHub Action "Build static pages") after every index.html change.
   Manual use: python3 .github/scripts/build_static.py .   (needs: pip install playwright; python -m playwright install chromium)"""
import sys, os, re, json, shutil, subprocess, time, html, datetime
from playwright.sync_api import sync_playwright

SITE = sys.argv[1]
ROOT = "https://laszlozoltan.github.io/personal/"
LANGS = ["hu", "en", "ro"]
ROUTES = ["home", "highlights", "team", "research", "rozsagubacsok", "rosefarmlab", "rambling",
          "rambling-siberia", "rambling-china", "rambling-georgia", "rambling-turkey", "rambling-kazakhstan", "rambling-canada", "rambling-california",
          "akacmagdarazsak", "szitakotok", "cv", "publications", "activities", "teaching", "students",
          "outreach", "waspexpos", "beehost", "popsci", "blog", "contact"]
PORT = 8790

def url(l, r):
    if r == "home": return ROOT if l == "hu" else f"{ROOT}{l}/"
    return f"{ROOT}{l}/{r}/"

def out_path(l, r):
    if r == "home" and l == "hu": return os.path.join(SITE, "index.html")
    return os.path.join(SITE, l, "index.html") if r == "home" else os.path.join(SITE, l, r, "index.html")

src = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
# make idempotent: clear previous build output from the source
src = re.sub(r'<!--seo-->.*?<!--/seo-->', '<!--seo--><!--/seo-->', src, flags=re.S)
# one page per team member (TEAM entries with g:"phd" or g:"col") – new members are picked up automatically
ROUTES += ["team-" + i for i in re.findall(r'\{id:"([a-z0-9-]+)", g:"(?:lead|phd|col)"', src)]
src = re.sub(r'(<main id="content" tabindex="-1">).*?(</main>)', r'\1\2', src, flags=re.S)
src = re.sub(r'<nav class="seo-links".*?</nav>\n  </footer>', '\n  </footer>', src, flags=re.S)
assert '<!--seo--><!--/seo-->' in src and '<main id="content" tabindex="-1"></main>' in src

# render with a copy that does not count visits
srv = "/tmp/build_srv"
shutil.rmtree(srv, ignore_errors=True)
shutil.copytree(SITE, srv, ignore=shutil.ignore_patterns(".git", "hu", "en", "ro"))
open(os.path.join(srv, "index.html"), "w", encoding="utf-8").write(src.replace('const GC_CODE = "laszlozoltan";', 'const GC_CODE = "";'))
proc = subprocess.Popen(["python3", "-m", "http.server", str(PORT)], cwd=srv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)

pages = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for l in LANGS:
        ctx = b.new_context()
        pg = ctx.new_page()
        pg.route(re.compile(r"goatcounter|gc\.zgo\.at"), lambda r: r.abort())
        tok = os.environ.get("GITHUB_TOKEN")   # in the GitHub Action: avoids the API rate limit for the blog list
        if tok: pg.route("https://api.github.com/**", lambda r: r.continue_(headers={**r.request.headers, "authorization": f"Bearer {tok}"}))
        for r in ROUTES:
            pg.goto(f"http://localhost:{PORT}/?lang={l}#{r}", wait_until="networkidle")
            pg.wait_for_timeout(800)
            d = pg.evaluate("""() => {
              const c = document.querySelector('#content').cloneNode(true);
              c.querySelectorAll('#views,#orcidStatus,script').forEach(e => e.remove());
              const ol = c.querySelector('#orcidList'); if (ol) ol.innerHTML = '';
              const h = c.querySelector('h2');
              const ps = [...c.querySelectorAll('p')].map(p => p.textContent.replace(/\\s+/g,' ').trim()).filter(t => t.length > 60);
              return {html: c.innerHTML, h2: h ? h.textContent.trim() : '', p: ps[0] || '', meta: T[lang].meta_desc, T: T[lang]};
            }""")
            pages[(l, r)] = d
        ctx.close()
    b.close()
proc.terminate()

def trim(t, n=158):
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:–-") + "…"

PERSON = {
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "WebSite", "@id": ROOT + "#site", "name": "WaspBeeScapes", "url": ROOT,
     "inLanguage": ["hu", "en", "ro"], "author": {"@id": ROOT + "#me"}},
    {"@type": "Person", "@id": ROOT + "#me", "name": "Zoltán László", "alternateName": "László Zoltán",
     "jobTitle": "Associate Professor", "email": "mailto:zoltan.laszlo@ubbcluj.ro", "url": ROOT,
     "image": ROOT + "photo.jpg",
     "affiliation": {"@type": "CollegeOrUniversity", "name": "Babeș-Bolyai University", "url": "https://www.ubbcluj.ro"},
     "sameAs": ["https://orcid.org/0000-0001-5064-4785"],
     "knowsAbout": ["gall wasps", "Diplolepis", "wild roses", "solitary bees", "solitary wasps", "parasitoids",
                    "insect–plant interactions", "ecological networks", "landscape ecology"]}]}
LD = '<script type="application/ld+json">' + json.dumps(PERSON, ensure_ascii=False) + '</script>'

def head_for(l, r, title, desc):
    alts = "".join(f'<link rel="alternate" hreflang="{x}" href="{url(x, r)}">\n' for x in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url("hu", r)}">\n'
    return f'<!--seo-->\n<link rel="canonical" href="{url(l, r)}">\n{alts}{LD}\n<!--/seo-->'

def esc(t): return html.escape(t, quote=True)

LANGNAME = {"hu": "magyar", "en": "English", "ro": "română"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]")
def base_title(l, r):
    d = pages[(l, r)]
    if r == "home": return f"WaspBeeScapes – László Zoltán | {d['T']['site_tag']}"
    return f"{EMOJI.sub('', d['h2']).strip()} – WaspBeeScapes"
TITLES = {}
for r in ROUTES:
    ts = {l: base_title(l, r) for l in LANGS}
    for l in LANGS:
        clash = sum(1 for x in LANGS if ts[x] == ts[l]) > 1
        TITLES[(l, r)] = f"{ts[l]} ({LANGNAME[l]})" if clash else ts[l]

FOOT = ["home", "publications", "research", "team", "highlights", "teaching", "students", "outreach", "blog", "contact"]
FOOT_LABEL = {"hu": "Oldaltérkép", "en": "Site map", "ro": "Harta site-ului"}
def rel(l, r):  # path relative to /personal/ (base of the copies, location of the root page)
    return url(l, r)[len(ROOT):] or "./"
def foot_links(l):
    t = pages[(l, "home")]["T"]
    key = {"home": "m_home", "publications": "m_pubs", "research": "m_research", "team": "m_team", "highlights": "m_high",
           "teaching": "m_teaching", "students": "m_students", "outreach": "m_outreach", "blog": "m_blog", "contact": "m_contact"}
    items = "".join(f'<a href="{rel(l, r)}">{t[key[r]]}</a>' for r in FOOT)
    return f'<nav class="seo-links" aria-label="{FOOT_LABEL[l]}">{items}</nav>\n  </footer>'

def localise(s, l):
    t = pages[(l, "home")]["T"]
    def sub(m):
        k = m.group(3)
        return m.group(1) + t[k] + m.group(4) if isinstance(t.get(k), str) else m.group(0)
    s = re.sub(r'(<(\w+)\b[^>]*\bdata-t="(\w+)"[^>]*>)[^<]*(</\2>)', sub, s)
    s = re.sub(r'data-tp="(\w+)" placeholder="[^"]*"', lambda m: f'data-tp="{m.group(1)}" placeholder="{html.escape(t[m.group(1)])}"', s)
    s = s.replace('aria-label="almenü"', f'aria-label="{html.escape(t["m_subtg"])}"')
    return s

written = []
for (l, r), d in pages.items():
    home = r == "home"
    title = TITLES[(l, r)]
    desc = trim(d["meta"] if home else (d["p"] or d["meta"]))
    s = src
    s = s.replace('<html lang="hu">', f'<html lang="{l}">', 1)
    s = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', s, count=1)
    s = s.replace(f'<meta property="og:url" content="{ROOT}">', f'<meta property="og:url" content="{url(l, r)}">', 1)
    s = s.replace("<!--seo--><!--/seo-->", head_for(l, r, title, desc), 1)
    s = s.replace("\n  </footer>", foot_links(l), 1)
    if l != "hu": s = localise(s, l)
    s = s.replace('<main id="content" tabindex="-1"></main>', f'<main id="content" tabindex="-1">{d["html"]}</main>', 1)
    if not (home and l == "hu"):
        depth = 1 if home else 2
        s = s.replace("<head>\n", f'<head>\n<base href="{"../" * depth}">\n', 1)
        ssr = json.dumps({"route": r, "lang": l, "title": title}, ensure_ascii=False)
        s = s.replace("\n<script>\n/* ---------- confirmed publications", f"\n<script>window.__SSR={ssr};</script>\n<script>\n/* ---------- confirmed publications", 1)
        assert "window.__SSR" in s, "SSR hook not inserted"
    p = out_path(l, r)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)
    written.append(p)

today = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for r in ROUTES:
    for l in LANGS:
        sm.append(f"<url><loc>{url(l, r)}</loc><lastmod>{today}</lastmod>" +
                  "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{url(x, r)}"/>' for x in LANGS) + "</url>")
sm.append("</urlset>")
open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
print(len(written), "pages written; sitemap with", len(ROUTES) * len(LANGS), "urls")
for (l, r), d in sorted(pages.items()):
    if not d["h2"] or not d["p"]: print("check:", l, r, repr(d["h2"]), len(d["p"]))
