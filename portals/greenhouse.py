"""
portals/greenhouse.py — Generic fetcher for companies using the Greenhouse job board.

Greenhouse has a public JSON API:
    GET https://boards-api.greenhouse.io/v1/boards/<board_slug>/jobs

Returns JSON with a "jobs" array.
Each job has: id, title, location.name, absolute_url, company_name, departments, etc.

To add a new Greenhouse company, simply add a config entry in config.py with:
    "platform": "greenhouse",
    "company_slug": "<board_slug>",
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class GreenhouseFetcher(BasePortalFetcher):
    """Generic Greenhouse job board fetcher via their public API."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = f"https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs"

        try:
            resp = requests.get(url, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        raw_jobs = data.get("jobs", [])
        jobs = []

        for posting in raw_jobs:
            job_id = str(posting.get("id", ""))
            if not job_id:
                continue

            title = posting.get("title", "")

            # Location
            location_obj = posting.get("location", {})
            location = location_obj.get("name", "") if isinstance(location_obj, dict) else str(location_obj)

            # Department(s)
            departments = posting.get("departments", [])
            department = ", ".join(
                d.get("name", "") for d in departments if d.get("name")
            ) if departments else ""

            # Direct apply link
            link = posting.get("absolute_url", "")

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
                "title":           title,
                "department":      department,
                "locations":       [location] if location else [],
                "employment_type": "Unknown",   # Greenhouse basic API doesn't expose this
                "work_site":       "Unknown",
                "link":            link,
                "first_seen":      "",  # set by tracker
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
