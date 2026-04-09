"""
portals/bamboohr.py — Generic fetcher for companies using BambooHR.

BambooHR uses a simple GET JSON endpoint:
    GET https://<tenant>.bamboohr.com/careers/list

To add a new BambooHR company, add a config entry in config.py with:
    "platform": "bamboohr",
    "api_url": "https://<tenant>.bamboohr.com/careers/list",
    "company_slug": "<tenant>",
"""

from portals.stealth_http import stealth_requests as requests
from urllib.parse import urlparse

from portals.base import BasePortalFetcher


class BambooHRFetcher(BasePortalFetcher):
    """Generic BambooHR job board fetcher via their public JSON API."""

    def fetch(self) -> list[dict]:
        url = self.api_url
        if not url:
            url = f"https://{self.company_slug}.bamboohr.com/careers/list"

        # Extract base url for building links
        # e.g., https://coherent.bamboohr.com/careers/list -> https://coherent.bamboohr.com
        parsed_url = urlparse(url)
        base_domain = f"{parsed_url.scheme}://{parsed_url.netloc}"

        if not self.headers:
            self.headers = {
                "Accept": "application/json, text/plain, */*",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        try:
            resp = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            self.record_error(f"request failed: {exc}")
            return []

        jobs = []
        postings = data.get("result", [])
        
        if not postings:
            return []

        for posting in postings:
            job_id = posting.get("id", "")
            if not job_id:
                continue

            title = posting.get("jobOpeningName", "")
            department = posting.get("departmentLabel", "Unknown")
            emp_type = posting.get("employmentStatusLabel", "Unknown")
            if not emp_type:
                 emp_type = "Unknown"
                 
            # Locations
            locations = []
            loc_obj = posting.get("location", {})
            if loc_obj:
                city = loc_obj.get("city", "")
                state = loc_obj.get("state", "")
                if city and state:
                    locations.append(f"{city}, {state}")
                elif city:
                    locations.append(city)
                elif state:
                    locations.append(state)
            
            # Additional location data
            ats_loc = posting.get("atsLocation", {})
            if ats_loc and ats_loc.get("city") and ats_loc.get("country"):
                val = f"{ats_loc.get('city')}, {ats_loc.get('country')}"
                if val not in locations:
                    locations.append(val)
                    
            if not locations:
                locations = ["Unknown"]
                
            # Work Site
            work_site = "Unknown"
            is_remote = posting.get("isRemote")
            if is_remote is True:
                work_site = "Remote"
            elif posting.get("locationType") == "2": # usually 2 indicates remote
                work_site = "Remote"
            elif posting.get("locationType") == "0": # usually 0 indicates onsite/multiple
                work_site = "OnSite"

            # Direct link
            # BambooHR job URLs are usually: https://<tenant>.bamboohr.com/careers/<id>
            link = f"{base_domain}/careers/{job_id}"

            jobs.append({
                "portal":          self.name,
                "id":              str(job_id),
                "title":           title,
                "department":      department,
                "locations":       locations,
                "employment_type": emp_type,
                "work_site":       work_site,
                "link":            link,
                "first_seen":      "",  # set by tracker
            })

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
