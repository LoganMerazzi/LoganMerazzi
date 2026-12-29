"""Write the latest blog posts into README.md, between the BLOG markers."""
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://blog.merazzi.com.br/index.xml"
SKIP = re.compile(r"^(teste|exemplo)\b", re.I)

request = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
with urllib.request.urlopen(request, timeout=30) as response:
    items = ET.parse(response).getroot().iter("item")
posts = [
    (parsedate_to_datetime(i.findtext("pubDate")), i.findtext("title").strip(), i.findtext("link"))
    for i in items
    if i.findtext("pubDate") and not SKIP.match(i.findtext("title").strip())
]
posts.sort(reverse=True)
if not posts:
    raise SystemExit("no posts found, README left unchanged")

lines = "\n".join(f"- [{title}]({link}) · {date:%b %Y}" for date, title, link in posts[:5])
with open("README.md", encoding="utf-8") as f:
    readme = f.read()
readme = re.sub(
    r"(<!-- BLOG:START -->).*?(<!-- BLOG:END -->)",
    lambda m: f"{m[1]}\n{lines}\n{m[2]}",
    readme,
    flags=re.S,
)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
