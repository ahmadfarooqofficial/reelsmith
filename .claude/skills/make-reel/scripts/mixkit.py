"""Download Mixkit clips after checking each page shows the Mixkit free licence.

Usage: python mixkit.py <out_dir> <search,terms> <id> [<id> ...]
Search terms are Mixkit category slugs used to find each clip's page. Logs to <out_dir>/sources.md.
"""
import os
import re
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
LICENSE = "Mixkit Stock Video Free License"


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


out, terms, ids = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
os.makedirs(out, exist_ok=True)
pages = {}
for term in terms:
    html = get(f"https://mixkit.co/free-stock-video/{term}/").decode("utf-8", "ignore")
    for slug, vid in re.findall(r'href="/free-stock-video/([a-z0-9-]+?)-(\d+)/"', html):
        pages.setdefault(vid, f"https://mixkit.co/free-stock-video/{slug}-{vid}/")

log = open(os.path.join(out, "sources.md"), "a", encoding="utf-8")
for vid in ids:
    page = pages.get(vid)
    if not page:
        print(vid, "page not found")
        continue
    html = get(page).decode("utf-8", "ignore")
    if LICENSE not in html:
        print(vid, "SKIPPED: licence not confirmed")
        continue
    urls = [f"https://assets.mixkit.co/videos/{vid}/{vid}-1080.mp4"]
    urls += re.findall(r'"contentUrl":"(https://assets\.mixkit\.co/[^"]+)"', html)
    dest = os.path.join(out, f"mk{vid}.mp4")
    for u in urls:
        try:
            data = get(u)
        except Exception:
            continue
        if len(data) > 200_000:
            open(dest, "wb").write(data)
            log.write(f"- mk{vid}.mp4: {page} ({LICENSE}) file {u}\n")
            print(vid, "ok", len(data) // 1_000_000, "MB", u)
            break
    else:
        print(vid, "download failed")
log.close()
