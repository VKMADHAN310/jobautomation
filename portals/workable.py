"""
portals/workable.py — Fetcher for companies using Workable.

Workable has a JSON API:
    POST https://apply.workable.com/api/v3/accounts/<company_slug>/jobs
    Payload: {"query":"","department":[],"location":[],"workplace":[],"worktype":[]}

To configure in config.py:
    "platform": "workable",
    "company_slug": "dyania-health",
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class WorkableFetcher(BasePortalFetcher):
    """Fetcher for Workable job boards."""

    def fetch(self) -> list[dict]:
        company_slug = self.company_slug
        url = self.api_url or f"https://apply.workable.com/api/v3/accounts/{company_slug}/jobs"

        if "Content-Type" not in self.headers:
            self.headers["Content-Type"] = "application/json"

        base_payload = self.config.get("payload", {
            "query": "",
            "department": [],
            "location": [],
            "workplace": [],
            "worktype": []
        })

        jobs = []
        next_token = None

        while True:
            payload = dict(base_payload)
            if next_token:
                payload["token"] = next_token

            try:
                resp = requests.post(url, json=payload, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"could not parse JSON: {exc}")
                break

            raw_jobs = data.get("results") or []
            if not raw_jobs:
                break

            for posting in raw_jobs:
                job_id = posting.get("id") or posting.get("shortcode")
                if not job_id:
                    continue

                title = posting.get("title", "Unknown Title")
                shortcode = posting.get("shortcode", "")

                # Departments
                departments = posting.get("department") or []
                department = ", ".join(departments) if departments else "Unknown"

                # Locations
                locations_data = posting.get("locations") or []
                locations = []
                for loc in locations_data:
                    city = loc.get("city", "")
                    region = loc.get("region", "")
                    countryCode = loc.get("countryCode", "")
                    parts = [p for p in [city, region, countryCode] if p]
                    if parts:
                        locations.append(", ".join(parts))
                if not locations:
                    locations = ["Unknown"]

                # Employment Type
                emp_type = posting.get("type", "Unknown")
                if emp_type == "full":
                    emp_type = "Full Time"

                # Work Site
                workplace = posting.get("workplace", "")
                work_site = "OnSite"
                if workplace == "remote":
                    work_site = "Remote"
                elif workplace == "hybrid":
                    work_site = "Hybrid"
                elif posting.get("remote"):
                    work_site = "Remote"

                # Link
                link = self.build_link(shortcode)
                if not link and shortcode:
                    link = f"https://apply.workable.com/{company_slug}/j/{shortcode}/"

                jobs.append({
                    "portal":          self.name,
                    "id":              str(job_id),
                    "title":           title,
                    "department":      department,
                    "locations":       locations,
                    "employment_type": emp_type,
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",
                })

            # Token-based pagination: get next page token
            next_token = data.get("nextPage")
            if not next_token:
                break

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
