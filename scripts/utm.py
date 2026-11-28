"""Add UTM tags to each deal's main link in README.md, so makers can see visits from this list.
Links that already carry utm_ tags, and links to GoStudio or GitHub, are left as they are.
Run: python scripts/utm.py"""
import re
from pathlib import Path
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

README = Path(__file__).resolve().parent.parent / "README.md"
TAGS = {"utm_source": "gostudio-curated-deals", "utm_medium": "github", "utm_campaign": "bfcm2026"}
SKIP = ("gostudio.ai", "github.com")
DEAL_LINK = re.compile(r"^(- \*\*\[.+?\]\()(.+?)(\)\*\*: )", re.M)


def tag(url):
    p = urlparse(url)
    host = (p.hostname or "").lower()
    if any(host == s or host.endswith("." + s) for s in SKIP):
        return url
    q = parse_qsl(p.query, keep_blank_values=True)
    if any(k.lower().startswith("utm_") for k, _ in q):
        return url
    return urlunparse(p._replace(query=urlencode(q + list(TAGS.items()))))


def main():
    text = README.read_text(encoding="utf-8")
    new = DEAL_LINK.sub(lambda m: m.group(1) + tag(m.group(2)) + m.group(3), text)
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
