"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _clean_text(value):
    if value is None:
        return ""
    return " ".join(str(value).split()).lower()

def normalize_city(city):
    c = _clean_text(city)
    if not c:
        return ""
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = _clean_text(experience)
    if not e:
        return None
    if re.search(r"\b(?:freshers?|intern(?:s|ships?)?)\b", e):
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not job:
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    if not jobs:
        return []
    seen, out = set(), []
    for j in jobs:
        k = (_clean_text(j.get("company")), _clean_text(j.get("title")), normalize_city(j.get("city")).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Search deduped jobs with normalized cities, optional filters, newest first."""
    target_city = normalize_city(city).lower()
    query = _clean_text(role_contains)
    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        norm_city = normalize_city(j.get("city"))
        if target_city and norm_city.lower() != target_city:
            continue
        if query and query not in _clean_text(j.get("title")):
            continue
        results.append(dict(j, city=norm_city))
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
