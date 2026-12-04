"""Builds the staging hub at _site/index.html.

Run by .github/workflows/deploy-staging.yml after every branch has been copied
into _site/<branch>/. For each branch it collects:
  - title, description and og:image from the branch's index.html
  - an optional staging.json in the branch root:
      {"client": "Knysna Yacht Co", "status": "in review", "note": "awaiting copy"}
    status: draft | in review | changes | approved | live
  - git details: last update, first commit, latest message, author, commit count
If a site has no og:image, a screenshot is taken with Playwright (when available).
"""
import datetime
import hashlib
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
REPO = sys.argv[2] if len(sys.argv) > 2 else ""
HERE = pathlib.Path(__file__).parent
OWNER, _, NAME = REPO.partition("/")
BASE_URL = f"https://{OWNER.lower()}.github.io/{NAME}/" if REPO else ""


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def meta(doc, *names):
    for n in names:
        for pat in (rf'<meta[^>]+(?:property|name)=["\']{re.escape(n)}["\'][^>]*content=["\']([^"\']*)',
                    rf'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']{re.escape(n)}["\']'):
            m = re.search(pat, doc, re.I)
            if m and m.group(1).strip():
                return html.unescape(m.group(1).strip())
    return ""


# ---------- collect ----------
(SITE / "_ca" / "thumbs").mkdir(parents=True, exist_ok=True)
for f in (HERE / "assets").iterdir():
    shutil.copy(f, SITE / "_ca" / f.name)

sites, need_shots = [], []
for ref in git("for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin").splitlines():
    if ref in ("HEAD", "main") or not (SITE / ref).is_dir():
        continue
    root = SITE / ref
    doc = (root / "index.html").read_text(errors="ignore") if (root / "index.html").exists() else ""
    t = re.search(r"<title>(.*?)</title>", doc, re.S | re.I)
    cfg = {}
    if (root / "staging.json").exists():
        try:
            cfg = json.loads((root / "staging.json").read_text())
        except Exception:
            cfg = {}
    sha = git("rev-parse", "--short", f"origin/{ref}")
    og = meta(doc, "og:image", "twitter:image")
    if og and not re.match(r"https?://", og):
        og = f"{ref}/{og.lstrip('./')}"
    slug = re.sub(r"[^a-z0-9]+", "-", ref.lower()).strip("-")
    thumb = og
    if not og and doc:
        thumb = f"_ca/thumbs/{slug}-{sha}.jpg"
        need_shots.append((root / "index.html", SITE / thumb))
    log = lambda fmt, *extra: git("log", *extra, f"--format={fmt}", f"origin/{ref}")
    sites.append({
        "branch": ref,
        "url": f"{ref}/",
        "title": html.unescape(t.group(1)).strip() if t else ref,
        "description": meta(doc, "description", "og:description"),
        "client": cfg.get("client") or (ref.split("/")[0] if "/" in ref else ""),
        "status": (cfg.get("status") or "").lower(),
        "note": cfg.get("note", ""),
        "thumb": thumb,
        "updated": log("%cI", "-1"),
        "created": git("log", "--reverse", "--format=%cI", f"origin/main..origin/{ref}").splitlines()[:1] or [log("%cI", "-1")],
        "message": log("%s", "-1"),
        "author": log("%an", "-1"),
        "commits": len(git("rev-list", f"origin/main..origin/{ref}").splitlines()),
        "sha": sha,
        "pages": sum(1 for _ in root.rglob("*.html")),
    })
    sites[-1]["created"] = sites[-1]["created"][0]

# ---------- screenshots for sites without an og:image ----------
if need_shots:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            for src, out in need_shots:
                try:
                    page.goto(src.resolve().as_uri(), wait_until="networkidle", timeout=20000)
                    page.wait_for_timeout(600)
                    page.screenshot(path=str(out), type="jpeg", quality=72)
                    print("screenshot", out.name)
                except Exception as err:
                    print("screenshot failed", src, err)
            browser.close()
    except Exception as err:
        print("playwright not available, using placeholders:", err)
for s in sites:
    if s["thumb"].startswith("_ca/thumbs/") and not (SITE / s["thumb"]).exists():
        s["thumb"] = ""

sites.sort(key=lambda s: s["updated"], reverse=True)
built = datetime.datetime.now(datetime.timezone.utc).isoformat()
data = json.dumps({"sites": sites, "repo": REPO, "base": BASE_URL, "built": built}).replace("</", "<\\/")

page = (HERE / "template.html").read_text().replace("/*__DATA__*/null", data)
(SITE / "index.html").write_text(page)
print(f"hub: {len(sites)} sites")
