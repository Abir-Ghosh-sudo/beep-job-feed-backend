"""Tiny job feed for freshers. Read, clean, and search job posts."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}
TRACKING_PARAMS = {"fbclid", "gclid", "ref", "source"}
TRACKING_PREFIXES = ("utm_",)


def load(path="data/jobs.json"):
    """Load job posts from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and known aliases without case sensitivity."""
    if not city:
        return ""
    cleaned = " ".join(str(city).strip().split())
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    if not nums:
        return None
    value = float(nums[0])
    return int(value) if value.is_integer() else value


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking query parameters while preserving meaningful ones."""
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key.casefold() not in TRACKING_PARAMS
        and not key.casefold().startswith(TRACKING_PREFIXES)
    ]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path.rstrip("/"), urlencode(query), ""))


def dedupe(jobs):
    """Remove duplicate posts using case-insensitive company/title/city identity."""
    seen, out = set(), []
    for job in jobs:
        company = " ".join(str(job.get("company", "")).split()).casefold()
        title = " ".join(str(job.get("title", "")).split()).casefold()
        city = normalize_city(job.get("city", "")).casefold()
        # Keep the documented company + title + city identity; canonicalize URLs
        # as a fallback identity component for incomplete records.
        key = (company, title, city) if all((company, title, city)) else (
            company, title, city, _canonical_url(job.get("url"))
        )
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    """Return unique fresher posts with normalized city names."""
    return [dict(job, city=normalize_city(job.get("city", "")))
            for job in dedupe(jobs) if is_fresher(job)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, optionally restricting to fresher posts.

    Results are returned newest first. The input job dictionaries are not mutated.
    """
    candidates = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", ""))) for job in dedupe(jobs)
    ]
    wanted_city = normalize_city(city).casefold() if city else None
    role = str(role_contains).strip().casefold() if role_contains else None

    results = []
    for job in candidates:
        if wanted_city and job.get("city", "").casefold() != wanted_city:
            continue
        if role and role not in str(job.get("title", "")).casefold():
            continue
        results.append(job)

    def posted_key(job):
        # ISO dates sort lexicographically; missing dates go last.
        return str(job.get("posted_on") or job.get("posted_at") or "")

    return sorted(results, key=posted_key, reverse=True)
