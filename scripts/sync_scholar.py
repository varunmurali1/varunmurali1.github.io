#!/usr/bin/env python3
"""Sync publications from Google Scholar into _publications/.

Every paper is one Markdown file with structured front matter (title, authors,
venue, year, type, arxiv, paperurl). Papers are matched on a normalised title,
so re-running the sync updates existing entries instead of creating duplicates:

* the best-capitalised title is kept (Scholar often lower-cases titles),
* a peer-reviewed venue replaces an arXiv preprint for the same paper,
* the original permalink is kept, and permalinks of merged duplicates become
  redirects, so old links keep working.

    python scripts/sync_scholar.py --author-id zvBNFb0AAAAJ   # fetch + merge
    python scripts/sync_scholar.py --offline                  # tidy existing files only
"""
import argparse
import glob
import html
import os
import re

import yaml

# ---------------------------------------------------------------- helpers


def norm_key(title):
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


def slugify(title):
    return re.sub(r"[^a-zA-Z0-9]+", "-", title.lower()).strip("-")


def caps(title):
    return sum(c.isupper() for c in title or "")


def clean_venue(venue, year):
    v = html.unescape(venue or "").strip()
    # Scholar appends ", <year>" (sometimes twice) and truncated page refs.
    for _ in range(2):
        v = re.sub(r",?\s*%s\s*$" % re.escape(str(year)), "", v).strip() if year else v
    v = re.sub(r",\s*[\d\s\-–]*…\s*$", "", v)      # ", 13714 …"
    v = re.sub(r"\s*…$", "", v)
    v = re.sub(r"^in the proceedings of\s+", "", v, flags=re.I)
    return v.strip(" ,")


def parse_authors(raw):
    raw = html.unescape(raw or "").strip()
    parts = re.split(r"\s+and\s+|,", raw)
    return [re.sub(r"\s+", " ", p).strip() for p in parts if p.strip()]


def authors_from_citation(citation):
    """Old files only stored a formatted citation: 'A, B, "Title." Venue'."""
    c = html.unescape(citation or "")
    head = c.split('"', 1)[0]
    return parse_authors(head.strip().rstrip(","))


def classify(venue):
    v = (venue or "").lower()
    if "patent" in v:
        return "patent"
    if "arxiv" in v or "preprint" in v:
        return "preprint"
    if "thesis" in v or "massachusetts institute of technology" in v or "dissertation" in v:
        return "thesis"
    if re.search(r"journal|transactions|letters|magazine|science|robotics and automation letters|field robotics", v):
        return "journal"
    if re.search(r"conference|proceedings|symposium|workshop|icra|iros|cvpr|iccv|rss|corl|isrr|iser|acc\b|cdc\b", v):
        return "conference"
    return "other"


KNOWN_VENUES = [
    (r"robotics and automation letters", "RA-L"),
    (r"international journal of robotics research", "IJRR"),
    (r"control systems letters", "L-CSS"),
    (r"transactions on robotics", "T-RO"),
    (r"field robotics", "FR"),
    (r"unmanned systems technology", "SPIE"),
    (r"experimental robotics", "ISER"),
    (r"intelligent robots and systems", "IROS"),
    (r"international conference on robotics and automation", "ICRA"),
]


def venue_short(venue, kind):
    v = venue or ""
    for pat, short in KNOWN_VENUES:
        if re.search(pat, v, re.I):
            return short
    m = re.findall(r"\(([A-Za-z][A-Za-z0-9\-/ ]{1,14})\)", v)
    if m:
        return m[-1].strip()
    return {"preprint": "arXiv", "patent": "Patent", "thesis": "PhD Thesis"}.get(kind, "Paper")


TYPE_RANK = {"journal": 4, "conference": 4, "thesis": 3, "patent": 3, "other": 2, "preprint": 1}


def arxiv_id(*texts):
    for t in texts:
        m = re.search(r"arxiv[:\s]*(\d{4}\.\d{4,5})", t or "", re.I) or \
            re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", t or "", re.I)
        if m:
            return m.group(1)
    return None


# ---------------------------------------------------------------- records


def load_existing(outdir):
    records = []
    for path in sorted(glob.glob(os.path.join(outdir, "*.md"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        year = int(str(fm.get("year") or fm.get("date", "1900"))[:4])
        authors = fm.get("authors")
        if isinstance(authors, str):
            authors = parse_authors(authors)
        if not authors:
            authors = authors_from_citation(fm.get("citation", ""))
        venue = clean_venue(fm.get("venue", ""), year)
        records.append({
            "path": path,
            "title": html.unescape(str(fm.get("title", ""))),
            "year": year,
            "venue": venue,
            "authors": authors,
            "type": fm.get("type") or classify(venue),
            "arxiv": fm.get("arxiv") or arxiv_id(venue, fm.get("citation")),
            "paperurl": fm.get("paperurl"),
            "permalink": fm.get("permalink"),
            "redirect_from": list(fm.get("redirect_from") or []),
            "featured": fm.get("featured"),
            "image": fm.get("image"),
            "body": m.group(2).strip(),
        })
    return records


def from_scholar(pub):
    bib = pub.get("bib", {})
    year = int(bib.get("pub_year") or 1900)
    venue = bib.get("citation") or bib.get("conference") or bib.get("journal") or bib.get("venue") or ""
    venue = clean_venue(venue, year)
    url = pub.get("pub_url") or pub.get("eprint_url")
    return {
        "path": None,
        "title": html.unescape(bib.get("title", "Untitled")),
        "year": year,
        "venue": venue,
        "authors": parse_authors(bib.get("author", "")),
        "type": classify(venue),
        "arxiv": arxiv_id(venue, url),
        "paperurl": url,
        "permalink": None,
        "redirect_from": [],
        "featured": None,
        "image": None,
        "body": "",
    }


def better(a, b):
    """True if record a should supply venue/year over record b."""
    return (TYPE_RANK.get(a["type"], 0), a["year"]) > (TYPE_RANK.get(b["type"], 0), b["year"])


def merge(group):
    """Collapse records that describe the same paper into one."""
    # Prefer an existing file as the base so permalink / hand edits survive.
    group = sorted(group, key=lambda r: (r["path"] is None, -caps(r["title"])))
    base = dict(group[0])
    for r in group[1:]:
        if caps(r["title"]) > caps(base["title"]):
            base["title"] = r["title"]
        if better(r, base):
            for k in ("year", "venue", "type"):
                base[k] = r[k]
        if len(" ".join(r["authors"])) > len(" ".join(base["authors"])):
            base["authors"] = r["authors"]   # Scholar's full names, e.g. "George J Pappas"
        for k in ("arxiv", "paperurl", "featured", "image"):
            base[k] = base[k] or r[k]
        if not base["body"] or base["body"].startswith("Use [Google Scholar]"):
            base["body"] = r["body"] if r["body"] and not r["body"].startswith("Use [Google Scholar]") else base["body"]
        if r["permalink"] and r["permalink"] != base["permalink"]:
            base["redirect_from"].append(r["permalink"])
        base["redirect_from"] += r["redirect_from"]
        base.setdefault("drop", []).append(r["path"])
    base["redirect_from"] = sorted(set(base["redirect_from"]) - {base["permalink"]})
    return base


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def write(rec, outdir):
    date = f"{rec['year']}-01-01"
    if not rec["permalink"]:
        rec["permalink"] = f"/publication/{date}-{slugify(rec['title'])}"
    path = rec["path"] or os.path.join(outdir, f"{date}-{slugify(rec['title'])}.md")
    lines = ["---",
             f"title: {q(rec['title'])}",
             "collection: publications",
             f"permalink: {rec['permalink']}",
             f"date: {date}",
             f"year: {rec['year']}",
             f"type: {rec['type']}",
             f"venue: {q(rec['venue'])}",
             f"venue_short: {q(venue_short(rec['venue'], rec['type']))}",
             f"authors: {q(', '.join(rec['authors']))}"]
    if rec["arxiv"]:
        lines.append(f"arxiv: {q(rec['arxiv'])}")
    if rec["paperurl"]:
        lines.append(f"paperurl: {q(rec['paperurl'])}")
    if rec["featured"]:
        lines.append("featured: true")
    if rec["image"]:
        lines.append(f"image: {q(rec['image'])}")
    if rec["redirect_from"]:
        lines.append("redirect_from:")
        lines += [f"  - {p}" for p in rec["redirect_from"]]
    lines.append("---")
    body = rec["body"] if rec["body"] and not rec["body"].startswith("Use [Google Scholar]") else ""
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n" + (body + "\n" if body else ""))
    for p in rec.get("drop", []):
        if p and p != path and os.path.exists(p):
            os.remove(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--author-id", help="Google Scholar user ID")
    ap.add_argument("--output", default="_publications", help="Output directory")
    ap.add_argument("--offline", action="store_true", help="Only normalise / de-duplicate existing files")
    args = ap.parse_args()
    if not args.offline and not args.author_id:
        ap.error("--author-id is required unless --offline is given")

    os.makedirs(args.output, exist_ok=True)
    records = load_existing(args.output)

    if not args.offline:
        from scholarly import scholarly
        author = scholarly.fill(scholarly.search_author_id(args.author_id), sections=["publications"])
        for pub in author.get("publications", []):
            records.append(from_scholar(scholarly.fill(pub)))

    groups = {}
    for r in records:
        groups.setdefault(norm_key(r["title"]), []).append(r)
    for group in groups.values():
        write(merge(group), args.output)
    print(f"{len(records)} records -> {len(groups)} publications")


if __name__ == "__main__":
    main()
