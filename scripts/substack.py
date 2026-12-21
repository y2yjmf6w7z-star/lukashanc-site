"""Fetch the newest posts from lukashanc.substack.com (one RSS feed per section) and save them to posts.json."""
import json, urllib.request, email.utils
import xml.etree.ElementTree as ET

SITE = "https://lukashanc.substack.com"
SECTIONS = ["atlas", "along-the-way"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; lukashanc.com feed reader)", "Accept": "application/rss+xml, application/xml"}

posts = []
for section in SECTIONS:
    req = urllib.request.Request(f"{SITE}/feed?section={section}", headers=HEADERS)
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    for item in root.iter("item"):
        date = item.findtext("pubDate") or ""
        try:
            date = email.utils.parsedate_to_datetime(date).date().isoformat()
        except (TypeError, ValueError):
            date = ""
        posts.append({
            "title": (item.findtext("title") or "").strip(),
            "subtitle": (item.findtext("description") or "").strip(),
            "url": (item.findtext("link") or "").strip(),
            "date": date,
            "section": section,
        })

if not posts:
    raise SystemExit("No posts found; keeping the existing posts.json")
posts.sort(key=lambda p: p["date"], reverse=True)
with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=1)
print(len(posts), "posts")
