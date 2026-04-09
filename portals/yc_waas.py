"""
portals/yc_waas.py — Generic fetcher for YC "Work at a Startup" company job pages.

YC company job pages are at: https://www.ycombinator.com/companies/<slug>/jobs
Job data is embedded in the HTML inside a div's data-page attribute as JSON.
The JSON structure is: { props: { jobPostings: [...] } }

Each posting has fields: id, title, url, applyUrl, location, type, prettyRole,
salaryRange, equityRange, minExperience, visa, companyName, etc.

To add a new YC company, simply add a config entry in config.py with:
    "platform": "yc_waas",
    "company_slug": "<slug>",
"""

import html
import json
import re

from portals.stealth_http import stealth_requests as requests
from bs4 import BeautifulSoup

from portals.base import BasePortalFetcher


class YCWaasFetcher(BasePortalFetcher):
    """Generic YC Work at a Startup job page fetcher."""

    BASE_URL = "https://www.ycombinator.com"

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = self.api_url or f"{self.BASE_URL}/companies/{company_slug}/jobs"

        try:
            resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        # Extract data-page JSON from the React component div
        app_data = self._extract_page_data(resp.text)
        if app_data is None:
            self.record_error(f"could not find job data in page HTML")
            return []

        postings = app_data.get("props", {}).get("jobPostings", [])
        jobs = []

        for posting in postings:
            job_id = str(posting.get("id", ""))
            if not job_id:
                continue

            title = posting.get("title", "")
            location = posting.get("location", "")
            emp_type = posting.get("type", "Unknown")
            department = posting.get("prettyRole", "")
            salary = posting.get("salaryRange", "")
            equity = posting.get("equityRange", "")
            visa = posting.get("visa", "")

            # Build the job page link on YC
            relative_url = posting.get("url", "")
            link = f"{self.BASE_URL}{relative_url}" if relative_url else ""

            # Use work_site field to store salary info since YC doesn't have
            # explicit work_site but does have salary — more useful to the user
            work_site_info = salary if salary else "Unknown"

            jobs.append({
                "portal":          self.name,
                "id":              job_id,
                "title":           title,
                "department":      department,
                "locations":       [location] if location else [],
                "employment_type": emp_type,
                "work_site":       work_site_info,
                "link":            link,
                "first_seen":      "",  # set by tracker
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs

    @staticmethod
    def _extract_page_data(page_html: str) -> dict | None:
        """Extract the data-page JSON from the React component div."""
        soup = BeautifulSoup(page_html, "lxml")

        # Look for the div with data-page attribute containing WaasShowJobsPage
        for div in soup.find_all("div", attrs={"data-page": True}):
            raw = div.get("data-page", "")
            if "jobPostings" in raw:
                try:
                    # data-page is HTML-entity-encoded JSON
                    decoded = html.unescape(raw)
                    return json.loads(decoded)
                except (json.JSONDecodeError, ValueError):
                    pass

        # Fallback: regex on raw HTML (data-page is HTML-escaped)
        match = re.search(r'data-page="({.*?})"', page_html, re.DOTALL)
        if match:
            try:
                decoded = html.unescape(match.group(1))
                return json.loads(decoded)
            except (json.JSONDecodeError, ValueError):
                pass

        return None
