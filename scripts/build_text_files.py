"""Rebuild llms.txt and feed.xml from data.json.

Usage:
    python3 scripts/build_text_files.py

Run this after every change to data.json. The "About" section at the top of
llms.txt is kept as it is; everything below it is regenerated. The feed holds
the newest FEED_SIZE items that have a link and at least a year and month; a
date without a day counts as the first of the month.
"""
import datetime
import json
import re
from email.utils import format_datetime
from xml.sax.saxutils import escape

FEED_SIZE = 60


def newest_first(records):
    dated = [r for r in records if re.match(r"\d{4}", r.get("date") or "")]
    undated = [r for r in records if r not in dated]
    return sorted(dated, key=lambda r: r["date"], reverse=True) + undated


def stamp(record):
    return f"[{record['date']}] " if record.get("date") else ""


def press_description(p):
    """Same wording as pressFallback() in index.html."""
    status = (p.get("status") or "").lower()
    outlet = p["outlet"]
    if "interview" in status:
        return f"An interview with Trey Ford, published by {outlet}."
    if "mention" in status:
        return f"Trey Ford is mentioned in this coverage by {outlet}."
    if "appointment" in status:
        return f"News of Trey Ford's new role, reported by {outlet}."
    if "not confirmed" in status:
        return f"Coverage by {outlet}."
    return f"Includes comments from Trey Ford, published by {outlet}."


def build_llms(data, about):
    years = [r["date"][:4] for r in data["speaking"] + data["press"]
             if re.match(r"\d{4}", r.get("date") or "")]
    span = f"{min(years)}-{max(years)}"
    total = sum(len(records) for records in data.values())
    out = [about.rstrip(), "", "## Corpus Summary", "",
           f"- {len(data['speaking'])} speaking engagements ({span})",
           f"- {len(data['press'])} press appearances ({span})",
           f"- {len(data['authored'])} authored works",
           f"- {len(data['profiles'])} industry profiles",
           f"- Total: {total} items", "", "## Speaking Engagements", ""]
    for s in newest_first(data["speaking"]):
        out.append(f"- {stamp(s)}{s['event']}: {s['title']} ({s['format']})")
        for label, field in (("Video", "video"), ("Source", "proof"), ("Slides", "slides")):
            if (s.get(field) or "").startswith("http"):
                out.append(f"  {label}: {s[field]}")
        if s.get("summary"):
            out.append(f"  Summary: {s['summary']}")
        if s.get("record_note"):
            out.append(f"  Record: {s['record_note']}")
    out += ["", "## Press Coverage", ""]
    for p in newest_first(data["press"]):
        employer = f" (while at {p['employer']})" if p.get("employer") else ""
        out.append(f"- {stamp(p)}{p['outlet']}: {p['headline']}{employer}")
        if p.get("link"):
            out.append(f"  Link: {p['link']}")
        if p.get("record_note"):
            out.append(f"  Record: {p['record_note']}")
    for heading, key in (("Authored Works", "authored"), ("Industry Profiles", "profiles")):
        out += ["", f"## {heading}", ""]
        for r in newest_first(data[key]):
            out.append(f"- {stamp(r)}{r['headline']} ({r['outlet']})")
            out.append(f"  Link: {r['link']}")
    out += ["", "---", f"Generated: {datetime.date.today()}",
            "Source: https://media.asktrey.com/data.json"]
    return "\n".join(out)


def build_feed(data):
    entries = []
    for p in data["press"]:
        entries.append((p.get("date"), p["headline"], p.get("link"), press_description(p)))
    for s in data["speaking"]:
        link = s.get("video") or s.get("proof") or s.get("slides")
        text = s.get("summary") or f"{s['format']} at {s['event']}."
        entries.append((s.get("date"), s["title"], link, text))
    for a in data["authored"]:
        text = f"An article written by Trey Ford, published by {a['outlet']}."
        entries.append((a.get("date"), a["headline"], a.get("link"), text))
    for p in data["profiles"]:
        text = f"A biographical profile of Trey Ford published by {p['outlet']}."
        entries.append((p.get("date"), p["headline"], p.get("link"), text))
    entries = [((e[0] + "-01")[:10], *e[1:]) for e in entries
               if e[2] and re.fullmatch(r"\d{4}-\d\d(-\d\d)?", e[0] or "")]
    entries.sort(key=lambda e: e[0], reverse=True)
    now = datetime.datetime.now(datetime.timezone.utc)
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0">', "<channel>",
           "  <title>Trey Ford — Media Archive</title>",
           "  <link>https://media.asktrey.com</link>",
           "  <description>Press appearances, speaking engagements, interviews, "
           "and published writing.</description>",
           "  <language>en-us</language>",
           f"  <lastBuildDate>{format_datetime(now)}</lastBuildDate>"]
    for date, title, link, text in entries[:FEED_SIZE]:
        day = datetime.datetime.fromisoformat(date).replace(tzinfo=datetime.timezone.utc)
        out += ["  <item>",
                f"    <title>{escape(title)}</title>",
                f"    <link>{escape(link)}</link>",
                f'    <guid isPermaLink="false">{escape(link)}-{date}</guid>',
                f"    <pubDate>{format_datetime(day)}</pubDate>",
                f"    <description>{escape(text)}</description>",
                "  </item>"]
    out += ["</channel>", "</rss>"]
    return "\n".join(out) + "\n"


def main():
    with open("data.json", encoding="utf-8") as f:
        data = json.load(f)
    with open("llms.txt", encoding="utf-8") as f:
        about = f.read().split("## Corpus Summary")[0]
    with open("llms.txt", "w", encoding="utf-8") as f:
        f.write(build_llms(data, about))
    with open("feed.xml", "w", encoding="utf-8") as f:
        f.write(build_feed(data))


if __name__ == "__main__":
    main()
