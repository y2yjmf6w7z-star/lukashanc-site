"""Fetch the newest posts from lukashanc.substack.com (one RSS feed per section) and save them to posts.json.

Substack blocks some data-center addresses (such as GitHub's), so if the feed can't be read directly,
it is read through the rss2json.com service instead.
"""
import json, urllib.request, urllib.parse, email.utils
import xml.etree.ElementTree as ET

SITE = "https://lukashanc.substack.com"
SECTIONS = ["atlas", "along-the-way"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; lukashanc.com feed reader)"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30).read()


def direct(feed):
    items = []
    for item in ET.fromstring(get(feed)).iter("item"):
        try:
            date = email.utils.parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()
        except (TypeError, ValueError):
            date = ""
        items.append((item.findtext("title"), item.findtext("description"), item.findtext("link"), date))
    return items


def via_rss2json(feed):
    data = json.loads(get("https://api.rss2json.com/v1/api.json?rss_url=" + urllib.parse.quote(feed, safe="")))
    if data.get("status") != "ok":
        raise RuntimeError(data.get("message"))
    return [(i.get("title"), i.get("description"), i.get("link"), (i.get("pubDate") or "")[:10]) for i in data["items"]]


posts = []
for section in SECTIONS:
    feed = f"{SITE}/feed?section={section}"
    try:
        items = direct(feed)
    except Exception as e:
        print("direct feed failed:", e)
        items = via_rss2json(feed)
    for title, desc, link, date in items:
        posts.append({"title": (title or "").strip(), "subtitle": "", "url": (link or "").strip(), "date": date, "section": section})

if not posts:
    raise SystemExit("No posts found; keeping the existing posts.json")
posts.sort(key=lambda p: p["date"], reverse=True)
with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=1)
print(len(posts), "posts")
