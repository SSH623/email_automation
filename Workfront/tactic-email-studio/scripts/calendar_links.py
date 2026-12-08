#!/usr/bin/env python3
"""Generate add-to-calendar links (Google, Outlook 365, Outlook.com, Yahoo) + email HTML snippet.

Usage:
  python calendar_links.py --title "Atlas Onboarding" --start "2026-11-12 09:00" \
      --end "2026-11-12 10:00" --tz "America/Los_Angeles" \
      --location "Microsoft Teams" --description "Join: https://..." [--format json|html|both]
"""
import argparse, json, sys
from datetime import datetime
from html import escape
from urllib.parse import quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Friendly aliases so people can write PT / ET / GMT / etc.
TZ_ALIASES = {
    "PT": "America/Los_Angeles", "PST": "America/Los_Angeles", "PDT": "America/Los_Angeles",
    "MT": "America/Denver", "CT": "America/Chicago",
    "ET": "America/New_York", "EST": "America/New_York", "EDT": "America/New_York",
    "UTC": "UTC", "GMT": "Europe/London", "UK": "Europe/London", "CET": "Europe/Berlin",
    "IST": "Asia/Kolkata", "SGT": "Asia/Singapore", "AEST": "Australia/Sydney",
}

def to_utc(local_str, tz_name):
    tz_name = TZ_ALIASES.get(tz_name.upper(), tz_name)
    try:
        tz = ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        sys.exit(f"Unknown timezone '{tz_name}'. Use an IANA name like America/New_York.")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            dt = datetime.strptime(local_str, fmt)
            break
        except ValueError:
            dt = None
    if dt is None:
        sys.exit(f"Could not parse '{local_str}'. Use 'YYYY-MM-DD HH:MM' (24h).")
    return dt.replace(tzinfo=tz).astimezone(ZoneInfo("UTC"))

def build_links(title, start, end, tz, location="", description=""):
    s, e = to_utc(start, tz), to_utc(end, tz)
    if e <= s:
        sys.exit("End time must be after start time.")
    compact = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
    q = lambda v: quote(v, safe="")
    links = {
        "google": ("https://calendar.google.com/calendar/render?action=TEMPLATE"
                   f"&text={q(title)}&dates={compact(s)}/{compact(e)}"
                   f"&details={q(description)}&location={q(location)}"),
        "outlook_365": ("https://outlook.office.com/calendar/0/deeplink/compose?path=%2Fcalendar%2Faction%2Fcompose"
                        f"&rru=addevent&subject={q(title)}&startdt={q(iso(s))}&enddt={q(iso(e))}"
                        f"&body={q(description)}&location={q(location)}"),
        "outlook_com": ("https://outlook.live.com/calendar/0/deeplink/compose?path=%2Fcalendar%2Faction%2Fcompose"
                        f"&rru=addevent&subject={q(title)}&startdt={q(iso(s))}&enddt={q(iso(e))}"
                        f"&body={q(description)}&location={q(location)}"),
        "yahoo": ("https://calendar.yahoo.com/?v=60"
                  f"&title={q(title)}&st={compact(s)}&et={compact(e)}"
                  f"&desc={q(description)}&in_loc={q(location)}"),
    }
    return links, s, e

def html_snippet(links, intro="Add to calendar:"):
    labels = [("google", "Google"), ("outlook_365", "Outlook / Microsoft 365"),
              ("outlook_com", "Outlook.com"), ("yahoo", "Yahoo")]
    items = " &nbsp;|&nbsp; ".join(
        f'<a href="{escape(links[k])}" target="_blank" style="color:#00684A;text-decoration:underline;">{l}</a>'
        for k, l in labels)
    return (f'<p style="font-family:Arial,sans-serif;font-size:14px;line-height:20px;margin:0;">'
            f'<strong>{escape(intro)}</strong> {items}</p>')

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--title", required=True)
    p.add_argument("--start", required=True, help="Local start, 'YYYY-MM-DD HH:MM' 24h")
    p.add_argument("--end", required=True, help="Local end, 'YYYY-MM-DD HH:MM' 24h")
    p.add_argument("--tz", required=True, help="IANA name or alias (PT, ET, UTC...)")
    p.add_argument("--location", default="")
    p.add_argument("--description", default="")
    p.add_argument("--intro", default="Add to calendar:")
    p.add_argument("--format", choices=["json", "html", "both"], default="both")
    a = p.parse_args()
    links, s, e = build_links(a.title, a.start, a.end, a.tz, a.location, a.description)
    if a.format in ("json", "both"):
        print(json.dumps({"start_utc": s.isoformat(), "end_utc": e.isoformat(), "links": links}, indent=2))
    if a.format in ("html", "both"):
        print(html_snippet(links, a.intro))

if __name__ == "__main__":
    main()
