"""Split data/*.md into overlapping chunks with source metadata.

Output: data/chunks.jsonl, one JSON object per line:
    {"id": str, "text": str, "source_url": str, "section": str}

Keeping the URL and section heading on every chunk is what lets the answer
cite its sources later.
"""
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUT = DATA_DIR / "chunks.jsonl"

CHUNK_SIZE = 900      # characters, roughly 200-250 tokens
CHUNK_OVERLAP = 150


def read_doc(path: Path):
    text = path.read_text()
    m = re.search(r"<!-- source: (\S+) ", text)
    source_url = m.group(1) if m else str(path.name)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()
    return source_url, text


def split_by_section(text: str):
    """Yield (section_heading, section_text) pairs."""
    sections = re.split(r"(?m)^(#{1,3} .+)$", text)
    heading = "Introduction"
    for part in sections:
        if part.startswith("#"):
            heading = part.lstrip("# ").strip()
        elif part.strip():
            yield heading, part.strip()


def chunk_section(text: str):
    """Sliding-window chunks over one section's text."""
    start = 0
    while start < len(text):
        yield text[start:start + CHUNK_SIZE]
        start += CHUNK_SIZE - CHUNK_OVERLAP


def main():
    n = 0
    with OUT.open("w") as f:
        for path in sorted(DATA_DIR.glob("ato-*.md")):
            source_url, text = read_doc(path)
            for section, sec_text in split_by_section(text):
                for i, chunk in enumerate(chunk_section(sec_text)):
                    rec = {
                        "id": f"{path.stem}#{n}",
                        "text": chunk,
                        "source_url": source_url,
                        "section": section,
                    }
                    f.write(json.dumps(rec) + "\n")
                    n += 1
    print(f"wrote {n} chunks to {OUT.name}")


if __name__ == "__main__":
    main()
