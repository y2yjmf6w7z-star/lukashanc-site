"""Fetch the newest posts from lukashanc.substack.com and save them to posts.json for the website."""
import json, urllib.request

SITE = "https://lukashanc.substack.com"
SECTIONS = {529552: "atlas", 529554: "along-the-way"}

req = urllib.request.Request(f"{SITE}/api/v1/archive?sort=new&limit=12", headers={"User-Agent": "lukashanc.com feed"})
data = json.load(urllib.request.urlopen(req, timeout=30))
if isinstance(data, dict):
    data = data.get("posts", [])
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
