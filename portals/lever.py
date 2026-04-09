"""
portals/lever.py — Generic fetcher for companies using the Lever job board platform.

Lever pages are standard HTML served at: https://jobs.lever.co/<company_slug>
Jobs are grouped by department in .postings-group divs.
Each posting has a unique UUID in the data-qa-posting-id attribute.

To add a new Lever company, simply add a config entry in config.py with:
    "platform": "lever",
    "company_slug": "<slug>",    # the path segment in jobs.lever.co/<slug>
"""

from portals.stealth_http import stealth_requests as requests
from bs4 import BeautifulSoup

from portals.base import BasePortalFetcher


class LeverFetcher(BasePortalFetcher):
    """Generic Lever job board scraper. Works for any company on Lever."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = self.api_url or f"https://jobs.lever.co/{company_slug}"

        try:
            resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        soup = BeautifulSoup(resp.text, "lxml")
        jobs = []

        for group in soup.select(".postings-group"):
            # Department name from the category title
            dept_el = group.select_one(".posting-category-title")
            department = dept_el.get_text(strip=True) if dept_el else ""

            for posting in group.select(".posting"):
                # Unique job ID (UUID)
                job_id = posting.get("data-qa-posting-id", "")
                if not job_id:
                    continue

                # Job title
                title_el = posting.select_one("h5[data-qa='posting-name']")
                title = title_el.get_text(strip=True) if title_el else ""

                # Categories: workplaceTypes, commitment, location
                workplace_el = posting.select_one(".workplaceTypes")
                workplace = workplace_el.get_text(strip=True).rstrip("—").strip() if workplace_el else ""

                commitment_el = posting.select_one(".commitment")
                commitment = commitment_el.get_text(strip=True) if commitment_el else ""

                location_el = posting.select_one(".location")
                location = location_el.get_text(strip=True) if location_el else ""

                # Map workplace type to work_site
                work_site = workplace if workplace else "Unknown"

                # Build direct link
                link = f"https://jobs.lever.co/{company_slug}/{job_id}"

                jobs.append({
                    "portal":          self.name,
                    "id":              job_id,
                    "title":           title,
                    "department":      department,
                    "locations":       [location] if location else [],
                    "employment_type": commitment if commitment else "Unknown",
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",  # set by tracker
                })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
