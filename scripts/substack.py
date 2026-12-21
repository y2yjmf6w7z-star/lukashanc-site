"""Fetch the newest posts from lukashanc.substack.com and save them to posts.json for the website."""
import json, urllib.request, urllib.parse

SITE = "https://lukashanc.substack.com"
SECTIONS = {529552: "atlas", 529554: "along-the-way"}

data, cursor = [], None
for _ in range(20):
    url = f"{SITE}/api/v1/archive?sort=new&limit=12" + (f"&cursor={urllib.parse.quote(cursor)}" if cursor else "")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    page = json.load(urllib.request.urlopen(req, timeout=30))
    if isinstance(page, list):
        data += page; break
    data += page.get("posts", [])
    cursor = page.get("nextCursor")
    if not cursor:
        break
posts = []
for p in data:
    if p.get("audience") not in (None, "everyone", "only_free"):
        continue
    posts.append({
        "title": p.get("title"),
        "subtitle": p.get("subtitle") or "",
        "url": p.get("canonical_url"),
        "date": (p.get("post_date") or "")[:10],
        "section": SECTIONS.get(p.get("section_id"), "other"),
    })
with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=1)
print(len(posts), "posts")
