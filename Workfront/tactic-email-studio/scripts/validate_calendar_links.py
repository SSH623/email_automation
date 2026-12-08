#!/usr/bin/env python3
"""Check existing add-to-calendar links against the confirmed event details.

Reads each link's start/end, title, location and description, converts the
times to the event's timezone, and compares them with the expected values. Also
flags any UTM parameters (calendar links must never carry UTMs). Never opens
the links.

Usage:
  python validate_calendar_links.py --title "Atlas Onboarding" \
      --start "2026-11-12 09:00" --end "2026-11-12 10:00" --tz "America/New_York" \
      --location "Virtual" --description "<CALENDAR_DESCRIPTION>" \
      --google "<URL>" --outlook-365 "<URL>" --outlook-com "<URL>" --yahoo "<URL>"

  Or pass all links in one blob of HTML/text with --text-file <path> (or --text -),
  and the script finds them by host.

  --location and --description are each optional: omit one to skip that check.
  Pass --description "" to require an empty description.

Output: JSON with "valid" (true only if all four links exist and every check
passes) and per-provider issues. Exit code 0 if valid, 1 otherwise.
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from html import unescape
from urllib.parse import urlparse, parse_qs
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, __import__("os").path.dirname(__file__))
from calendar_links import TZ_ALIASES  # noqa: E402

# host, title, start, end, location, description parameters
PROVIDERS = {
    "google": ("calendar.google.com", "text", "dates", None, "location", "details"),
    "outlook_365": ("outlook.office.com", "subject", "startdt", "enddt", "location", "body"),
    "outlook_com": ("outlook.live.com", "subject", "startdt", "enddt", "location", "body"),
    "yahoo": ("calendar.yahoo.com", "title", "st", "et", "in_loc", "desc"),
}

def norm_text(v):
    return v.replace("\r\n", "\n").replace("\r", "\n").strip()

def short(v, n=120):
    v = v.replace("\n", "\\n")
    return v if len(v) <= n else v[:n] + "..."

def tzinfo(name):
    name = TZ_ALIASES.get(name.upper(), name)
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        sys.exit(f"Unknown timezone '{name}'.")

def parse_local(s, tz):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=tz)
        except ValueError:
            pass
    sys.exit(f"Could not parse '{s}'. Use 'YYYY-MM-DD HH:MM' (24h).")

def parse_link_time(v, tz):
    """Accepts 20261112T140000Z, 20261112T090000 (floating -> event tz), ISO with Z/offset."""
    v = v.strip()
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%MZ"):
        try:
            return datetime.strptime(v, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(v)
        return d if d.tzinfo else d.replace(tzinfo=tz)
    except ValueError:
        pass
    try:
        return datetime.strptime(v, "%Y%m%dT%H%M%S").replace(tzinfo=tz)
    except ValueError:
        return None

def find_links(text):
    text = unescape(text)
    urls = re.findall(r"https?://[^\s\"'<>]+", text)
    found = {}
    for u in urls:
        host = urlparse(u).netloc.lower()
        for key, (h, *_rest) in PROVIDERS.items():
            if host.endswith(h) and key not in found:
                found[key] = u
    return found

def check(key, url, exp, tz):
    host, t_key, s_key, e_key, loc_key, desc_key = PROVIDERS[key]
    issues = []
    q = parse_qs(urlparse(unescape(url)).query, keep_blank_values=True)
    get = lambda k: q.get(k, [""])[0]
    utm = sorted(k for k in q if k.lower().startswith("utm_"))
    if utm:
        issues.append(f"has UTM parameters: {', '.join(utm)}")
    if key == "google":
        parts = get("dates").split("/")
        s_raw, e_raw = (parts + ["", ""])[:2]
    else:
        s_raw, e_raw = get(s_key), get(e_key)
    s, e = parse_link_time(s_raw, tz), parse_link_time(e_raw, tz)
    if s is None:
        issues.append(f"start missing or unreadable ('{s_raw}')")
    elif s != exp["start"]:
        issues.append(f"start is {s.astimezone(tz):%Y-%m-%d %H:%M} {tz.key}, expected {exp['start']:%Y-%m-%d %H:%M}")
    if e is None:
        issues.append(f"end missing or unreadable ('{e_raw}')")
    elif e != exp["end"]:
        issues.append(f"end is {e.astimezone(tz):%Y-%m-%d %H:%M} {tz.key}, expected {exp['end']:%Y-%m-%d %H:%M}")
    if get(t_key).strip() != exp["title"].strip():
        issues.append(f"title is '{get(t_key)}', expected '{exp['title']}'")
    if exp["location"] is not None and get(loc_key).strip() != exp["location"].strip():
        issues.append(f"location is '{get(loc_key)}', expected '{exp['location']}'")
    if exp["description"] is not None and norm_text(get(desc_key)) != norm_text(exp["description"]):
        issues.append(f"description is '{short(get(desc_key))}', expected '{short(exp['description'])}'")
    return issues

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--title", required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--tz", required=True)
    p.add_argument("--location", default=None, help="Omit to skip the location check")
    p.add_argument("--description", default=None, help="Omit to skip the description check")
    for k in PROVIDERS:
        p.add_argument("--" + k.replace("_", "-"), default=None)
    p.add_argument("--text", default=None, help="Raw HTML/text containing the links; '-' reads stdin")
    p.add_argument("--text-file", default=None)
    a = p.parse_args()

    tz = tzinfo(a.tz)
    exp = {"title": a.title, "location": a.location, "description": a.description,
           "start": parse_local(a.start, tz), "end": parse_local(a.end, tz)}
    links = {k: getattr(a, k) for k in PROVIDERS if getattr(a, k)}
    blob = None
    if a.text_file:
        blob = open(a.text_file, encoding="utf-8").read()
    elif a.text == "-":
        blob = sys.stdin.read()
    elif a.text:
        blob = a.text
    if blob:
        for k, v in find_links(blob).items():
            links.setdefault(k, v)

    report = {"links_found": sorted(links), "providers": {}}
    for k in PROVIDERS:
        if k not in links:
            report["providers"][k] = {"present": False, "issues": ["link not found"]}
        else:
            report["providers"][k] = {"present": True, "issues": check(k, links[k], exp, tz)}
    report["no_links_found"] = not links
    report["valid"] = all(not v["issues"] for v in report["providers"].values())
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["valid"] else 1)

if __name__ == "__main__":
    main()
