"""
portals/ashby.py — Generic fetcher for companies using the Ashby job board platform.

Ashby has a public posting API:
    GET https://api.ashbyhq.com/posting-api/job-board/<company_slug>

Returns JSON with a "jobs" array containing structured job data.
Apply link format: https://jobs.ashbyhq.com/<slug>/<posting-id>

To add a new Ashby company, simply add a config entry in config.py with:
    "platform": "ashby",
    "company_slug": "<slug>",
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


# Ashby employment type labels
ASHBY_EMPLOYMENT_TYPES = {
    "FullTime":    "Full Time",
    "PartTime":    "Part Time",
    "Contract":    "Contractor",
    "Intern":      "Internship",
    "Internship":  "Internship",
    "Temporary":   "Temporary",
}


class AshbyFetcher(BasePortalFetcher):
    """Generic Ashby job board fetcher via their public posting API."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = f"https://api.ashbyhq.com/posting-api/job-board/{company_slug}"

        try:
            resp = requests.get(url, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            raw_jobs = data.get("jobs", [])
            return self._parse_rest_jobs(raw_jobs, company_slug)

        except requests.RequestException as exc:
            # Fallback to GraphQL if the public API is blocked/disabled
            if hasattr(exc, "response") and getattr(exc.response, "status_code", 0) in (403, 404):
                print(f"  [{self.name}] REST API disabled, falling back to GraphQL...")
                return self._fetch_graphql(company_slug)
            
            self.record_error(f"request failed: {exc}")
            return []

    def _parse_rest_jobs(self, raw_jobs: list, company_slug: str) -> list[dict]:
        jobs = []
        for posting in raw_jobs:
            if not posting.get("isListed", True):
                continue

            job_id = posting.get("id", "")
            if not job_id:
                continue

            employment_raw = posting.get("employmentType", "")
            employment_type = ASHBY_EMPLOYMENT_TYPES.get(employment_raw, employment_raw or "Unknown")

            location = posting.get("location", "")
            secondary = posting.get("secondaryLocations", [])
            locations = [location] if location else []
            for sec in secondary:
                loc_name = sec.get("location", "") if isinstance(sec, dict) else str(sec)
                if loc_name and loc_name not in locations:
                    locations.append(loc_name)

            work_site = posting.get("workplaceType") or "Unknown"
            link = f"https://jobs.ashbyhq.com/{company_slug}/{job_id}"

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
                "title":           posting.get("title", ""),
                "department":      posting.get("department", ""),
                "locations":       locations,
                "employment_type": employment_type,
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",  # set by tracker
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs

    def _fetch_graphql(self, company_slug: str) -> list[dict]:
        url = "https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiJobBoardWithTeams"
        payload = {
            "operationName": "ApiJobBoardWithTeams",
            "variables": {
                "organizationHostedJobsPageName": company_slug
            },
            "query": "query ApiJobBoardWithTeams($organizationHostedJobsPageName: String!) { jobBoard: jobBoardWithTeams(organizationHostedJobsPageName: $organizationHostedJobsPageName) { jobPostings { id title locationName employmentType compensationTierSummary workplaceType } } }"
        }
        
        headers = self.headers if self.headers else {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Accept": "*/*",
        }
        # Required for Apollo GraphQL servers
        headers["apollo-require-preflight"] = "true"

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            self.record_error(f"GraphQL request failed: {exc}")
            return []

        postings = data.get("data", {}).get("jobBoard", {}).get("jobPostings", [])
        if not postings:
            return []

        jobs = []
        for posting in postings:
            job_id = posting.get("id", "")
            if not job_id:
                continue

            emp_raw = posting.get("employmentType", "")
            employment_type = ASHBY_EMPLOYMENT_TYPES.get(emp_raw, emp_raw or "Unknown")

            location = posting.get("locationName", "")
            work_site = posting.get("workplaceType") or "Unknown"

            link = f"https://jobs.ashbyhq.com/{company_slug}/{job_id}"

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
                "title":           posting.get("title", ""),
                "department":      "Unknown", # GraphQL doesn't always expose department in this query
                "locations":       [location] if location else [],
                "employment_type": employment_type,
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total (via GraphQL).")
        return jobs
