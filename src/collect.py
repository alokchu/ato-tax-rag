"""Download the ATO source pages listed in data/SOURCES.md into data/.

The seed data/ files are already committed, so you only need this when you
want to refresh them or add a new source (add the URL to data/SOURCES.md).
"""
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SOURCES_MD = DATA_DIR / "SOURCES.md"


def source_urls():
    """Pull the ato.gov.au URLs out of the SOURCES.md table."""
    text = SOURCES_MD.read_text()
    return re.findall(r"https://www\.ato\.gov\.au/\S+", text)


def slugify(url: str) -> str:
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    return f"ato-{slug}.md"


def fetch_markdown(url: str) -> str:
    html = requests.get(url, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.body
    # Keep headings, paragraphs, lists and tables; drop nav/footer noise.
    parts = []
    for el in main.find_all(["h1", "h2", "h3", "p", "li", "tr"]):
        text = " ".join(el.get_text(" ", strip=True).split())
        if not text:
            continue
        if el.name.startswith("h"):
            parts.append(f"\n{'#' * int(el.name[1])} {text}\n")
        elif el.name == "tr":
            cells = [c.get_text(" ", strip=True) for c in el.find_all(["th", "td"])]
            parts.append("| " + " | ".join(cells) + " |")
        else:
            parts.append(text)
    return "\n\n".join(parts)


def main():
    for url in source_urls():
        path = DATA_DIR / slugify(url)
        body = fetch_markdown(url)
        header = f"<!-- source: {url} | fetched: {time.strftime('%Y-%m-%d')} -->\n\n"
        path.write_text(header + body + "\n")
        print(f"{path.name}: {len(body)} chars")


if __name__ == "__main__":
    main()
