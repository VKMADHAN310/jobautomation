"""
portals/apple.py — Custom fetcher for Apple Jobs

Apple uses a POST API with an implicit session setup requirement.
1. Make a GET request to establish cookies.
2. Make a GET to /api/v1/CSRFToken to retrieve the x-apple-csrf-token.
3. Make POST requests to /api/v1/search parsing results from `data["res"]["searchResults"]`.
"""

from portals.stealth_http import stealth_requests as requests
from portals.base import BasePortalFetcher

class AppleFetcher(BasePortalFetcher):
    """Custom fetcher for the Apple Jobs Portal."""

    def fetch(self) -> list[dict]:
        session = requests.Session()
        
        # 1. Establish session
        try:
            session.get("https://jobs.apple.com/en-us/search?location=united-states-USA", timeout=self.TIMEOUT)
        except requests.RequestException as exc:
            self.record_error(f"Failed to initialize Apple session: {exc}")
            return []

        # 2. Get CSRF Token
        csrf_token = None
        try:
            # Apple expects accept: */* on the CSRF token endpoint
            resp = session.get("https://jobs.apple.com/api/v1/CSRFToken", headers={"accept": "*/*"}, timeout=self.TIMEOUT)
            csrf_token = resp.headers.get("x-apple-csrf-token")
        except requests.RequestException as exc:
            self.record_error(f"Failed to fetch Apple CSRF token: {exc}")
            return []
            
        if not csrf_token:
            self.record_error("Failed to extract X-Apple-Csrf-Token from /api/v1/CSRFToken")
            return []

        self.headers = {
            "x-apple-csrf-token": csrf_token,
            "accept": "application/json",
            "content-type": "application/json",
            "origin": "https://jobs.apple.com",
            "referer": "https://jobs.apple.com/en-us/search?location=united-states-USA"
        }

        url = "https://jobs.apple.com/api/v1/search"
        payload_template = self.config.get("payload", {
            "query": "",
            "filters": {"locations": ["postLocation-USA"]},
            "locale": "en-us",
            "sort": "newest",
            "format": {"longDate": "MMMM D, YYYY", "mediumDate": "MMM D, YYYY"}
        })

        jobs = []
        page = 1
        
        while True:
            payload = payload_template.copy()
            payload["page"] = page
            
            try:
                resp = session.post(url, json=payload, headers=self.headers, timeout=self.TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                self.record_error(f"API request failed on page {page}: {exc}")
                break
            except ValueError as exc:
                self.record_error(f"Failed to parse JSON (blocked?) on page {page}: {exc}")
                break
                
            res_node = data.get("res", {})
            if not isinstance(res_node, dict):
                break
                
            search_results = res_node.get("searchResults", [])
            if not search_results:
                break
                
            for pos in search_results:
                job_id = pos.get("id") or pos.get("positionId")
                if not job_id:
                    continue
                    
                title = pos.get("postingTitle", "Unknown Title")
                
                locations = []
                locations_array = pos.get("locations", [])
                for loc in locations_array:
                    loc_name = loc.get("name")
                    if loc_name:
                        locations.append(loc_name)
                        
                jobs.append({
                    "portal": self.name,
                    "id": str(job_id),
                    "title": title,
                    "department": "Apple",
                    "locations": locations or ["USA"],
                    "employment_type": "Unknown",
                    "work_site": "Unknown",
                    "link": f"https://jobs.apple.com/en-us/details/{job_id}",
                    "first_seen": "",
                    "posting_date": pos.get("postingDate") or ""  # Capture for 30-day filter
                })
                
            page += 1

        print(f"  [{self.name}] Fetched {len(jobs)} job(s) total.")
        return jobs
