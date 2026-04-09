"""
portals/smartrecruiters.py — Generic fetcher for companies using SmartRecruiters.

SmartRecruiters uses a clean GET JSON API with pagination:
    GET https://api.smartrecruiters.com/v1/companies/<company_id>/postings

To add a new SmartRecruiters company, add a config entry in config.py with:
    "platform": "smartrecruiters",
    "api_url": "https://api.smartrecruiters.com/v1/companies/<company_id>/postings",
    "company_slug": "<company_id>",
"""

from portals.stealth_http import stealth_requests as requests

from portals.base import BasePortalFetcher


class SmartRecruitersFetcher(BasePortalFetcher):
    """Generic SmartRecruiters job board fetcher via their public JSON API."""

    def fetch(self) -> list[dict]:
        company_slug = self.config.get("company_slug", "")
        base_url = self.api_url or f"https://api.smartrecruiters.com/v1/companies/{company_slug}/postings"

        if not self.headers:
            self.headers = {
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        jobs = []
        limit = 100
        offset = 0

        while True:
            # Smart Recruiters API handles pagination via query params
            url = f"{base_url}?limit={limit}&offset={offset}"

            try:
                resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed: {exc}")
                break

            postings = data.get("content", [])
            if not postings:
                break

            for posting in postings:
                job_id = posting.get("id", "")
                if not job_id:
                    continue

                title = posting.get("name", "")
                
                # Department
                department = "Unknown"
                dept_obj = posting.get("department")
                if dept_obj and isinstance(dept_obj, dict):
                    department = dept_obj.get("label", "Unknown")

                # Locations
                loc_obj = posting.get("location", {})
                locations = []
                if loc_obj:
                    city = loc_obj.get("city", "")
                    country = loc_obj.get("country", "")
                    if city and country:
                        locations.append(f"{city}, {country.upper()}")
                    elif city:
                        locations.append(city)
                    elif loc_obj.get("fullLocation"):
                         locations.append(loc_obj.get("fullLocation"))
                
                if not locations:
                     locations = ["Unknown"]

                # Work site
                work_site = "Unknown"
                if loc_obj.get("remote"):
                     work_site = "Remote"
                elif loc_obj.get("hybrid"):
                     work_site = "Hybrid"
                else:
                     work_site = "OnSite"
                     
                # Employment Type
                emp_type = "Unknown"
                emp_obj = posting.get("typeOfEmployment")
                if emp_obj and isinstance(emp_obj, dict):
                     emp_type = emp_obj.get("label", "Unknown")

                # Build direct link
                link = f"https://jobs.smartrecruiters.com/{company_slug}/{job_id}"

                jobs.append({
                    "portal":          self.name,
                    "id":              job_id,
                    "title":           title,
                    "department":      department,
                    "locations":       locations,
                    "employment_type": emp_type,
                    "work_site":       work_site,
                    "link":            link,
                    "first_seen":      "",  # set by tracker
                })

            total = data.get("totalFound", 0)
            offset += limit
            if offset >= total:
                break

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
