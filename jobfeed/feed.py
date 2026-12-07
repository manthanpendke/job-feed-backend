"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int,nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold()
            )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):

    # Step 1: Get the correct initial job list
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [
            dict(j, city=normalize_city(j["city"]))
            for j in dedupe(jobs)
        ]

    # Step 2: Apply city filter
    if city:
        city = normalize_city(city).casefold()

        results = [
            job for job in results
            if job["city"].casefold() == city
        ]

    # Step 3: Apply role search
    if role_contains:
        role_contains = role_contains.strip().casefold()

        results = [
            job for job in results
            if role_contains in job["title"].casefold()
        ]

    # Step 4: Sort by newest posting date
    results.sort(
        key=lambda job: job["posted_on"],
        reverse=True
    )

    return results