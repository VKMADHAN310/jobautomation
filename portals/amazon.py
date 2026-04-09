"""
portals/amazon.py — Fetcher for Amazon Jobs

Amazon provides a search.json endpoint that can be paginated.
    GET https://www.amazon.jobs/en/search.json?offset=0&result_limit=100&...

Early stop: If a page has fewer than 10 jobs posted today, pagination stops.
This avoids fetching thousands of older listings.

To configure in config.py:
    "platform": "amazon",
    "api_url": "https://www.amazon.jobs/en/search.json",
    "company_slug": "amazon",
    "payload": {
        "country": "USA",
        "industry_experience": "less_than_1_year"
    }
"""

import urllib.parse
from datetime import datetime, timezone

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class AmazonFetcher(BasePortalFetcher):
    """Fetcher for Amazon search.json API with date-based early stop."""

    # The minimum number of jobs on a page that must have today's date
    # to justify fetching the next page.
    MIN_RECENT_JOBS_PER_PAGE = 10

    def fetch(self) -> list[dict]:
        base_url = self.api_url
        if not base_url:
            return []

        if not self.headers:
            self.headers = {
                "Accept": "application/json, text/plain, */*",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        payload = self.config.get("payload", {})
        params = payload.copy() if payload else {}
        if "result_limit" not in params:
            params["result_limit"] = 100

        offset = 0
        limit = params["result_limit"]

        # Build "today" string in the same format Amazon uses, e.g. "March 19, 2026"
        today_str = datetime.now().strftime("%B %d, %Y").replace(" 0", "  ")
        # Amazon sometimes uses double-space for single-digit days like "March  2, 2026"
        # We'll normalise both sides when comparing.

        jobs = []

        while True:
            params["offset"] = offset

            query_string = urllib.parse.urlencode(params, doseq=True)
            url = f"{base_url}?{query_string}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"could not parse JSON: {exc}")
                break

            fetched_jobs = data.get("jobs", [])
            if not fetched_jobs:
                break

            recent_count = 0

            for job in fetched_jobs:
                job_id = job.get("id_icims") or job.get("id")
                if not job_id:
                    continue

                title = job.get("title", "Unknown Title")
                department = job.get("job_category", "Unknown")
                emp_type = job.get("job_schedule_type", "Unknown")
                locations = [job.get("location", "Unknown")]
                work_site = "OnSite"

                job_path = job.get("job_path", "")
                link = f"https://www.amazon.jobs{job_path}" if job_path else f"https://www.amazon.jobs/en/jobs/{job_id}"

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

                # Count jobs posted today
                posted = job.get("posted_date", "")
                if self._is_today(posted, today_str):
                    recent_count += 1

            # Standard end-of-results check
            if len(fetched_jobs) < limit:
                break

            # Early stop: if this batch had fewer than threshold recent jobs,
            # we're into older listings — stop paginating.
            if recent_count < self.MIN_RECENT_JOBS_PER_PAGE:
                print(f"  [{self.name}] Only {recent_count} job(s) posted today on this page — stopping early.")
                break

            offset += limit

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs

    @staticmethod
    def _is_today(posted_date: str, today_str: str) -> bool:
        """Compare an Amazon posted_date string against today.
        Normalises whitespace so 'March  2, 2026' == 'March 2, 2026'."""
        return " ".join(posted_date.split()) == " ".join(today_str.split())
