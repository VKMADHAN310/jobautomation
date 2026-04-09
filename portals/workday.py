"""
portals/workday.py — Generic fetcher for companies using Workday.

Workday uses a POST JSON API with pagination:
    POST https://<domain>/wday/cxs/<tenant>/<site>/jobs
    Payload: {"appliedFacets":{}, "limit":20, "offset":0, "searchText":""}

To add a new Workday company, add a config entry in config.py with:
    "platform": "workday",
    "api_url": "https://...",
    "company_slug": "<name_or_tenant>",
    "payload": {"appliedFacets":{}, "limit":20, "offset":0, "searchText":""}
    
The base URL of the `api_url` without `/wday/cxs/...` is used to build the links.
"""

from portals.stealth_http import stealth_requests as requests
from urllib.parse import urlparse

from portals.base import BasePortalFetcher


class WorkdayFetcher(BasePortalFetcher):
    """Generic Workday job board fetcher via their public JSON API."""

    def fetch(self) -> list[dict]:
        url = self.api_url
        if not url:
            return []

        # Extract base url for building links
        # e.g., https://sonyglobal.wd1.myworkdayjobs.com/wday/cxs/sonyglobal/SonyGlobalCareers/jobs
        # -> https://sonyglobal.wd1.myworkdayjobs.com/en-US/SonyGlobalCareers
        
        # We can just build the link using the domain and externalPath.
        # Actually the frontend link is usually:
        # https://<domain>/<site>/job/<externalPath_minus_slash_job_slash>
        # Let's just use a simple construction. Usually it's base + externalPath 
        # but externalPath often starts with /job/.
        # Let's see the payload's externalPath: "/job/Remote---Massachusetts/..."
        # So we can just append it: "https://<domain>/en-US/<site>" + externalPath
        # Let's extract the domain and site from the api_url.
        
        parsed_url = urlparse(url)
        base_domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        # URL parts: ['', 'wday', 'cxs', 'tenant', 'site', 'jobs']
        path_parts = parsed_url.path.strip('/').split('/')
        site = ""
        if len(path_parts) >= 4:
            site = path_parts[3]

        if not self.headers:
            self.headers = {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }

        jobs = []
        limit = 20
        offset = 0
        total = 0

        while True:
            base_payload = self.config.get("payload", {})
            payload = base_payload.copy() if base_payload else {}
            payload["limit"] = limit
            payload["offset"] = offset

            try:
                resp = requests.post(url, json=payload, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"request failed: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"Failed to parse JSON (blocked by anti-bot?): {exc}")
                break

            postings = data.get("jobPostings", [])
            if not postings:
                break

            for posting in postings:
                title = posting.get("title", "")
                locations = [posting.get("locationsText", "")]
                
                # department / company is sometimes in bulletFields
                bullet_fields = posting.get("bulletFields", [])
                department = "Unknown"
                if len(bullet_fields) >= 3:
                     # For Sony, index 2 is company/department
                     department = bullet_fields[2]
                elif len(bullet_fields) >= 1 and "JR-" not in bullet_fields[-1]:
                     department = bullet_fields[-1]
                
                # External path
                ext_path = posting.get("externalPath", "")
                
                # ID is usually at the end of ext_path, like JR-118897
                job_id = ext_path.split("_")[-1] if "_" in ext_path else ext_path
                if not job_id:
                     continue
                     
                # Build correct link
                if site:
                     link = f"{base_domain}/en-US/{site}{ext_path}"
                else:
                     link = f"{base_domain}{ext_path}"

                jobs.append({
                    "portal":          self.name,
                    "id":              job_id,
                    "title":           title,
                    "department":      department,
                    "locations":       locations,
                    "employment_type": "Unknown",
                    "work_site":       "Unknown",
                    "link":            link,
                    "first_seen":      "",  # set by tracker
                })

            # Only update total if it's explicitly provided and > 0,
            # because some Workday instances return total=0 on offset > 0.
            new_total = data.get("total", 0)
            if new_total > 0:
                total = new_total

            offset += limit
            if total > 0 and offset >= total:
                break

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
