"""Builds the branded index of all staging sites at _site/index.html.

Run by .github/workflows/deploy-staging.yml after every branch has been
copied into _site/<branch>/. Reads branch details from git.
"""
import datetime
import html
import pathlib
import re
import shutil
import subprocess
import sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
HERE = pathlib.Path(__file__).parent
SAST = datetime.timezone(datetime.timedelta(hours=2))


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def page_title(branch):
    index = SITE / branch / "index.html"
    if not index.exists():
        return ""
    m = re.search(r"<title>(.*?)</title>", index.read_text(errors="ignore"), re.S | re.I)
    return html.unescape(m.group(1)).strip() if m else ""


branches = []
for ref in git("for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin").splitlines():
    if ref in ("HEAD", "main") or not (SITE / ref).is_dir():
        continue
    when = datetime.datetime.fromisoformat(git("log", "-1", "--format=%cI", f"origin/{ref}")).astimezone(SAST)
    branches.append({
        "name": ref,
        "title": page_title(ref),
        "when": when,
        "msg": git("log", "-1", "--format=%s", f"origin/{ref}"),
        "author": git("log", "-1", "--format=%an", f"origin/{ref}"),
    })
branches.sort(key=lambda b: b["when"], reverse=True)

# brand assets
(SITE / "_ca").mkdir(parents=True, exist_ok=True)
for f in (HERE / "assets").iterdir():
    shutil.copy(f, SITE / "_ca" / f.name)


def row(i, b):
    e = lambda s: html.escape(s, quote=True)
    name = e(b["title"] or b["name"])
    return f"""
      <div class="row">
        <em>{i:02d}</em>
        <a class="main" href="{e(b["name"])}/">
          <span class="name">{name}</span>
          <span class="sub">{e(b["msg"])} · {e(b["author"])}</span>
        </a>
        <span class="when">{b["when"].strftime("%-d %b %Y").lower()}</span>
        <a class="branch" href="https://github.com/{e(REPO)}/tree/{e(b["name"])}">{e(b["name"])} ↗</a>
        <a class="open" href="{e(b["name"])}/" aria-label="open {name}">open →</a>
      </div>"""


REPO = sys.argv[2] if len(sys.argv) > 2 else ""
now = datetime.datetime.now(SAST)
stamp = now.strftime("%-d %b %Y, %H:%M").lower()
count = len(branches)
rows = "".join(row(i + 1, b) for i, b in enumerate(branches)) or '<p class="empty">no staging sites yet. create a branch from main and push it.</p>'
plural = "site" if count == 1 else "sites"

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#17181B">
<title>staging · conversion advantage</title>
<style>
@font-face{{font-family:"CA Display";src:url(_ca/Coolvetica-Regular.woff2) format("woff2");font-weight:100 900;font-display:swap}}
@font-face{{font-family:"CA Text";src:url(_ca/NeueMontreal-Regular.otf) format("opentype");font-weight:300 400;font-display:swap}}
@font-face{{font-family:"CA Text";src:url(_ca/NeueMontreal-Medium.otf) format("opentype");font-weight:500 600;font-display:swap}}
@font-face{{font-family:"CA Mono";src:url(_ca/GeistMono-Regular.woff2) format("woff2");font-weight:400;font-display:swap}}
:root{{--cream:#FAF7F4;--ink:#17181B;--slate:#505364;--mist:#EDEDED;--line:rgba(23,24,27,.14);--line-inv:rgba(250,247,244,.16);
--grad:linear-gradient(90deg,#FD9D23 0%,#FF4A1D 25%,#F33189 50%,#C658ED 75%,#627AFF 100%);
--display:"CA Display",ui-sans-serif,system-ui,sans-serif;--text:"CA Text",ui-sans-serif,system-ui,sans-serif;--mono:"CA Mono",ui-monospace,Menlo,monospace;
--gutter:clamp(16px,4vw,56px)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--cream);color:var(--ink);font:400 17px/1.55 var(--text);letter-spacing:-.025em;text-transform:lowercase;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
.grad{{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
/* nav */
nav{{position:absolute;inset:0 0 auto;z-index:10;height:72px;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:0 var(--gutter);color:var(--cream)}}
nav img{{height:15px;width:auto;display:block}}
nav .mid{{font-size:13px;letter-spacing:.04em}}
nav .right{{justify-self:end;display:flex;gap:22px;font-size:13px;letter-spacing:.04em}}
nav .right span{{opacity:.6}}
/* hero */
.hero{{position:relative;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;color:var(--cream);
background:linear-gradient(rgba(23,24,27,.18),rgba(23,24,27,.32)),url(_ca/knysna-lagoon.webp) center/cover;padding:120px var(--gutter) 140px}}
.eyebrow,.tagline{{font:400 clamp(12px,1.2vw,17px)/1 var(--mono);letter-spacing:.032em;text-transform:uppercase}}
h1{{margin:.2em 0 .25em;font:600 clamp(110px,24vw,300px)/.8 var(--display);letter-spacing:-.035em}}
.tagline span{{opacity:.6;margin:0 .8em}}
.hero .foot{{position:absolute;left:var(--gutter);right:var(--gutter);bottom:28px;display:flex;justify-content:space-between;gap:20px;font-size:13px}}
/* list (faq pattern) */
.list{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:clamp(40px,6vw,96px);padding:clamp(80px,10vw,160px) var(--gutter)}}
.intro{{position:sticky;top:100px;align-self:start}}
h2{{margin:0 0 24px;font:600 clamp(56px,6.6vw,96px)/.86 var(--display);letter-spacing:-.035em}}
.intro p{{margin:0 0 32px;max-width:300px;font-size:15px;color:var(--slate)}}
.btn{{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 20px;border-radius:12px;background:var(--ink);color:var(--cream);font-size:14px;position:relative;box-shadow:0 10px 30px -8px rgba(243,49,137,.55),-12px 8px 30px -14px rgba(253,157,35,.6),12px 8px 30px -14px rgba(98,122,255,.6);transition:transform .3s}}
.btn:hover{{transform:translateY(-2px)}}
.rows{{border-top:1px solid var(--line)}}
.row{{display:grid;grid-template-columns:44px minmax(0,1fr) auto auto auto;align-items:center;gap:8px 28px;padding:22px 0;border-bottom:1px solid var(--line)}}
.row em{{font-style:normal;font-size:13px;font-weight:500;color:var(--slate)}}
.row .main{{display:flex;flex-direction:column;gap:2px;min-width:0}}
.row .name{{font-size:clamp(18px,1.6vw,22px);line-height:1.25}}
.row .sub{{font-size:13px;color:var(--slate);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.row .when,.row .branch{{font-size:13px;color:var(--slate);white-space:nowrap}}
.row .branch:hover{{color:var(--ink)}}
.row .open{{font-size:14px;font-weight:500;padding:8px 14px;border-radius:999px;border:1px solid var(--line);white-space:nowrap;transition:background .2s,color .2s}}
.row:hover .open{{background:var(--ink);color:var(--cream);border-color:var(--ink)}}
.row:hover .name{{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}}
.empty{{font-size:18px;color:var(--slate);padding:22px 0}}
/* footer */
footer{{background:var(--ink);color:var(--cream);padding:72px var(--gutter) 28px}}
.big{{display:flex;flex-wrap:wrap;gap:0 .45em;font:600 clamp(48px,8.8vw,128px)/.95 var(--display);letter-spacing:-.035em;margin-bottom:72px}}
.big a:hover{{opacity:.6}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr));gap:32px;font-size:13px;margin-bottom:56px}}
.cols h4{{margin:0 0 10px;font-weight:500;font-size:13px}}
.cols p{{margin:0;opacity:.7;line-height:1.9}}
.legal{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:16px;border-top:1px solid var(--line-inv);padding-top:24px;font-size:12px;opacity:.85}}
@media (max-width:860px){{
 .list{{grid-template-columns:1fr}}.intro{{position:static}}
 .row{{grid-template-columns:32px minmax(0,1fr) auto}}.row .when,.row .branch{{display:none}}
 nav .mid{{display:none}}nav{{grid-template-columns:1fr auto}}
 .hero .foot{{justify-content:center}}.hero .foot span:last-child{{display:none}}
}}
</style>
</head>
<body>
<nav aria-label="main">
  <a href="https://conversionadvantage.com/"><img src="_ca/ca-wordmark-inline-creme.png" alt="conversion advantage"></a>
  <span class="mid">[ staging ]</span>
  <div class="right"><span>({count} {plural})</span><a href="https://conversionadvantage.com/">website →</a></div>
</nav>

<header class="hero">
  <p class="eyebrow">conversion advantage · client previews</p>
  <h1>staging</h1>
  <p class="tagline">work in progress<span>|</span>{count} {plural} live · rebuilt {stamp}</p>
  <div class="foot"><a href="#sites">scroll for sites</a><span>milkwood square, knysna · {now.strftime("%H:%M")}</span></div>
</header>

<main class="list" id="sites">
  <div class="intro">
    <h2>staging <span class="grad">sites.</span></h2>
    <p>work-in-progress pages for client review, newest first. hidden from search engines, but anyone with a link can open them.</p>
    <a class="btn" href="https://github.com/{html.escape(REPO)}">view the repo →</a>
  </div>
  <div class="rows">{rows}
  </div>
</main>

<footer>
  <div class="big"><a href="https://conversionadvantage.com/">home</a><a href="https://conversionadvantage.com/success-stories/">work</a><a href="https://conversionadvantage.com/#services">services</a><a href="https://conversionadvantage.com/about-us/">about</a><a href="https://conversionadvantage.com/contact-us/">contact</a></div>
  <div class="cols">
    <div><h4>staging</h4><p>one branch = one site<br>new site: branch from main, push</p></div>
    <div><h4>talk</h4><p>info@conversionadvantage.com<br>+27 (0) 72 619 0955</p></div>
    <div><h4>visit</h4><p>f02a &amp; f02b milkwood square<br>48 main rd, knysna, 6571</p></div>
  </div>
  <div class="legal"><span>© 2026 conversion advantage. all rights reserved.</span><span>made in milkwood square with <span class="grad">intent.</span></span></div>
</footer>
</body>
</html>
"""
(SITE / "index.html").write_text(page)
print(f"index: {count} sites")
