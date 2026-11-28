"""Refresh README.md: live / starts-soon / ended status on every deal, deal counts in the
Contents, and the "N deals listed · Updated <date>" line. Run: python scripts/update_stats.py"""
import datetime
import re
import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
DEAL = re.compile(r"^(- \*\*\[.+?\]\(.+?\)\*\*: .*? · 🗓 )(.*?)((?:<br>.*)?)$")
DATE = re.compile(r"[A-Z][a-z]{2} \d{1,2}, \d{4}")
TOC = re.compile(r"^(\* \S+ \[(.+?)\]\(#.+?\) )\((\d+)\)")


def parse(d):
    try:
        return datetime.datetime.strptime(d, "%b %d, %Y").date()
    except ValueError:
        return None


def mark(dates, today):
    dates = re.sub(r"^(🟢|⏳)\s*", "", dates.strip()).strip("~").strip()
    found = [parse(d) for d in DATE.findall(dates)]
    found = [d for d in found if d]
    end = found[-1] if found else None
    start = found[0] if len(found) == 2 else None
    if end and end < today:
        return f"~~{dates}~~", True
    if start and start > today:
        return f"⏳ {dates}", False
    return f"🟢 {dates}", False


def main():
    today = datetime.date.today()
    lines = README.read_text(encoding="utf-8").split("\n")
    counts, section, total, in_code = {}, None, 0, False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if line.startswith("## "):
            section = line[3:].split(" ", 1)[1] if " " in line[3:] else line[3:]
            counts.setdefault(section, 0)
            continue
        m = DEAL.match(line)
        if m and section:
            new_dates, _ended = mark(m.group(2), today)
            lines[i] = m.group(1) + new_dates + m.group(3)
            counts[section] += 1
            total += 1
    for i, line in enumerate(lines):
        m = TOC.match(line)
        if m and m.group(2) in counts:
            lines[i] = TOC.sub(lambda t: f"{t.group(1)}({counts[t.group(2)]})", line)
    stamp = today.strftime("%b ") + str(today.day) + today.strftime(", %Y")
    text = "\n".join(lines)
    text = re.sub(r"<!-- stats:start -->.*?<!-- stats:end -->",
                  f"<!-- stats:start -->🔥 <b>{total} deals listed</b> · Updated {stamp}<!-- stats:end -->", text)
    README.write_text(text, encoding="utf-8")
    print(f"{total} deals in {sum(1 for c in counts.values() if c)} categories")


if __name__ == "__main__":
    sys.exit(main())
