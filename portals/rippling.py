"""
portals/rippling.py — Generic fetcher for companies using Rippling.

Rippling serves its jobs through a Next.js frontend hydrated with JSON.
    GET https://ats.rippling.com/<company_slug>/jobs

To add a new Rippling company, add a config entry in config.py with:
    "platform": "rippling",
    "api_url": "https://ats.rippling.com/<company_slug>/jobs",
    "company_slug": "<name_or_slug>",
"""

import json
import re
from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class RipplingFetcher(BasePortalFetcher):
    """Generic Rippling job board fetcher via their HTML hydrated JSON."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        url = self.api_url or f"https://ats.rippling.com/{company_slug}/jobs"

        if not self.headers:
            self.headers = {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        try:
            resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
            html = resp.text
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html)
        if not match:
            self.record_error(f"could not find __NEXT_DATA__ block in HTML")
            return []

        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            self.record_error(f"failed to parse NEXT_DATA JSON: {exc}")
            return []

        jobs = []
        try:
            # We look for queries that have "items" inside "data"
            queries = data.get("props", {}).get("pageProps", {}).get("dehydratedState", {}).get("queries", [])
            
            for q in queries:
                state = q.get("state", {})
                q_data = state.get("data", {})
                if not isinstance(q_data, dict):
                    continue
                
                items = q_data.get("items", [])
                
                if not isinstance(items, list):
                    continue
                    
                for posting in items:
                    job_id = posting.get("id")
                    title = posting.get("name")
                    
                    if not job_id or not title:
                        # Some items might not be job postings
                        continue
                        
                    # Department
                    department = "Unknown"
                    dept_obj = posting.get("department")
                    if isinstance(dept_obj, dict):
                        department = dept_obj.get("name", "Unknown")

                    # Locations
                    locations = []
                    locs = posting.get("locations", [])
                    if isinstance(locs, list):
                        for loc in locs:
                            loc_name = loc.get("name")
                            if loc_name:
                                locations.append(loc_name)
                                
                    if not locations:
                        locations = ["Unknown"]
                        
                    # Worksite
                    work_site = "Unknown"
                    if isinstance(locs, list) and len(locs) > 0:
                         w_type = locs[0].get("workplaceType")
                         if w_type:
                              work_site = w_type.replace("_", " ").title()

                    # Direct link
                    link = posting.get("url", f"https://ats.rippling.com/{company_slug}/jobs/{job_id}")

                    jobs.append({
                        "portal":          self.name,
                        "id":              job_id,
                        "title":           title,
                        "department":      department,
                        "locations":       locations,
                        "employment_type": "Unknown",  # Rippling list view mostly doesn't have it
                        "work_site":       work_site,
                        "link":            link,
                        "first_seen":      "",  # set by tracker
                    })
                    
        except Exception as exc:
            self.record_error(f"exception while navigating JSON tree: {exc}")
            return []

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
